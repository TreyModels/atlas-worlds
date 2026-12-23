"""Local aggregate-only 2017 youth-domain runner; no individual extracts."""
import io,zipfile,subprocess
from pathlib import Path
import pandas as pd
here=Path(__file__).resolve().parent;p=Path('/Users/treymenefee/Downloads/ID_2017_YOUNGADULTREPRODUCTIVEHEALTHSURVEY(IYARHS)_11252026_250_266534.ZIP')
def read(sub,name,cols):
 with zipfile.ZipFile(p) as z:
  with zipfile.ZipFile(io.BytesIO(z.read(sub))) as q:return pd.read_stata(io.BytesIO(q.read(name)),columns=cols,convert_categoricals=False)
for sex in ['women','men']:
 try:
  if sex=='women':
   cols=['qcluster','qprov','qtype','qweight','q106c','q107','q108','q701','q702','q813'];d=read('IDOD7ADT/IDIQ7ADT.ZIP','IDIQ7AFL.DTA',cols);d['eligible']=(d.q701==3)&(d.q702==3);d['edu']=d.q108.map({1:2,2:3,3:4,4:4,5:4});d.loc[d.q107==2,'edu']=0;d=d[['qcluster','qprov','qtype','qweight','q106c','edu','q813','eligible']]
  else:
   cols=['qcluster','qprov','qtype','qweight','qy107c','qy110a','qy307','qqtype'];d=read('IDOD7ADT/IDML7ADT.ZIP','IDML7AFL.DTA',cols);d['eligible']=d.qqtype==3;d=d[['qcluster','qprov','qtype','qweight','qy107c','qy110a','qy307','eligible']]
  d.columns=['ahclust','aprov','atype','aweight','ay103c','ay105a','ay307','eligible'];d['eligible']=d['eligible'].astype(int);r=subprocess.run(['/opt/homebrew/bin/Rscript',str(here/'id_2017_runner.R'),sex],input=d.to_csv(index=False,na_rep='').encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=here,timeout=180);print(sex,'complete' if r.returncode==0 else 'failed; diagnostic withheld',flush=True)
 except Exception as e:print(sex,'unavailable',type(e).__name__,flush=True)
