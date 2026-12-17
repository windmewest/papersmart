"""Read physical Markdown lines and apply a scoped, revision-checked replacement."""
import argparse
import difflib
import hashlib
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

BOM = b'\xef\xbb\xbf'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def lines(data):
    text = data.removeprefix(BOM).decode('utf-8')
    return re.findall(r'[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+$', text)

def update(path, first, last, replacement=None, expected=None, apply=False):
    if path.suffix.lower() != '.md' or path.is_symlink():
        raise ValueError('Choose a regular Markdown file')
    before = path.read_bytes()
    source = lines(before)
    if last is None:
        last = len(source)
    if not 1 <= first <= last <= len(source):
        raise ValueError(f'Invalid range, file has {len(source)} lines')
    out = [f'sha256={digest(before)} lines={len(source)}']
    if replacement is None:
        if apply:
            raise ValueError('Missing replacement')
        return '\n'.join(out + [f'{n:6} | {source[n-1].rstrip(chr(10)+chr(13))}' for n in range(first,last+1)])
    if expected != digest(before):
        raise ValueError('Manuscript changed. Read the current lines and relocate the edit.')
    original = ''.join(source[first-1:last])
    line_end = re.search(r'\r\n|\r|\n', original) or re.search(r'\r\n|\r|\n', ''.join(source))
    sep = line_end.group() if line_end else '\n'
    new = sep.join(line.rstrip('\r\n') for line in lines(replacement))
    if replacement and original.endswith(('\n','\r')):
        new += sep
    markers = r'\{\{quote:[^}]+\}\}|\[\^[^\]\n]+\]|(?<!\w)@[\w.:/-]+[\w-]|\[\d+(?:\s*[,–-]\s*\d+)*\]'
    if re.findall(markers,original) != re.findall(markers,new):
        raise ValueError('Protected evidence changed. Use the AIREF verification workflow.')
    text = ''.join(source[:first-1]) + new + ''.join(source[last:])
    after = (BOM if before.startswith(BOM) else b'') + text.encode('utf8')
    out.extend(line.rstrip('\r\n') for line in difflib.unified_diff(source,lines(after),'before','after',n=2))
    if apply and after != before:
        mode = stat.S_IMODE(path.stat().st_mode)
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False,suffix='.tmp') as temp:
            staged = Path(temp.name)
            temp.write(after)
        try:
            staged.chmod(mode)
            if path.read_bytes()!=before:
                raise ValueError('Concurrent change detected. Read again.')
            os.replace(staged,path)
        finally:
            staged.unlink(missing_ok=True)
    out.append(('applied' if apply else 'preview') + ' sha256=' + digest(after))
    return '\n'.join(out)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('path',type=Path)
    cli.add_argument('first',type=int,nargs='?',default=1)
    cli.add_argument('last',type=int,nargs='?')
    cli.add_argument('--replace',type=Path,help='UTF-8 replacement file, empty to remove lines')
    cli.add_argument('--expect',help='sha256 from read operation')
    cli.add_argument('--apply',action='store_true')
    a=cli.parse_args()
    try:
        if a.replace and a.last is None:
            cli.error('Specify the inclusive first and last line to edit')
        print(update(a.path,a.first,a.last,a.replace.read_bytes() if a.replace else None,a.expect,a.apply))
    except (ValueError,OSError) as err:
        cli.exit(4,str(err)+'\n')
