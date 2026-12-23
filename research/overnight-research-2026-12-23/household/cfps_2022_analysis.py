"""Aggregate-only local CFPS runner; data remain in RAM and local R stdin pipe."""
import io,subprocess
from pathlib import Path
import pandas as pd
here=Path(__file__).resolve().parent;root=Path('/Users/treymenefee/Downloads/CFPS/2022');hits=list(root.rglob('cfps2022person_*.dta'));cols=['age','gender','cfps2022edu','urban22','rswt_natcs22n','child16n']
try:
 if len(hits)!=1:raise RuntimeError('input absent or ambiguous')
 d=pd.read_stata(hits[0],columns=cols,convert_categoricals=False);p=subprocess.run(['/opt/homebrew/bin/Rscript',str(here/'cfps_2022_runner.R')],input=d.to_csv(index=False,na_rep='').encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=here,timeout=180);print('status: complete; aggregate-only output' if p.returncode==0 else 'status: failed; diagnostic withheld')
except Exception as e:print('status: input or runtime unavailable; error class',type(e).__name__)
