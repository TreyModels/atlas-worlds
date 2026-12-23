"""Local aggregate-only runner: raw survey columns remain in memory, sent directly to local R via stdin; no raw extracts or logs."""
import io,zipfile,subprocess,sys
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent
ARCH=Path('/Users/treymenefee/Downloads/VN_2005_AIS_11252026_243_266534.ZIP')
MEMBER='VNIR52DT/VNIR52FL.DTA'
COLUMNS=['v005','v021','v022','v025','v106','v133','v190','v201','v012']
def main():
 try:
  with zipfile.ZipFile(ARCH) as z:
   frame=pd.read_stata(io.BytesIO(z.read(MEMBER)),columns=COLUMNS,convert_categoricals=False)
  payload=frame.to_csv(index=False,na_rep='').encode()
  p=subprocess.run(['/opt/homebrew/bin/Rscript',str(HERE/'vn_ais_runner.R')],input=payload,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=HERE,timeout=180)
  if p.returncode: print('status: aggregate computation failed; diagnostic intentionally withheld to prevent data disclosure');return 1
  print(p.stdout.decode().strip());return 0
 except Exception as e:
  print('status: local input or runtime unavailable; error class:',type(e).__name__);return 1
if __name__=='__main__':sys.exit(main())
