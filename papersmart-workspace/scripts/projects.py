"""Read-only context for a paper. Explicit --switch updates legacy memory only."""
import argparse,json
from pathlib import Path
from paths import project_dir,shared_dir,language,check_target
from new_project import PATHS,read_language,update_active_project

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workspace',type=Path)
    cli.add_argument('--shared',type=Path)
    cli.add_argument('--project-dir',type=Path)
    cli.add_argument('--switch')
    a=cli.parse_args()
    root=a.workspace.resolve() if a.workspace else None
    lang=read_language(root,'auto') if root else 'en'
    shared=shared_dir(a.shared or (root/PATHS[lang]['shared'] if root else None))
    target=project_dir(a.project_dir)
    if a.switch:
        if not root or a.project_dir:cli.error('Use --workspace with --switch only')
        matches={p.resolve() for p in (root/a.switch,root/PATHS[lang]['projects']/a.switch) if p.is_dir()}
        if len(matches)!=1:cli.error('Specify one existing project directory')
        target=matches.pop()
        check_target(target,shared)
        update_active_project(root,str(target),lang)
    layout=language(target,lang)
    print(json.dumps(dict(project=str(target),shared=str(shared),library=str(shared/'literature'),
                          language=layout,output=str(target/PATHS[layout]['output'])),ensure_ascii=False))
if __name__=='__main__':
    main()
