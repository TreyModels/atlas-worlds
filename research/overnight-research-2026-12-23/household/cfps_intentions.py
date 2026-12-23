"""Local aggregate-only CFPS two-wave process; no raw data saved."""
import subprocess
from pathlib import Path
import pandas as pd
here=Path(__file__).resolve().parent
for year in (2020,2022):
 try:
  hits=list((Path('/Users/treymenefee/Downloads/CFPS')/str(year)).rglob('cfps'+str(year)+'person_*.dta'))
  if len(hits)!=1:raise RuntimeError('input unavailable or ambiguous')
  suffix=str(year)[2:]; cols=['age','gender','cfps'+str(year)+'edu','urban'+suffix,'rswt_natcs'+suffix+'n','qka205'];d=pd.read_stata(hits[0],columns=cols,convert_categoricals=False);d.columns=['age','gender','education','urban','weight','intent'];p=subprocess.run(['/opt/homebrew/bin/Rscript',str(here/'cfps_intentions.R'),str(year)],input=d.to_csv(index=False,na_rep='').encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=here,timeout=180);print(year,'complete' if p.returncode==0 else 'failed; details withheld',flush=True)
 except Exception as e:print(year,'input unavailable',type(e).__name__,flush=True)
