"""Local in-memory 2007 IYARHS aggregate-only processor."""
import io,zipfile,subprocess
from pathlib import Path
import pandas as pd
here=Path(__file__).resolve().parent;archive=Path('/Users/treymenefee/Downloads/ID_2007_YOUNGADULTREPRODUCTIVEHEALTHSURVEY(IYARHS)_11252026_249_266534.ZIP');cols=['qcluster','qhstrata','qtype','qweight','qy103c','qy105a','qy305','qqtype','qqsex']
try:
 with zipfile.ZipFile(archive) as z:d=pd.read_stata(io.BytesIO(z.read('IDOD5ADT/IDOD5AFL.DTA')),columns=cols,convert_categoricals=False)
 for sex,code in [('women',2),('men',1)]:
  sub=d[(d.qqtype==3)&(d.qqsex==code)][cols[:7]].copy();sub.columns=['ahclust','aprov','atype','aweight','ay103c','ay105a','ay307'];p=subprocess.run(['/opt/homebrew/bin/Rscript',str(here/'id_2007_runner.R'),sex],input=sub.to_csv(index=False,na_rep='').encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=here,timeout=180);print(sex,'complete' if p.returncode==0 else 'failed; diagnostic withheld',flush=True)
except Exception as e:print('status: input unavailable; error class',type(e).__name__)
