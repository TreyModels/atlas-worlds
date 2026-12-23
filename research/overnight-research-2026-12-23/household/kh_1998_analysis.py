"""Read selected Cambodia survey fields into RAM only; send to local R pipe and write aggregates."""
import io,zipfile,subprocess
from pathlib import Path
import pyreadstat
here=Path(__file__).resolve().parent;p=Path('/Users/treymenefee/Downloads/KH_1998_NATIONALHEALTHSURVEY_11252026_218_266534.ZIP');cols=['QWEIGHT','QURBRUR','F106','F107','F208']
try:
 with zipfile.ZipFile(p) as z:d,_=pyreadstat.read_sav(io.BytesIO(z.read('KHIQ31SV/KHIQ31FL.SAV')),usecols=cols,apply_value_formats=False)
 r=subprocess.run(['/opt/homebrew/bin/Rscript',str(here/'kh_1998_runner.R')],input=d.to_csv(index=False,na_rep='').encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=here,timeout=180);print('status: complete; aggregate-only output' if r.returncode==0 else 'status: failed; diagnostic withheld')
except Exception as e:print('status: input or runtime unavailable; error class',type(e).__name__)
