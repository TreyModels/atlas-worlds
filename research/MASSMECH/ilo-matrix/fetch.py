"""Cache ILOSTAT bulk indicator files outside version control."""
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import os
from pathlib import Path
import time
import pandas as pd
import requests

here = Path(__file__).resolve().parent
cache = Path.home()/'overnight-research-local/massmech-ilo'
cache.mkdir(parents=True,exist_ok=True)
catalogue = pd.read_csv(here/'catalogue.csv')
def reason(row):
    if row.freq!='A': return 'subannual frequency'
    if row['n.ref_area']<10: return 'fewer than ten areas in catalogue'
    if min(2024,row['data.end'])-max(1990,row['data.start'])<10: return 'span shorter than ten years'
    return ''
def fetch(row):
    url='https://rplumber.ilo.org/data/indicator'
    reason_text=reason(row)
    path=cache/(row.id+'.csv.gz')
    if reason_text:return (row.id,reason_text,'')
    for attempt in range(3):
        try:
            if not path.exists():
                params=dict(id=row.id,type='code',format='.csv.gz',timefrom=1990,timeto=2024)
                response=requests.get(url,params=params,timeout=(15,100))
                response.raise_for_status()
                body=response.content
                if body[:2]!=b'\x1f\x8b':raise ValueError(body[:70])
                tmp=path.with_suffix('.part');tmp.write_bytes(body);tmp.replace(path)
            return (row.id,'cached',hashlib.sha256(path.read_bytes()).hexdigest())
        except Exception as exc:
            error=str(exc)[:180]; time.sleep(attempt+1)
    return(row.id,error,'')
if __name__=='__main__':
    with ThreadPoolExecutor(8) as pool:
        rows=list(pool.map(fetch,[r for _,r in catalogue.iterrows()]))
    pd.DataFrame(rows,columns=['id','status','sha256']).to_csv(here/'retrieval.csv',index=False)
