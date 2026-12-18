"""Synthetic Zotero preflight and write-path checks. No real profile needed."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'papersmart-zotero/scripts'))
import connector_guard as guard
from local_import import Local


class TestGuard(unittest.TestCase):
    def setUp(self):
        self.entry=dict(title='修补边界：墙面色差', DOI='10.1234/test')
        self.row=dict(key='PARENT01',version=1,data=dict(self.entry,collections=['OTHER001']))
        self.client=object.__new__(Local)

    def state(self, entry=None, rows=None, children=(), pending=()):
        return next(guard.plan([entry or self.entry], [self.row] if rows is None else rows,
                               'TARGET01',lambda k:children,pending))

    def test_other_collection_and_normalization(self):
        r=self.state(dict(title='修补边界: 墙面色差',DOI='https://doi.org/10.1234/TEST'))
        self.assertEqual(r['action'],'attach_only')
        self.assertTrue(r['add_collection'])
        with patch.object(self.client,'call',side_effect=[[self.row],None,
                dict(data=dict(self.entry,collections=['TARGET01','OTHER001']))]) as call:
            self.client.article(self.entry,'TARGET01')
            self.assertEqual(call.call_args_list[1].args[2]['collections'],['OTHER001','TARGET01'])

    def test_no_doi_and_early_version(self):
        self.row['data']['DOI']=''
        self.assertEqual(self.state()['action'],'review_identity')
        self.assertEqual(self.state(dict(self.entry,itemKey='PARENT01',verifiedParent=True))['action'],'attach_only')
        with patch.object(self.client,'call',return_value=[self.row]) as call:
            with self.assertRaises(ValueError):self.client.article(self.entry,'TARGET01')
            self.assertEqual(call.call_count,1)

    def test_cnki_source_and_multiple(self):
        self.row['data'].update(extra='filename: ABCD2026001',title='Different online title',DOI='')
        r=self.state(dict(self.entry,url='https://example.org/?filename=ABCD2026001'))
        self.assertEqual(r['action'],'review_identity')
        self.assertEqual(self.state(rows=[dict(self.row,data=self.entry),dict(key='PARENT02',data=self.entry)])['action'],'review_multiple')

    def test_explicit_key_does_not_override_conflicts(self):
        entry=dict(self.entry,itemKey='PARENT01',verifiedParent=True,DOI='10.1234/other')
        self.assertEqual(self.state(entry)['action'],'review_conflict')
        self.assertEqual(self.state(entry,[])['action'],'review_missing_key')

    def test_batch_repetition_and_pending(self):
        batch=list(guard.plan([self.entry,self.entry],[],'TARGET01',lambda _:[]))
        self.assertEqual([r['action'] for r in batch],['connector_once','review_batch'])
        self.assertEqual(self.state(rows=[],pending=[self.row])['action'],'wait_readback')

    def test_real_reservation_and_restart(self):
        with tempfile.TemporaryDirectory() as td:
            file=Path(td)/'plan.json'
            file.write_text(json.dumps(dict(collection='TARGET01',records=[self.entry])))
            def get(path):
                return [] if 'items/top' in path else dict(key='TARGET01',data={'name':'test'})
            with patch.object(guard,'request',get),patch('builtins.print') as out:
                with patch.object(sys,'argv',['check',str(file),'--reserve','0']):guard.main()
                with patch.object(sys,'argv',['check',str(file)]):guard.main()
                self.assertIn('wait_readback',out.call_args.args[0])

    def test_existing_pdf_and_multiple_versions(self):
        child=dict(key='ATTACH01',data=dict(filename='full.PDF'))
        self.assertEqual(self.state(children=[child])['action'],'verify_pdf')
        self.assertEqual(self.state(children=[child,child])['action'],'review_versions')

    def test_no_api_fallback(self):
        with patch.object(self.client,'call',return_value=[]) as call:
            with self.assertRaises(ValueError):self.client.article(dict(self.entry,route='connector'),'TARGET01')
            self.assertEqual(call.call_count,1)

    def test_no_second_pdf(self):
        child=dict(key='ATTACH01',data=dict(itemType='attachment',contentType='application/pdf',
                   parentItem='PARENT01',md5='other'))
        with patch.object(self.client,'call',return_value=[child]) as call:
            with self.assertRaisesRegex(ValueError,'Review versions'):self.client.attach('PARENT01',Path(__file__))
            self.assertEqual(call.call_count,1)

    def test_extra_doi_and_placeholder(self):
        self.row['data'].update(DOI='',extra='DOI: 10.1234/TEST')
        self.assertEqual(self.state()['action'],'attach_only')
        self.assertEqual(self.state(dict(self.entry,DOI='10.0000/demo'),[])['action'],'review_identity')

    def test_pagination(self):
        rows=[dict(key=f'{i:08d}',data={}) for i in range(100)]
        with patch.object(self.client,'call',side_effect=[rows,[self.row]]) as get:
            self.assertEqual(len(list(guard.page_rows(get,'items/top'))),101)
            self.assertIn('start=100',get.call_args.args[0])
        with self.assertRaises(ValueError):list(guard.page_rows(lambda _:rows,'items/top'))
