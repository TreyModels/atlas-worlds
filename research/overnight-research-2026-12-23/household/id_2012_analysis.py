"""Local aggregate-only IYARHS runner; data kept in RAM and local pipe, no individual extracts."""
import io,zipfile,subprocess
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ARCH=Path('/Users/treymenefee/Downloads/ID_2012_YOUNGADULTREPRODUCTIVEHEALTHSURVEY(IYARHS)_11252026_249_266534.ZIP');COLS=['ahclust','aprov','atype','aweight','ay103c','ay105a','ay307']
for sex,member in [('women','IDOD6CDT/IDYW6CFL.DTA'),('men','IDOD6CDT/IDYM6CFL.DTA')]:
 try:
  with zipfile.ZipFile(ARCH) as z:frame=pd.read_stata(io.BytesIO(z.read(member)),columns=COLS,convert_categoricals=False)
  r=subprocess.run(['/opt/homebrew/bin/Rscript',str(HERE/'id_2012_runner.R'),sex],input=frame.to_csv(index=False,na_rep='').encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=HERE,timeout=180)
  print(sex,'complete' if r.returncode==0 else 'failed; diagnostic withheld',flush=True)
 except Exception as e:print(sex,'unavailable',type(e).__name__,flush=True)
