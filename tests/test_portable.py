"""Exercise arbitrary working directories and legacy folders without any user profile."""
import json,os,subprocess,sys,tempfile,unittest
from pathlib import Path

SCRIPTS=Path(__file__).resolve().parents[1]/'papersmart-workspace'/'scripts'

class Portable(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root=Path(t.name).resolve()
        self.shared=self.root/'other volume'/'shared'
        self.paper=self.root/'elsewhere'/'我的 论文'
        self.paper.mkdir(parents=True)
    def cmd(self,name,*args,cwd=None,ok=True):
        script=name if isinstance(name,Path) else SCRIPTS/(name+'.py')
        r=subprocess.run([sys.executable,'-B',str(script),*map(str,args)],
          cwd=cwd or self.paper,capture_output=True,text=True,encoding='utf8',
          env=dict(os.environ,PAPERSMART_SHARED=str(self.shared),PYTHONUTF8='1'))
        self.assertEqual(r.returncode==0,ok,r.stderr)
        return r.stdout
    def test_no_setup(self):
        (self.paper/'custom.docx').write_bytes(b'paper')
        ctx=json.loads(self.cmd('projects'))
        self.assertEqual(Path(ctx['project']),self.paper)
        self.assertEqual(Path(ctx['library']),self.shared/'literature')
        self.cmd('new_project','--dry-run')
        self.cmd('update_papersmart','--dry-run')
        self.assertEqual([p.name for p in self.paper.iterdir()],['custom.docx'])
        self.assertFalse(self.shared.exists())
    def test_independent(self):
        self.cmd('init_papersmart','--workspace',self.shared.parent)
        self.cmd('update_papersmart','--workspace',self.shared.parent)
        self.assertFalse((self.shared.parent/'projects').exists())
        self.assertTrue((self.shared/'literature').is_dir())
        self.cmd('new_project','--project-dir',self.paper,'--workspace-language','zh','--language','English',cwd=self.root)
        sub=self.paper/'03_输出'
        self.assertEqual(Path(json.loads(self.cmd('projects',cwd=sub))['project']),self.paper)
        other=self.root/'另一篇'
        self.cmd('new_project','--project-dir',other,cwd=sub)
        self.assertEqual(Path(json.loads(self.cmd('projects','--project-dir',other,cwd=sub))['project']),other)
        self.assertFalse((self.paper/'shared').exists())
        self.assertFalse((self.paper/'项目').exists())
        self.assertTrue((other/'config/project_config.md').is_file())
        self.cmd('new_project','--project-dir',self.shared/'wrong',ok=False)
    def test_legacy_not_migrated(self):
        legacy=self.shared.parent/'projects'/'paper_01_old'
        legacy.mkdir(parents=True)
        self.cmd('update_papersmart','--workspace',self.shared.parent)
        self.assertFalse(list(legacy.iterdir()))
        self.assertEqual(Path(json.loads(self.cmd('projects',cwd=legacy))['project']),legacy)
        self.cmd('update_papersmart','--project-dir',legacy)
        self.assertTrue((legacy/'config/project_config.md').is_file())

    def test_shared_library_from_two_unrelated_papers(self):
        from reportlab.pdfgen import canvas
        pdf=self.paper/'source.pdf'
        c=canvas.Canvas(str(pdf))
        c.drawString(30,700,'Unrelated papers can reuse a verified document.')
        c.save()
        script=SCRIPTS.parents[1]/'papersmart-literature/scripts/evidence.py'
        result=json.loads(self.cmd(script,'ingest',pdf))
        self.assertTrue((self.shared/'literature'/result['document']/'fulltext.md').is_file())
        other=self.root/'another'
        other.mkdir()
        hit=json.loads(self.cmd(script,'search','verified document',cwd=other))
        self.assertEqual(hit[0]['document'],result['document'])
        self.assertTrue(json.loads(self.cmd(script,'ingest',pdf,cwd=other))['reused'])
        self.assertFalse(list(other.iterdir()))
