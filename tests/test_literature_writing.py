"""Offline integration tests, never contact Zotero or a publisher."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from reportlab.pdfgen import canvas

root=Path(__file__).resolve().parents[1]
for k in ('writing','literature','zotero'):
    sys.path.insert(0,str(root/('papersmart-'+k)/'scripts'))
from md_lines import update,digest,BOM
from local_import import Local
from pipeline import run

class Tasks(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(t.cleanup)
        self.p=Path(t.name)
        self.md=self.p/'我的论文.md'
        self.before=BOM+'# 作者标题\r\n\r\n原句。[@abc] [^2]\r\n作者的新增内容'.encode()
        self.md.write_bytes(self.before)
        self.f=self.p/'paper.pdf'
        c=canvas.Canvas(str(self.f))
        c.drawString(40,700,'Colour matching on repaired exterior surfaces.')
        c.save()
        self.entry={'title':'Synthetic test','DOI':'10.1234/demo','pdf':self.f.name,'matched':True}
        self.plan={'collection':'ABCD1234','query':'colour matching','records':[self.entry]}

    def test_author_edits_and_line_numbers(self):
        self.assertIn('3 | 原句',update(self.md,2,4))
        new='修订。[@abc] [^2]\n'.encode()
        update(self.md,3,3,new,digest(self.before))
        self.assertEqual(self.md.read_bytes(),self.before)
        update(self.md,3,3,new,digest(self.before),True)
        self.assertEqual(self.md.read_bytes(),self.before.replace('原句'.encode(),'修订'.encode()))
        author=self.md.read_bytes()+b'\nnotes'
        self.md.write_bytes(author)
        with self.assertRaises(ValueError):update(self.md,3,3,new,digest(self.before),True)
        self.assertEqual(self.md.read_bytes(),author)

    def test_protect_citations_and_quotes(self):
        for t in ['[^1]','[@author]','[13]','{{quote:ev_123}}']:
            self.md.write_bytes(t.encode())
            with self.assertRaises(ValueError):update(self.md,1,1,b'changed',digest(t.encode()),True)
            self.assertEqual(self.md.read_bytes(),t.encode())

    def test_batch_local_only_missing_and_reuse(self):
        self.plan['records'] += [self.entry,dict(title='Missing'),dict(title='Bad',pdf='../other.pdf')]
        with patch('pipeline.Local',side_effect=AssertionError('unexpected access')):
            a=run(self.plan,self.p,self.p/'lib',self.p/'out')
            b=run(self.plan,self.p,self.p/'lib',self.p/'out')
        self.assertEqual(a['records'][0]['hits'][0]['page'],1)
        self.assertTrue(b['records'][0]['reused'])
        self.assertEqual(b['records'][1]['pdf'],'see_previous')
        self.assertEqual(b['records'][2]['pdf'],'missing')
        self.assertIn('error',b['records'][3])

    def test_zotero_batch_and_instance_change(self):
        with patch('pipeline.Local') as api:
            z=api.return_value
            z.server='test';z.stopped=False
            z.collection.return_value='demo'
            z.article.return_value='ARTICLE1'
            z.attach.return_value='ATTACH01'
            a=run(self.plan,self.p,self.p/'lib',self.p/'out',True)
            self.assertEqual(a['records'][0]['attachment'],'ATTACH01')
            z.server='other'
            b=run(self.plan,self.p,self.p/'lib',self.p/'out',True)
            self.assertIn('instance changed',b['zotero_error'])
            self.assertEqual(z.article.call_count,1)
            self.assertTrue(b['records'][0]['reused'])

    def test_connector_plan_never_creates_when_readback_is_delayed(self):
        z=object.__new__(Local)
        z.server='demo';z.stopped=False
        self.entry['route']='api'
        with patch.object(z,'collection',return_value='demo'),patch.object(z,'call',return_value=[]) as calls:
            r=run(dict(self.plan,route='connector'),self.p,self.p/'lib',self.p/'out',True,z)
            self.assertIn('read-back pending',r['records'][0]['zotero_error'])
            self.assertEqual([c.args[0] for c in calls.call_args_list],['GET'])

    def test_verified_key_without_doi(self):
        z=object.__new__(Local)
        z.server='demo';z.stopped=False
        self.entry.update(DOI='',itemKey='ARTICLE1',verifiedParent=True)
        row=dict(key='ARTICLE1',data=dict(title=self.entry['title'],collections=['ABCD1234']))
        with patch.object(z,'collection',return_value='demo'),patch.object(z,'call',side_effect=[[row],row]),patch.object(z,'attach',return_value='ATTACH01') as add:
            r=run(dict(self.plan,route='connector'),self.p,self.p/'lib',self.p/'out',True,z)
            self.assertEqual(r['records'][0]['attachment'],'ATTACH01')
            add.assert_called_once_with('ARTICLE1',self.f.resolve())

    def test_resume_upload(self):
        z=object.__new__(Local)
        f=self.f.read_bytes()
        child=dict(key='ATTACH01',data=dict(itemType='attachment',linkMode='imported_file',
                   parentItem='ARTICLE1',filename=hashlib.sha256(f).hexdigest()+'.pdf'))
        with patch.object(z,'call',side_effect=[[child],dict(uploadKey='abc',url='/api/local/uploads/abc',
            contentType='application/pdf'),None,None,dict(data=dict(parentItem='ARTICLE1',
            md5=hashlib.md5(f,usedforsecurity=False).hexdigest()))]) as calls:
            self.assertEqual(z.attach('ARTICLE1',self.f),'ATTACH01')
            self.assertEqual(calls.call_args_list[1].args[1],'users/0/items/ATTACH01/file')

    def test_doi_readback_and_no_duplicate(self):
        z=object.__new__(Local)
        data=dict(self.entry,collections=['ABCD1234'])
        row=dict(key='ARTICLE1',data=data)
        with patch.object(z,'call',side_effect=[[],{'successful':{'0':row}},row,[row],row]) as calls:
            for n in range(2):
                self.assertEqual(z.article(self.entry,'ABCD1234'),'ARTICLE1')
            self.assertEqual(sum(x.args[0]=='POST' for x in calls.call_args_list),1)

    def test_collection_choice(self):
        z=object.__new__(Local)
        row=dict(key='ABCD1234',data={'name':'论文'})
        with patch.object(z,'call',side_effect=[[row],[row,row],[],[],{'successful':{'0':row}}]):
            self.assertEqual(z.named_collection('论文'),'ABCD1234')
            with self.assertRaises(ValueError):z.named_collection('论文',True)
            with self.assertRaises(ValueError):z.named_collection('论文')
            self.assertEqual(z.named_collection('论文',True),'ABCD1234')
