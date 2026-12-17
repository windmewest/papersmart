import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).resolve().parents[2]/"papersmart-zotero"/"scripts"/"install_cnki.py"),run_name="__main__")
