"""Resolve the paper and shared resources independently, without writing files."""
import os
from pathlib import Path

def shared_dir(explicit=None):
    value = explicit or os.getenv('PAPERSMART_SHARED')
    setting = Path.home() / '.papersmart' / 'shared-path.txt'
    if not value and setting.is_file():
        value = setting.read_text(encoding='utf-8-sig').strip()
    if value:
        root = Path(value).expanduser()
        if not root.is_absolute():
            raise ValueError('Shared path must be absolute')
        return root.resolve()
    installed = Path(__file__).resolve().parents[3]
    if installed.name in ('shared', '共享'):
        return installed
    return (Path.home() / 'PaperSmart' / 'shared').resolve()

def project_dir(explicit=None):
    if explicit:
        return Path(explicit).expanduser().resolve()
    here = Path.cwd().resolve()
    for d in (here, *here.parents):
        if any((d / p).is_file() for p in ('.papersmart.json','config/project_config.md','配置/项目配置.md')):
            return d
    return here

def language(project, fallback='en'):
    en = any((project / d).exists() for d in ('01_draft','02_reference','03_output','config/project_config.md'))
    zh = any((project / d).exists() for d in ('01_草稿','02_参考','03_输出','配置/项目配置.md'))
    if en and zh:
        raise ValueError('Ambiguous language layout. Specify a language.')
    return 'zh' if zh else 'en' if en else fallback

def check_target(project,shared):
    if project.is_relative_to(shared) or project == shared.parent or project == Path(project.anchor):
        raise ValueError('Select a paper directory outside the shared resource tree')
