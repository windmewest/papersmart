"""Run or resume a selected Literature batch. All network requests here are local."""
import argparse
import json
import re
import sys
from pathlib import Path
import evidence as ev

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'papersmart-zotero/scripts'))
from local_import import Local
from connector_guard import doi as canonical_doi, page_rows, is_pdf
from zotero_read import local_pdf, token

def selected_file(root,relative):
    if not isinstance(relative,str) or not relative or Path(relative).is_absolute():
        raise ValueError('Use a local relative PDF path')
    path=(root/relative).resolve(strict=True)
    if not path.is_relative_to(root.resolve()) or path.suffix.lower()!='.pdf':
        raise ValueError('Outside selected PDF directory')
    with path.open('rb') as stream:
        if b'%PDF-' not in stream.read(1024):
            raise ValueError('Not a PDF')
    return path

def run(plan,root,library,output,write=False,client=None,storage=None):
    query=plan['query'].strip()
    if not query or not isinstance(plan['records'],list):
        raise ValueError('Expected query and records')
    collection=plan.get('collection')
    name=plan.get('collection_name')
    if collection:
        token(collection)
    if write and not (collection or name):
        raise ValueError('Missing collection name or key')
    previous=output/'batch.json'
    old=json.loads(previous.read_text(encoding='utf8')) if previous.exists() else {}
    if old and (old.get('target')!=[collection,name] or old.get('query')!=query):
        raise ValueError('Use a separate directory for a new collection or query')
    report={'query':query,'target':[collection,name],'collection':collection or old.get('collection'),'records':[]}
    if old.get('server'):
        report['server']=old['server']
    if write:
        try:
            client=client or Local()
            if old.get('server') and old['server']!=client.server:
                raise ValueError('Zotero instance changed. Recheck the selected collection.')
            report['server']=client.server
            collection=report['collection'] or client.named_collection(name,plan.get('create_collection') is True)
            report['collection']=collection
            actual=client.collection(collection)
            if name and actual.strip().casefold()!=name.strip().casefold():
                raise ValueError('Collection name changed. Confirm target.')
            report['collection_name']=actual
        except Exception as err:
            report['zotero_error']=str(err)
            client=None
    else:
        client=None
    output.mkdir(parents=True,exist_ok=True)
    if old:
        archive=output/('previous-'+ev.sha(previous.read_bytes())+'.json')
        if not archive.exists():
            archive.write_bytes(previous.read_bytes())
    db=ev.connect(library)
    def checkpoint():
        path=output/'batch.json'
        import tempfile
        with tempfile.NamedTemporaryFile(dir=output,delete=False,mode='w',encoding='utf8') as tmp:
            json.dump(report,tmp,ensure_ascii=False,indent=2)
        Path(tmp.name).replace(path)
    seen=set()
    try:
        checkpoint()
        for entry in plan['records']:
            item=dict(title=entry.get('title',''),zotero='pending' if write else 'local_only',pdf='missing')
            report['records'].append(item)
            try:
                doi=canonical_doi(entry.get('DOI'))
                item['doi']=doi
                if doi and not re.fullmatch(r'10\.\d{4,9}/\S+',doi):
                    raise ValueError('Invalid DOI')
                if not item['title'].strip():
                    raise ValueError('Missing title')
                file=None
                if entry.get('pdf'):
                    file=selected_file(root,entry['pdf'])
                    item['pdf']='available'
                key=(doi,entry.get('itemKey'),ev.sha(file.read_bytes()) if file else '')
                if doi and key in seen:
                    item.update(zotero='duplicate_candidate',pdf='see_previous')
                    continue
                ref='doi:'+doi if doi else ''
                pinned=bool(entry.get('itemKey') and entry.get('verifiedParent') is True)
                route=plan.get('route','api')
                if route=='api':
                    route=entry.get('route',route)
                if route not in ('api','connector'):
                    raise ValueError('Unknown import route')
                if client and (doi or pinned) and not client.stopped:
                    try:
                        k=client.article(dict(entry,DOI=doi,route=route),collection)
                        item.update(zotero='bound',item=k)
                        ref=client.server+':users/0:'+k
                        if file and entry.get('matched') is True:
                            item['attachment']=client.attach(k,file)
                        elif file:
                            item['attachment_status']='verify_pdf_identity'
                        elif storage:
                            rows=page_rows(lambda path:client.call('GET',path),'users/0/items/'+k+'/children')
                            pdfs=[r for r in rows if is_pdf(r['data'])]
                            if len(pdfs)==1:
                                child=token(pdfs[0]['key'])
                                uri=client.call('GET','users/0/items/'+child+'/file/view/url')
                                file=local_pdf(uri,storage)
                                item['attachment']=child
                            elif pdfs:
                                item['attachment_status']='choose_version'
                    except Exception as err:
                        item['zotero_error']=str(err)
                if write and not doi and not pinned:
                    item['zotero']='connector_required'
                if file:
                    item['pdf']='processing'
                    if entry.get('layout','one') not in ('one','two'):
                        raise ValueError('Invalid layout')
                    if entry.get('pdf') and entry.get('matched') is not True:
                        ref=''
                        item['identity']='unverified'
                    if item.get('zotero_error') and entry.get('pdf'):
                        ref='doi:'+doi if doi and entry.get('matched') is True else ''
                    info=ev.ingest(db,library,file,ref,entry.get('layout','one'),plan.get('ocr',''))
                    if item.get('attachment') and not item.get('zotero_error') and ref:
                        binding=dict(info,item=item['item'],attachment=item['attachment'],title=item['title'],doi=doi)
                        with db:
                            db.execute('INSERT OR REPLACE INTO bindings VALUES(?,?,?,?)',
                                       (ref,item['attachment'],info['document'],json.dumps(binding,ensure_ascii=False)))
                    item.update(info,pdf='review_required' if info['attention'] else 'indexed')
                    item['hits']=list(ev.search(db,query,3,info['document']))
                    if not item['hits']:
                        item['next']='Review relevant pages with alternate terms'
                if not item.get('zotero_error'):
                    seen.add(key)
            except Exception as err:
                item['error']=str(err)
            finally:
                checkpoint()
        checkpoint()
        return report
    finally:
        db.close()

def main():
    c=argparse.ArgumentParser(description=__doc__)
    c.add_argument('plan',type=Path)
    c.add_argument('--root',type=Path,required=True,help='Allowed PDF staging directory')
    c.add_argument('--storage',type=Path,help='Allowed root for existing Zotero files')
    c.add_argument('--output',type=Path,required=True,help='Private project batch directory')
    c.add_argument('--library',type=Path)
    c.add_argument('--write-zotero',action='store_true',help='Add selected DOI articles and verified PDFs to a personal collection')
    a=c.parse_args()
    report=run(json.loads(a.plan.read_text(encoding='utf-8-sig')),a.root,a.library or ev.default_library(),
               a.output,a.write_zotero,storage=a.storage)
    rows=report['records']
    unresolved=sum(bool(x.get('error') or x.get('zotero_error') or x.get('identity') or
                        x['pdf'] not in ('indexed','see_previous') or
                        (a.write_zotero and x['zotero'] not in ('bound','duplicate_candidate'))) for x in rows)
    print(ev.js(dict(total=len(rows),pending=unresolved,report=str(a.output/'batch.json'))))
    return 4 if unresolved or report.get('zotero_error') else 0

if __name__=='__main__':
    sys.exit(main())
