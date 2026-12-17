"""Inspect or change a verified plain text selection in a saved Word document."""
import argparse
from copy import deepcopy
from difflib import SequenceMatcher
import hashlib
import io
import os
from pathlib import Path
import re
import tempfile
from zipfile import ZipFile

from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.text.run import Run

PART='word/document.xml'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def paragraphs(doc):
    return doc.element.body.xpath('.//w:p[not(ancestor::w:p)]')

def text(p):
    return ''.join(t.text or '' for t in p.xpath('.//w:t'))

def inspect(path,query=None):
    data=path.read_bytes()
    doc=Document(io.BytesIO(data))
    return sha(data),[(i,text(p)) for i,p in enumerate(paragraphs(doc),1)
                      if not query or query in text(p)]

def span_runs(doc,target,start,end):
    # Never flatten a drawing, a field result, or a range with markup.
    depth=0
    for p in paragraphs(doc):
        if p is target:
            break
        for f in p.xpath('.//w:fldChar'):
            kind=f.get(qn('w:fldCharType'))
            depth+=int(kind=='begin')-int(kind=='end')
    if depth or target.xpath('ancestor::w:sdt|ancestor::w:ins|ancestor::w:del|.//w:ins|.//w:del|.//w:fldChar|.//w:instrText|.//w:fldSimple|.//w:commentRangeStart|.//w:commentRangeEnd'):
        raise ValueError('Protected Word structure. Use a native Word range.')
    cursor=0
    owners=[]
    chosen=[]
    for child in target:
        value=text(child)
        edge=cursor+len(value)
        if cursor<end and edge>start:
            if child.tag!=qn('w:r') or any(t.tag not in (qn('w:rPr'),qn('w:t')) for t in child):
                raise ValueError('Selection crosses non-text markup')
            chosen.append(child)
            owners.extend([child]*len(value))
        cursor=edge
    if not chosen or len(owners)<end-start:
        raise ValueError('No editable run')
    for left,right in zip(chosen,chosen[1:]):
        if left.getnext() is not right:
            raise ValueError('Selection crosses a bookmark or drawing')
    before=''.join(text(r) for r in target[:target.index(chosen[0])])
    return chosen,owners,len(before)

