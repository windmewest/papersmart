"""Resolve one editable manuscript. No file creation unless --remember is given."""
import argparse
import json
from pathlib import Path

FORMATS={'md':'.md','word':'.docx'}

def resolve(root,fmt=None,file=None,remember=False):
    root=Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError('Expected an existing project folder')
    settings=root/'.papersmart-manuscript.json'
    if settings.is_symlink():
        raise ValueError('Use a project-local settings file')
    selected=None
    if file:
        selected=(root/file).resolve()
    elif settings.exists():
        prior=json.loads(settings.read_text(encoding='utf-8-sig'))['file']
        if fmt and Path(prior).suffix.lower()!=FORMATS[fmt]:
            raise ValueError('Changing the selected format requires an explicit file')
        if not fmt or Path(prior).suffix.lower()==FORMATS[fmt]:
            selected=(root/prior).resolve()
            if not selected.is_file() and not remember:
                raise ValueError('Saved manuscript is missing. Confirm its current path.')
    if selected is None:
        dirs=[root,root/'03_output/manuscript',root/'03_输出/正文']
        hits=[d/('paper'+ext) for d in dirs for ext in FORMATS.values() if (d/('paper'+ext)).is_file()]
        matches=[p for p in hits if not fmt or p.suffix==FORMATS[fmt]]
        if len(matches)>1 or (not matches and not fmt):
            raise ValueError('Choose a Markdown (.md) or Word (.docx) manuscript')
        if matches:
            selected=matches[0].resolve()
        elif hits:
            raise ValueError('A different manuscript exists. Specify the intended file explicitly.')
        else:
            zh=any((root/d).exists() for d in ('配置/项目配置.md','03_输出','01_草稿'))
            selected=(dirs[2 if zh else 1]/('paper'+FORMATS[fmt])).resolve()
    suffix=selected.suffix.lower()
    if not selected.is_relative_to(root) or suffix not in FORMATS.values() or selected.is_dir():
        raise ValueError('Expected Markdown or DOCX inside the selected project')
    if fmt and suffix!=FORMATS[fmt]:
        raise ValueError('Requested format and path disagree')
    entry={'format':'word' if suffix=='.docx' else 'md','file':selected.relative_to(root).as_posix()}
    if remember:
        if not selected.is_file():
            raise ValueError('Create and check the manuscript before saving this preference')
        settings.write_text(json.dumps(entry,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    return entry

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--project',type=Path,default=Path.cwd())
    cli.add_argument('--format',choices=FORMATS)
    cli.add_argument('--file',type=Path)
    cli.add_argument('--remember',action='store_true')
    a=cli.parse_args()
    try:
        print(json.dumps(resolve(a.project,a.format,a.file,a.remember),ensure_ascii=False))
    except (OSError,ValueError,KeyError) as exc:
        cli.exit(4,str(exc)+'\n')
