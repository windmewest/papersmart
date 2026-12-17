"""Local, generated samples only. Word does not have to be installed."""
import io
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

from PIL import Image
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_COLOR_INDEX

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'papersmart-writing/scripts'))
from manuscript import resolve
from word_selection import inspect,edit,replace
from audit_manuscript_contamination import scan

class ManuscriptTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.path=self.root/'新论文.docx'
        d=Document()
        p=d.add_paragraph()
        p.add_run('保留：')
        p.add_run('外墙').bold=True
        p.add_run('破旧').italic=True
        p.add_run('。[1]')
        pic=io.BytesIO()
        Image.new('RGB',(80,50),'#56789a').save(pic,format='PNG')
        d.add_picture(pic)
        d.add_table(rows=1,cols=1).cell(0,0).text='原始表格'
        d.save(self.path)

    def test_image_style_highlight_and_table(self):
        h,matched=inspect(self.path,'外墙破旧')
        self.assertEqual(matched,[(1,'保留：外墙破旧。[1]')])
        out=self.root/'new.docx'
        edit(self.path,h,1,'外墙破旧','立面老化',output=out)
        self.assertEqual(inspect(self.path)[0],h)
        doc=Document(out)
        runs=doc.paragraphs[0].runs
        self.assertTrue(runs[1].bold and runs[2].italic)
        self.assertEqual([r.text for r in runs if r.font.highlight_color==WD_COLOR_INDEX.YELLOW],['立面','老化'])
        self.assertEqual(doc.tables[0].cell(0,0).text,'原始表格')
        self.assertEqual(len(doc.inline_shapes),1)
        with ZipFile(self.path) as a,ZipFile(out) as b:
            for n in a.namelist():
                if n!='word/document.xml':
                    self.assertEqual(a.read(n),b.read(n))
        with self.assertRaises(ValueError):edit(out,h,1,'立面','建筑')

    def test_duplicate_and_protected(self):
        d=Document(self.path)
        d.add_paragraph('结果，结果。')
        p=d.add_paragraph('参考文献')
        p.add_run()._r.append(OxmlElement('w:fldChar'))
        d.save(self.path)
        raw=self.path.read_bytes()
        for n,old,new in [(4,'结果','发现'),(5,'参考文献','引文'),(1,'[1]',''),(1,'外墙破旧','老化')]:
            with self.assertRaises(ValueError):replace(raw,n,old,new)
        fixed=Document(io.BytesIO(replace(raw,4,'结果','发现',3)))
        self.assertEqual(fixed.paragraphs[-2].text,'结果，发现。')
        d.settings.element.append(OxmlElement('w:trackRevisions'))
        d.save(self.path)
        with self.assertRaises(ValueError):replace(self.path.read_bytes(),1,'外墙','建筑')

    def test_change_scope_and_audit(self):
        h,_=inspect(self.path)
        edit(self.path,h,3,'原始表格','reviewer report',highlight=False)
        self.assertIn(3,[n for _,n,_ in scan(self.path)])
        self.assertEqual(inspect(self.path)[1][0][1],'保留：外墙破旧。[1]')

    def test_project_choice(self):
        with self.assertRaises(ValueError):resolve(self.root)
        self.assertEqual(resolve(self.root,'word')['file'],'03_output/manuscript/paper.docx')
        resolve(self.root,file=self.path,remember=True)
        (self.root/'paper.md').write_text('作者手改',encoding='utf8')
        self.assertEqual(resolve(self.root)['format'],'word')
        with self.assertRaises(ValueError):resolve(self.root,'md')
        self.assertEqual(resolve(self.root,file='paper.md')['format'],'md')
        self.assertEqual(resolve(self.root)['format'],'word')
        other=self.root/'other'
        other.mkdir()
        for name in ('paper.md','paper.docx'):(other/name).touch()
        with self.assertRaises(ValueError):resolve(other)
        self.assertEqual(resolve(other,'md')['format'],'md')
