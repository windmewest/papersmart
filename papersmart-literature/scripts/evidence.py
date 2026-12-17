"""PaperSmart local page index and verified literal quotations. Python 3.10+."""
import argparse, hashlib, io, json, re, shutil, sqlite3, subprocess, sys, unicodedata
from pathlib import Path
from datetime import datetime,timezone

def sha(data):
    return hashlib.sha256(data if isinstance(data,bytes) else data.encode()).hexdigest()
def js(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True)
def require(value,msg):
    if not value: raise ValueError(msg)
def norm(t):
    return ' '.join(unicodedata.normalize('NFKC',t).casefold().split())
def default_library():
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'papersmart-workspace'/'scripts'))
    from paths import shared_dir
    return shared_dir()/'literature'

def connect(root):
    root.mkdir(parents=True,exist_ok=True)
    con=sqlite3.connect(root/'library.sqlite',timeout=10)
    con.row_factory=sqlite3.Row
    con.executescript("""
    CREATE TABLE IF NOT EXISTS docs(id TEXT PRIMARY KEY, digest TEXT, profile TEXT, pages INTEGER);
    CREATE TABLE IF NOT EXISTS sources(id TEXT,path TEXT,ref TEXT,PRIMARY KEY(id,path,ref));
    CREATE TABLE IF NOT EXISTS pages(id TEXT,p INTEGER,body TEXT,PRIMARY KEY(id,p));
    CREATE VIRTUAL TABLE IF NOT EXISTS search USING fts5(id UNINDEXED,p UNINDEXED,body,tokenize='trigram');
    CREATE TABLE IF NOT EXISTS quotes(id TEXT PRIMARY KEY,body TEXT);
    CREATE TABLE IF NOT EXISTS approvals(id TEXT,project TEXT,reviewer TEXT,reason TEXT,at TEXT);
    """)
    return con

def extract(data,layout,ocr):
    import pdfplumber
    from pypdf import PdfReader
    labels=PdfReader(io.BytesIO(data))
    tags=labels.page_labels if '/PageLabels' in labels.trailer['/Root'] else []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for n,page in enumerate(pdf.pages,1):
            row=dict(page=n,label=tags[n-1] if tags else None,printed=None,state='indexed',
                     text='',raw='',width=page.width,height=page.height,blocks=[])
            try:
                row['raw']=page.extract_text() or ''
                boxes=[page.bbox]
                if layout=='two':
                    l,t,r,b=page.bbox
                    boxes=[(l,t,(l+r)/2,b),((l+r)/2,t,r,b)]
                for box in boxes:
                    text=page.crop(box).extract_text(x_tolerance=1) or ''
                    row['blocks'].append(dict(box=box,text=text))
                row['text']='\n'.join(b['text'] for b in row['blocks'])
                if len(row['text'].strip())<30 or '\ufffd' in row['text'] or '(cid:' in row['text']:
                    row['state']='review_required'
                    if ocr:
                        import pypdfium2
                        with pypdfium2.PdfDocument(data) as doc:
                            buf=io.BytesIO()
                            doc[n-1].render(scale=3).to_pil().save(buf,format='PNG')
                            result=subprocess.run(['tesseract','stdin','stdout','-l',ocr],input=buf.getvalue(),capture_output=True,check=True,timeout=120)
                            row['text']=result.stdout.decode('utf8')
                            row['ocr']=ocr
            except Exception as e:
                row.update(state='failed',error=str(e))
            row['text_sha256']=sha(row['text'])
            yield row

