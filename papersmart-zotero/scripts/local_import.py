"""Opt-in, local Zotero 10 importer for selected articles. No direct database access."""
import hashlib
import http.client
import json
import re
from urllib.parse import urlencode, urlsplit
from connector_guard import decide, doi as canonical_doi, page_rows, is_pdf
from zotero_read import token

class Local:
    def __init__(self):
        self.server = ''
        self.key = ''
        self.stopped = False
        self.call('GET','')
        if not self.server:
            raise ValueError('Zotero 10 local API required for writing')

    def call(self, method, path, body=None, headers=None, binary=False):
        h={'Host':'localhost:23119','Zotero-API-Version':'3'}
        if self.server:
            h['Zotero-Server-ID']=self.server
        if method!='GET' and path!='local/authorize' and not binary:
            if self.stopped:
                raise ValueError('Authorization stopped for this run')
            if not self.key:
                self.stopped=True
                auth=self.call('POST','local/authorize',{'appName':'PaperSmart Literature'})
                self.key=auth['key']
                self.remember=auth.get('remember',False)
                self.stopped=False
            h['Zotero-API-Key']=self.key
            if not self.remember:
                self.key=''
        if isinstance(body,(dict,list)):
            body=json.dumps(body).encode()
            h['Content-Type']='application/json'
        h.update(headers or {})
        conn=http.client.HTTPConnection('127.0.0.1',23119,timeout=120)
        try:
            conn.request(method,'/api/'+path,body,h)
            res=conn.getresponse()
            sid=res.getheader('Zotero-Server-ID')
            if res.status in (401,403,412,429) or (self.server and sid and sid!=self.server):
                self.stopped=True
                raise ValueError('Local authorization, instance or rate limit: '+str(res.status))
            if res.status not in (200,201,204):
                raise ValueError('Zotero HTTP '+str(res.status))
            if not self.server:
                self.server=sid
            raw=res.read()
            if binary or not raw or not path:
                return None
            if path.endswith('/file/view/url'):
                return raw.decode().strip()
            return json.loads(raw)
        finally:
            conn.close()

    def create(self,kind,data):
        response=self.call('POST','users/0/'+kind,[data])
        key=response.get('successful',{}).get('0',{}).get('key')
        if not key:
            raise ValueError('Zotero did not confirm creation. Reconcile before retry.')
        return token(key)

    def collection(self,key):
        result=self.call('GET','users/0/collections/'+token(key))
        if result['key']!=key:
            raise ValueError('Unexpected collection')
        return result['data']['name']

    def named_collection(self,name,create=False):
        if not isinstance(name,str) or not name.strip():
            raise ValueError('Expected a collection name')
        rows=self.call('GET','users/0/collections')
        matches=[r for r in rows if r['data']['name'].strip().casefold()==name.strip().casefold()]
        if len(matches)>1:
            raise ValueError('Ambiguous collection name. Select by key.')
        if matches:
            return token(matches[0]['key'])
        if not create:
            raise ValueError('Collection not found')
        return self.create('collections',dict(name=name.strip(),parentCollection=False))

    def article(self, record, collection):
        doi=canonical_doi(record.get('DOI'))
        base='users/0/items/'
        state,matches=decide(record,page_rows(lambda path:self.call('GET',path),base+'top'))
        if state not in ('new','existing'):
            raise ValueError('Check Zotero identity before import: '+state)
        if state=='existing':
            row=matches[0]
            k=token(row['key'])
            collections=row['data'].get('collections',[])
            if collection not in collections:
                self.call('PATCH',base+k,{'collections':collections+[collection]},
                          {'If-Unmodified-Since-Version':str(row['version'])})
        else:
            if not doi or record.get('route')=='connector':
                raise ValueError('Connector read-back pending. Do not create another parent.')
            record=dict(record, DOI=doi)
            data={k:record[k] for k in ('title','DOI','creators','publicationTitle','date','volume',
                    'issue','pages','url','abstractNote','language') if k in record}
            data.update(itemType='journalArticle',collections=[collection])
            k=self.create('items',data)
        actual=self.call('GET',base+k)['data']
        check,_=decide(record,[dict(key=k,data=actual)])
        if check!='existing' or collection not in actual.get('collections',[]):
            raise ValueError('Metadata read-back failed')
        return k

    def attach(self, parent, file):
        base='users/0/items/'
        data=file.read_bytes()
        md5=hashlib.md5(data,usedforsecurity=False).hexdigest()
        name=hashlib.sha256(data).hexdigest()+'.pdf'
        children=list(page_rows(lambda path:self.call('GET',path),base+token(parent)+'/children'))
        pending=[]
        other_pdf=False
        for item in children:
            d=item['data']
            if d.get('itemType')!='attachment':
                continue
            if d.get('parentItem')!=parent:
                raise ValueError('Attachment parent mismatch')
            if d.get('md5')==md5 and is_pdf(d):
                return token(item['key'])
            if d.get('filename')==name:
                if not d.get('md5') and d.get('linkMode')=='imported_file' and d.get('parentItem')==parent:
                    pending.append(token(item['key']))
                    continue
                raise ValueError('Prior attachment changed. Check before retry.')
            if is_pdf(d):
                other_pdf=True
        if other_pdf:
            raise ValueError('Existing PDF or pending sync. Review versions before attaching.')
        if len(pending)>1:
            raise ValueError('Ambiguous incomplete attachments')
        k=pending[0] if pending else self.create('items',dict(itemType='attachment',parentItem=parent,linkMode='imported_file',
            title='Full text PDF',contentType='application/pdf',filename=name))
        endpoint=base+k+'/file'
        h={'Content-Type':'application/x-www-form-urlencoded','If-None-Match':'*'}
        params=dict(md5=md5,filename=name,filesize=len(data),mtime=int(file.stat().st_mtime*1000))
        response=self.call('POST',endpoint,urlencode(params),h)
        if not response.get('exists'):
            u=urlsplit(response['url'])
            path=u.path
            if not re.fullmatch(r'/api/local/uploads/[A-Za-z0-9_-]+',path):
                raise ValueError('Unexpected upload target')
            self.call('POST',path[5:],data,{'Content-Type':response['contentType']},binary=True)
            self.call('POST',endpoint,urlencode({'upload':response['uploadKey']}),h)
        actual=self.call('GET',base+k)['data']
        if actual.get('md5')!=md5 or actual.get('parentItem')!=parent:
            raise ValueError('Attachment read-back failed')
        return k
