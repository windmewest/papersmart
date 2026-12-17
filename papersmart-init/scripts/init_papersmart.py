import runpy
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'papersmart-workspace'/'scripts'))
runpy.run_path(str(Path(__file__).resolve().parents[2]/"papersmart-workspace"/"scripts"/"init_papersmart.py"),run_name="__main__")
