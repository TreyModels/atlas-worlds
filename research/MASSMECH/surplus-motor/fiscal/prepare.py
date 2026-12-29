import os, numpy as np,pandas as pd
from zipfile import ZipFile
from pathlib import Path
H=Path(os.getenv('H','../../../overnight-research-2026-12-23'))
idx=['code','year']
a=pd.read_csv(H/'cross-level-dec26/annual_panel.csv.gz',usecols=idx).set_index(idx)
p=a.join(pd.read_csv(H/'spending-growth-dec26/panel.csv.gz').set_index(idx)[['income','all']])
with ZipFile(Path.home()/'overnight-research-local/global-goals-dec26/GC.TAX.TOTL.GD.ZS.zip') as z:
 t=pd.read_csv(z.open(next(n for n in z.namelist() if n.startswith('API_'))),skiprows=4)
t=t.set_index('Country Code').filter(regex=r'^\d{4}$').rename(columns=int).stack()
p['tax_share']=t.where(t.between(0,100))
p.dropna(how='all').to_csv('annual.csv.gz',compression={'method':'gzip','mtime':0})