def ingest(db,root,file,ref='',layout='one',ocr=''):
    import pdfplumber,pypdf
    path=Path(file).resolve(strict=True)
    data=path.read_bytes()
    require(b'%PDF-' in data[:1024],'Invalid PDF')
    digest=sha(data)
    profile=js(dict(layout=layout,ocr=ocr,engine=pdfplumber.__version__,pypdf=pypdf.__version__,version=1))
    if ocr:
        require(shutil.which('tesseract'),'Tesseract not found')
        profile+=subprocess.check_output(['tesseract','--version']).decode().splitlines()[0]
    key=sha(digest+profile)
    ref=ref or 'local_'+digest
    folder=root/key
    with db:
        db.execute('BEGIN IMMEDIATE')
        existing=db.execute('SELECT pages FROM docs WHERE id=?',(key,)).fetchone()
        if not existing:
            rows=list(extract(data,layout,ocr))
            require(rows,'No pages')
            db.execute('INSERT INTO docs VALUES(?,?,?,?)',(key,digest,profile,len(rows)))
            for row in rows:
                db.execute('INSERT INTO pages VALUES(?,?,?)',(key,row['page'],js(row)))
                if row['state']!='failed':
                    db.execute('INSERT INTO search VALUES(?,?,?)',(key,row['page'],norm(row['text'])))
        db.execute('INSERT OR IGNORE INTO sources VALUES(?,?,?)',(key,str(path),ref))
        if existing:
            rows=[json.loads(t[0]) for t in db.execute('SELECT body FROM pages WHERE id=? ORDER BY p',(key,))]
        folder.mkdir(exist_ok=True)
        def save(name,content):
            p=folder/name
            if not p.exists() or p.read_bytes()!=content.encode():
                p.write_bytes(content.encode())
        save('manifest.json',js(dict(document=key,pdf_sha256=digest,profile=profile,pages=len(rows))))
        save('pages.jsonl',''.join(js(t)+'\n' for t in rows))
        save('fulltext.md','\n\n'.join('<!-- pdf_page: %d -->\n%s'%(t['page'],t['text']) for t in rows))
    return dict(document=key,ref=ref,reused=bool(existing),pages=len(rows),
                attention=[t['page'] for t in rows if t['state']!='indexed'])

def page_at(db,key,p):
    row=db.execute('SELECT body FROM pages WHERE id=? AND p=?',(key,p)).fetchone()
    require(row,'Unknown document or page')
    return json.loads(row[0])
def search(db,q,limit,doc=None):
    q=norm(q)
    require(q and 0<limit<=50,'query or limit invalid')
    where='search MATCH ?' if len(q)>=3 else 'instr(body,?)>0'
    term='"'+q.replace('"','""')+'"' if len(q)>=3 else q
    rows=db.execute('SELECT id,p,body FROM search WHERE '+where+' AND (? IS NULL OR id=?) ORDER BY rank,id,p LIMIT ?',(term,doc,doc,limit))
    for k,p,body in rows:
        i=max(body.find(q)-100,0)
        yield dict(document=k,page=p,candidate=body[i:i+300])
def source(db,key):
    for row in db.execute('SELECT path,digest FROM sources JOIN docs USING(id) WHERE id=?',(key,)):
        p=Path(row['path'])
        if p.is_file() and sha(p.read_bytes())==row['digest']:return p
    raise ValueError('Original unavailable or changed')
def candidate(db,key,p,start,end,printed,ref=None):
    source(db,key)
    refs={r[0] for r in db.execute('SELECT ref FROM sources WHERE id=?',(key,))}
    if not ref and len(refs)==1:ref=next(iter(refs))
    require(ref in refs,'Choose a valid --ref for this attachment')
    row=page_at(db,key,p)
    require(row['state']!='failed' and 0<=start<end<=len(row['text']),'Invalid page or offsets')
    text=row['text'][start:end]
    require(text.strip() and printed.strip() and '\n' not in printed,'Missing text or locator')
    record=dict(document=key,ref=ref,page=p,start=start,end=end,printed=printed,
                text=text,text_sha256=sha(text),page_sha256=sha(row['text']))
    eid='ev_'+sha(js(record))
    with db:db.execute('INSERT OR IGNORE INTO quotes VALUES(?,?)',(eid,js(record)))
    return dict(id=eid,**record)