def replace(data,number,old,new,offset=None,highlight=True):
    if not old or any(s in old+new for s in '\n\r\t') or old==new:
        raise ValueError('Expected a changed, single-paragraph plain text selection')
    doc=Document(io.BytesIO(data))
    for flag,attr in [('trackRevisions','val'),('documentProtection','enforcement')]:
        for node in doc.settings.element.findall(qn('w:'+flag)):
            if node.get(qn('w:'+attr),'1').lower() not in ('false','off','0'):
                raise ValueError('Tracking or protection is enabled. Use native Word.')
    ps=paragraphs(doc)
    if not 1<=number<=len(ps):
        raise ValueError('Invalid paragraph index')
    p=ps[number-1]
    full=text(p)
    if offset is None:
        offset=full.find(old)
        if offset<0 or full.find(old,offset+1)>=0:
            raise ValueError('Missing or ambiguous text. Check paragraph and offset.')
    end=offset+len(old)
    if offset<0 or full[offset:end]!=old:
        raise ValueError('Selection and current text disagree')
    wanted=full[:offset]+new+full[end:]
    protected=r'\{\{quote:[^}]+\}\}|\[\^[^\]\n]+\]|(?<!\w)@[\w.:/-]+[\w-]|\[\d+(?:\s*[,–-]\s*\d+)*\]'
    if re.findall(protected,full)!=re.findall(protected,wanted):
        raise ValueError('Citation changed. Verify it separately.')
    chosen,owners,base=span_runs(doc,p,offset,end)
    a,b=offset-base,end-base
    local=''.join(text(r) for r in chosen)
    parts=[]
    def emit(owner,s,changed):
        if not s:
            return
        if parts and parts[-1][0] is owner and parts[-1][2]==changed:
            parts[-1][1]+=s
        else:
            parts.append([owner,s,changed])
    def keep(i,j):
        for n in range(i,j):
            emit(owners[n],local[n],False)
    keep(0,a)
    for kind,i,j,u,v in SequenceMatcher(None,old,new,autojunk=False).get_opcodes():
        if kind=='equal':
            keep(a+i,a+j)
        elif kind=='replace' and j-i==v-u:
            for n,ch in enumerate(new[u:v]):
                emit(owners[a+i+n],ch,True)
        elif kind!='delete':
            styles={r.rPr.xml.encode() if r.rPr is not None else b'' for r in owners[a+i:a+j]}
            if len(styles)>1:
                raise ValueError('Mixed formatting requires native Word.')
            emit(owners[min(a+i,b-1)],new[u:v],True)
    keep(b,len(local))
    pivot=chosen[0]
    for owner,value,changed in parts:
        clone=deepcopy(owner)
        run=Run(clone,None)
        run.text=value
        if changed and highlight:
            run.font.highlight_color=WD_COLOR_INDEX.YELLOW
        pivot.addprevious(clone)
    for r in chosen:
        p.remove(r)
    if text(p)!=wanted:
        raise ValueError('Unexpected text difference')
    out=io.BytesIO()
    with ZipFile(io.BytesIO(data)) as src,ZipFile(out,'w') as dst:
        if any(n.startswith('_xmlsignatures/') for n in src.namelist()):
            raise ValueError('Signed document. Prepare an unsigned working copy first.')
        for item in src.infolist():
            payload=doc.part.blob if item.filename==PART else src.read(item)
            dst.writestr(item,payload)
    checked=Document(io.BytesIO(out.getvalue()))
    if [text(t) for t in paragraphs(checked)]!=[text(t) for t in ps]:
        raise ValueError('Document round-trip failed')
    return out.getvalue()

def edit(path,expected,number,old,new,offset=None,highlight=True,output=None):
    if path.is_symlink() or path.suffix.lower()!='.docx':
        raise ValueError('Expected a saved .docx')
    data=path.read_bytes()
    if sha(data)!=expected:
        raise ValueError('File changed. Re-read the selected text.')
    after=replace(data,number,old,new,offset,highlight)
    if output is not None:
        if output.suffix.lower()!='.docx':
            raise ValueError('Expected DOCX output')
        with output.open('xb') as f:
            f.write(after)
    else:
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False,suffix='.docx') as f:
            stage=Path(f.name)
            f.write(after)
        try:
            stage.chmod(path.stat().st_mode & 0o777)
            if path.read_bytes()!=data or (path.parent/('~$'+path.name)).exists():
                raise ValueError('Document changed or open. Use Word selection or a separate output.')
            os.replace(stage,path)
        finally:
            stage.unlink(missing_ok=True)
    return sha(after)

if __name__=='__main__':
    c=argparse.ArgumentParser(description=__doc__)
    c.add_argument('file',type=Path)
    c.add_argument('--find')
    c.add_argument('--paragraph',type=int)
    c.add_argument('--offset',type=int)
    c.add_argument('--new')
    c.add_argument('--expect')
    c.add_argument('--no-highlight',action='store_true')
    mode=c.add_mutually_exclusive_group()
    mode.add_argument('--output',type=Path)
    mode.add_argument('--apply',action='store_true')
    a=c.parse_args()
    try:
        if a.apply or a.output:
            if not (a.find and a.paragraph and a.expect and a.new is not None):
                c.error('Supply paragraph, original text, replacement and expected hash')
            print(edit(a.file,a.expect,a.paragraph,a.find,a.new,a.offset,not a.no_highlight,a.output))
        else:
            version,matches=inspect(a.file,a.find)
            print('sha256='+version)
            for n,t in matches:
                if not a.paragraph or a.paragraph==n:
                    print(n,t)
    except (OSError,ValueError) as exc:
        c.exit(4,str(exc)+'\n')
