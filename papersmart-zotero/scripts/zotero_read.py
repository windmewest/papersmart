"""Preview a selected collection using the Zotero Local API. No subcollections or remote requests."""
import sys,json,re,argparse,http.client
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import url2pathname

def request(path):
    conn=http.client.HTTPConnection('127.0.0.1',23119,timeout=10)
    try:
        conn.request('GET','/api/'+path,headers={'Zotero-API-Version':'3','Host':'localhost:23119'})
        res=conn.getresponse()
        if res.status==302 and path.endswith('/file'):return res.getheader('Location','')
        if res.status!=200:raise ValueError('Local API HTTP '+str(res.status))
        text=res.read().decode('utf8')
        return text.strip() if path.endswith('/file/view/url') else json.loads(text)
    finally:conn.close()

def items(path):
    start=0
    while True:
        batch=request(path+'?limit=100&start='+str(start))
        if not isinstance(batch,list):raise ValueError('Expected Zotero list')
        yield from batch
        if len(batch)<100:break
        start+=len(batch)

def token(k):
    if not re.fullmatch('[A-Z0-9]{8}',k):raise ValueError('Invalid item/collection key')
    return k

def local_pdf(uri,root):
    u=urlsplit(uri)
    if u.scheme!='file' or u.netloc not in ('','localhost') or u.query or u.fragment:
        raise ValueError('Non-local file')
    raw=url2pathname(u.path)
    if raw.startswith(('//',chr(92)*2)):raise ValueError('Network path')
    p=Path(raw)
    if not p.is_absolute() or not p.resolve().is_relative_to(root.resolve()):
        raise ValueError('Outside selected folder')
    if p.suffix.lower()!='.pdf' or not p.is_file():raise ValueError('Missing PDF')
    return p.resolve()

def read_collection(scope,collection):
    for parent in items(scope+'/collections/'+token(collection)+'/items/top'):
        k=token(parent['key'])
        data=parent['data']
        row=dict(item=k,title=data.get('title',''),doi=data.get('DOI',''))
        children=[parent] if data['itemType']=='attachment' else items(scope+'/items/'+k+'/children')
        found=False
        for child in children:
            d=child['data']
            if d['itemType']=='attachment' and (d.get('contentType')=='application/pdf' or d.get('filename','').lower().endswith('.pdf')):
                found=True
                yield dict(row,attachment=token(child['key']))
        if not found:yield dict(row,status='metadata_only')

def main():
    c=argparse.ArgumentParser(description=__doc__)
    c.add_argument('--group',type=int)
    c.add_argument('--collection')
    c.add_argument('--library',type=Path)
    c.add_argument('--root',type=Path)
    c.add_argument('--profile')
    c.add_argument('--layout',choices=['one','two'],default='one')
    c.add_argument('--ocr',default='')
    c.add_argument('--apply',action='store_true')
    a=c.parse_args()
    scope='groups/'+str(a.group) if a.group else 'users/0'
    if a.apply:
        if not (a.collection and a.root and a.root.is_dir() and a.profile):
            c.error('Indexing requires --profile --collection --root')
        sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'papersmart-literature'/'scripts'))
        import evidence
        a.library=a.library or evidence.default_library()
        db=evidence.connect(a.library)
    if not a.collection:
        for row in items(scope+'/collections'):print(row['key'],row['data']['name'])
        return
    failed=0
    for row in read_collection(scope,a.collection):
        if a.apply and 'attachment' in row:
            endpoint=scope+'/items/'+row['attachment']+'/file'
            try:
                try:uri=request(endpoint+'/view/url')
                except ValueError:uri=request(endpoint)
                path=local_pdf(uri,a.root)
                ref=a.profile+':'+scope+':'+row['item']
                row.update(evidence.ingest(db,a.library,path,ref,a.layout,a.ocr))
                with db:
                    db.execute('CREATE TABLE IF NOT EXISTS bindings(ref TEXT,attachment TEXT,document TEXT,record TEXT,PRIMARY KEY(ref,attachment,document))')
                    db.execute('INSERT OR REPLACE INTO bindings VALUES(?,?,?,?)',(ref,row['attachment'],row['document'],json.dumps(row,ensure_ascii=False)))
            except Exception as e:
                row.update(status='unavailable',error=str(e))
                failed+=1
        print(json.dumps(row,ensure_ascii=False))
    return 4 if failed else 0
if __name__=='__main__':sys.exit(main())
