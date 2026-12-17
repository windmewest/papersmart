"""No access to live collections or manuscripts."""
import sys,tempfile,unittest,subprocess,hashlib
from pathlib import Path
from unittest.mock import patch
root=Path(__file__).resolve().parents[1]
for k in ('zotero','literature','analysis','workspace'):
    sys.path.insert(0,str(root/('papersmart-'+k)/'scripts'))
import evidence as e
import zotero_read as z
from paired import compare
from reportlab.pdfgen import canvas

class Flow(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)/'中文 path'
        self.root.mkdir()
        self.lib=self.root/'lib'
        self.db=e.connect(self.lib)
        self.addCleanup(self.db.close)
        self.pdf=self.root/'测试 source.pdf'
        c=canvas.Canvas(str(self.pdf))
        for n in (106,107):
            c.drawString(40,700,f'The precise quotation is on page {n}.')
            c.showPage()
        c.save()
    def runcli(self,path,*args,code=0):
        r=subprocess.run([sys.executable,'-B',str(root/path),*map(str,args)],cwd=self.root,capture_output=True)
        self.assertEqual(r.returncode,code,r.stderr)
    def test_reuse_search_and_short_unicode(self):
        a=e.ingest(self.db,self.lib,self.pdf)
        f=self.root/'copy.pdf'
        f.write_bytes(self.pdf.read_bytes())
        self.assertTrue(e.ingest(self.db,self.lib,f)['reused'])
        self.assertEqual(len(list(e.search(self.db,'precise',1))),1)
        self.assertEqual(list(e.search(self.db,'106',5))[0]['page'],1)
        self.db.execute('INSERT INTO search VALUES(?,?,?)',(a['document'],1,'研究假设'))
        self.assertEqual(len(list(e.search(self.db,'研究',1))),1)
        self.assertEqual(e.source(self.db,a['document']).read_bytes(),self.pdf.read_bytes())
    def test_quote_scope_page_and_version(self):
        a=e.ingest(self.db,self.lib,self.pdf,'test')['document']
        with self.assertRaises(ValueError):e.candidate(self.db,a,3,0,10,'106')
        q=e.candidate(self.db,a,1,0,len('The precise quotation is on page 106.'),'p. 106')
        marker='{{quote:'+q['id']+'}}'
        with self.assertRaises(ValueError):e.render(self.db,'A',marker)
        e.approve(self.db,q['id'],'A','fixture','synthetic')
        with self.assertRaises(ValueError):e.render(self.db,'B',marker)
        f=self.root/'test.md'
        out=self.root/'out.md'
        f.write_text(marker,encoding='utf8')
        self.db.close()
        script='papersmart-literature/scripts/evidence.py'
        for action in ('render','audit'):
            self.runcli(script,'--library',self.lib,action,'A',f,out)
        self.assertIn(q['text'],out.read_text())
        out.write_bytes(out.read_bytes().replace(b'.',b','))
        self.runcli(script,'--library',self.lib,'audit','A',f,out,code=4)
        self.pdf.write_bytes(b'changed')
        with e.connect(self.lib) as db:
            self.addCleanup(db.close)
            with self.assertRaises(ValueError):e.verify(db,q['id'])
    def test_zotero(self):
        self.assertEqual(z.local_pdf(self.pdf.as_uri(),self.root),self.pdf.resolve())
        for uri in ('https://example.org/p.pdf','file://server/share/test.pdf',self.pdf.as_uri()):
            with self.assertRaises(ValueError):z.local_pdf(uri,self.lib)
        with patch.object(z,'request',side_effect=[[dict(key='AAAAAAAA',data={'itemType':'book'})],
             [dict(key='BBBBBBBB',data={'itemType':'attachment','contentType':'application/pdf'})]]):
            self.assertEqual(list(z.read_collection('users/0','TEST1234'))[0]['attachment'],'BBBBBBBB')
    def test_pairs(self):
        d=self.root/'data.csv'
        p=self.root/'pairs.csv'
        p.write_text('group,baseline,comparison\n1,A,B\n1,A,C\n')
        d.write_text('k,v\nC,1\nA,2\nB,3\n')
        self.assertEqual(compare(d,p,'k','v')['higher'],1)
        d.write_text('k,v\nC,1\nA,2\nB,3\nA,7\n')
        with self.assertRaises(ValueError):compare(d,p,'k','v')
        d.write_text('k,v\nA,2\nB,3\n')
        with self.assertRaises(KeyError):compare(d,p,'k','v')
    def test_bilingual_compatibility(self):
        for lang in ('zh','en'):
            r=self.root/lang
            self.runcli('papersmart-init/scripts/init_papersmart.py','--workspace',r,'--language',lang)
            profile=next(r.rglob('papersmart_profile.md'))
            before=profile.read_bytes()+b'\ncustom notes\n'
            profile.write_bytes(before)
            self.runcli('papersmart-new-project/scripts/new_project.py','--workspace',r,'--slug','paper_01_demo','--title','Test','--language','English','--no-set-active')
            self.assertEqual(profile.read_bytes(),before)
            self.runcli('papersmart-workspace/scripts/projects.py','--workspace',r,'--switch','paper_01_demo')
            self.assertIn(b'custom notes',profile.read_bytes())
            self.assertIn(b'paper_01_demo',profile.read_bytes())
            old={f:f.read_bytes() for f in r.rglob('*') if f.is_file()}
            self.runcli('papersmart-update/scripts/update_papersmart.py','--workspace',r,'--dry-run')
            self.assertEqual(old,{f:f.read_bytes() for f in r.rglob('*') if f.is_file()})
