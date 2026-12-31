from pathlib import Path
import pandas as pd
from zipfile import ZipFile
import numpy as np
import hashlib
root=Path(__file__).resolve().parent
raw=Path.home()/'overnight-research-local'
codes=set((root/'codes.txt').read_text().split())
path=raw/'entry-validation/opri-tail'
assert hashlib.sha256(path.read_bytes()).hexdigest()=='eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'
with ZipFile(path) as z:
    labels=pd.read_csv(z.open('OPRI_LABEL.csv'),dtype=str)
    labels.to_csv('uis_labels.csv',index=False)
    pieces=[]
    for chunk in pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),dtype={'INDICATOR_ID':str},chunksize=250000,low_memory=False):
        x=chunk[chunk.COUNTRY_ID.isin(codes)&chunk.VALUE.notna()].copy()
        x['VALUE']=pd.to_numeric(x.VALUE,errors='coerce')
        pieces.append(x.dropna(subset=['VALUE']))
    d=pd.concat(pieces,ignore_index=True)
    print(d.shape,d.INDICATOR_ID.nunique(),d.YEAR.min(),d.YEAR.max(),d.COUNTRY_ID.nunique(),flush=True)
    assert not d.duplicated(['INDICATOR_ID','COUNTRY_ID','YEAR']).any()
    d.to_csv('uis.csv.gz',index=False,compression={'method':'gzip','compresslevel':2,'mtime':0})
    d.groupby('INDICATOR_ID').agg(first=('YEAR','min'),last=('YEAR','max'),countries=('COUNTRY_ID','nunique'),n=('YEAR','size')).reset_index().merge(labels,on='INDICATOR_ID',how='left').to_csv('uis_coverage.csv',index=False)
