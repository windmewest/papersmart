import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).resolve().parents[2]/"papersmart-writing"/"scripts"/"audit_manuscript_contamination.py"),run_name="__main__")