def verify(db,eid):
    r=db.execute('SELECT body FROM quotes WHERE id=?',(eid,)).fetchone()
    require(r and 'ev_'+sha(r[0])==eid,'Missing or altered evidence '+eid)
    e=json.loads(r[0])
    k=e['document']
    source(db,k)
    t=page_at(db,k,e['page'])['text']
    require(sha(t)==e['page_sha256'] and t[e['start']:e['end']]==e['text'] and sha(e['text'])==e['text_sha256'],'Page mismatch')
    return e
def approve(db,eid,project,reviewer,reason):
    verify(db,eid)
    require(all(x.strip() for x in (project,reviewer,reason)),'Missing review record')
    with db:db.execute('INSERT INTO approvals VALUES(?,?,?,?,?)',(eid,project,reviewer,reason,datetime.now(timezone.utc).isoformat()))
def render(db,project,template):
    used={}
    def insert(m):
        eid=m[1]
        e=verify(db,eid)
        require(db.execute('SELECT 1 FROM approvals WHERE id=? AND project=?',(eid,project)).fetchone(),'Unreviewed quote for project')
        used[eid]=e
        return e['text']+' ['+e['ref']+', '+e['printed']+']'
    out=re.sub(r'\{\{quote:(ev_[0-9a-f]{64})\}\}',insert,template)
    require(used and '{{quote' not in out and not re.search(r'\b(?:TODO|AIREF|AIPO|AIGEN)\b',out),'Missing or unresolved markers')
    return out,used

def main():
    c=argparse.ArgumentParser(description=__doc__)
    c.add_argument('--library',type=Path,help="Defaults to the shared literature directory")
    sp=c.add_subparsers(dest='cmd',required=True)
    for name,fields in dict(ingest='file',search='query',page='document page',quote='document page start end printed',
                            approve='id project reviewer reason',render='project template output',audit='project template output').items():
        sub=sp.add_parser(name)
        for f in fields.split():
            sub.add_argument(f,type=int if f in ('page','start','end') else Path if f in ('file','template','output') else str)
        if name in ('ingest','quote'):sub.add_argument('--ref')
        if name=='ingest':
            sub.add_argument('--layout',choices=['one','two'],default='one')
            sub.add_argument('--ocr',default='')
        if name=='search':
            sub.add_argument('--limit',type=int,default=10)
            sub.add_argument('--document')
        if name=='approve':sub.add_argument('--confirmed-by-human',action='store_true',required=True)
    a=c.parse_args()
    a.library=a.library or default_library()
    if a.cmd!='ingest':
        require((a.library/'library.sqlite').is_file(),'No library index here. Check the shared path or ingest a PDF first.')
    db=connect(a.library)
    if a.cmd=='ingest':r=ingest(db,a.library,a.file,a.ref,a.layout,a.ocr)
    elif a.cmd=='search':r=list(search(db,a.query,a.limit,a.document))
    elif a.cmd=='page':
        r=page_at(db,a.document,a.page)
        r={k:r[k] for k in ('page','label','state','text')}
    elif a.cmd=='quote':r=candidate(db,a.document,a.page,a.start,a.end,a.printed,a.ref)
    elif a.cmd=='approve':
        approve(db,a.id,a.project,a.reviewer,a.reason)
        r={'recorded':a.id}
    else:
        out,used=render(db,a.project,a.template.read_bytes().decode('utf8'))
        receipt=a.output.with_name(a.output.name+'.evidence.json')
        snapshot=js(dict(project=a.project,template=sha(a.template.read_bytes()),output=sha(out),evidence=used))
        if a.cmd=='render':
            require(not receipt.exists() and not a.output.exists(),'Use a fresh output path')
            with a.output.open('xb') as f:f.write(out.encode())
            with receipt.open('xb') as f:f.write(snapshot.encode())
        else:
            require(a.output.read_bytes()==out.encode() and receipt.read_bytes()==snapshot.encode(),'Output or snapshot mismatch')
        r={'quotes':len(used),'output_sha256':sha(out)}
    print(js(r))
if __name__=='__main__':
    try:main()
    except Exception as err:
        print(str(err),file=sys.stderr)
        sys.exit(4)
