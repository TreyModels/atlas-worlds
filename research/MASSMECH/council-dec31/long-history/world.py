from pathlib import Path
import pandas as pd
from zipfile import ZipFile
import hashlib
root=Path(__file__).resolve().parent
codes=set((root/'codes.txt').read_text().split())
a=root/'WDI.zip'
print('SHA256',hashlib.file_digest(a.open('rb'),'sha256').hexdigest(),flush=True)
with ZipFile(a) as z:
    print('Integrity',z.testzip(),flush=True)
    keys=['Country Code','Indicator Code']
    d=pd.read_csv(z.open('WDICSV.csv'),low_memory=False)
    year=[k for k in d.columns if k.isdigit()]
    d=d[d['Country Code'].isin(codes)].set_index(keys)[year].dropna(how='all')
    assert not d.index.duplicated().any()
    print(d.shape, d.notna().sum().sum(),len(d.index.unique(0)),len(d.index.unique(1)),year[0],year[-1],flush=True)
    d.to_csv(root/'wdi.csv.gz',compression={'method':'gzip','compresslevel':2,'mtime':0})
    s=d.stack().dropna().rename('value').reset_index()
    s.columns=['code','id','year','value']
    meta=pd.read_csv(z.open('WDISeries.csv'),low_memory=False).rename(columns={'Series Code':'id'})
    s.groupby('id').agg(first=('year','min'),last=('year','max'),countries=('code','nunique'),n=('year','size')).reset_index().merge(meta[['id','Topic','Indicator Name','Unit of measure','Source','License Type']],on='id',how='left').to_csv('wdi_coverage.csv',index=False)
    print(s.groupby('year').size().tail())
