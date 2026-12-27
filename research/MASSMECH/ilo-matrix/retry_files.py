"""Retry transient bulk failures against the equivalent trailing-slash endpoint."""
import hashlib
import requests
import pandas as pd
from fetch import here,cache,catalogue
a=pd.read_csv(here/'retrieval.csv')
for ix,row in a[a.sha256.isna() & ~a.status.isin(['subannual frequency','span shorter than ten years','fewer than ten areas in catalogue'])].iterrows():
    meta=catalogue.set_index('id').loc[row.id]
    params={'id':row.id,'timefrom':max(int(meta['data.start']),1990),'timeto':min(int(meta['data.end']),2024),'format':'.csv.gz','type':'code'}
    resp=requests.get('https://rplumber.ilo.org/data/indicator/',params=params,timeout=90)
    if resp.ok and resp.content[:2]==b'\x1f\x8b':
        file=cache/(row.id+'.csv.gz')
        tmp=file.with_suffix('.part')
        tmp.write_bytes(resp.content);tmp.replace(file)
        a.loc[ix,['status','sha256']]=['cached',hashlib.sha256(resp.content).hexdigest()]
    print(row.id,resp.status_code,flush=True)
a.to_csv(here/'retrieval.csv',index=False)
