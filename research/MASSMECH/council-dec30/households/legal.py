"""Extract only published national counts of legally free and compulsory years.
Source UNESCO Institute for Statistics, SDG 4 February 2026 release.
https://download.uis.unesco.org/bdds/202602/SDG.zip
"""
import hashlib
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
root=Path(__file__).resolve().parent
source=root/'SDG-202602.zip'
print('SDG-202602.zip',hashlib.sha256(source.read_bytes()).hexdigest())
with ZipFile(source) as f:
    with f.open('SDG_DATA_NATIONAL.csv') as rows:
        x=pd.concat([p[p.INDICATOR_ID.isin(['YEARS.FC.COMP.1T3','YEARS.FC.FREE.1T3','YEARS.FC.COMP.02','YEARS.FC.FREE.02'])] for p in pd.read_csv(rows,dtype=str,keep_default_na=False,chunksize=100000)])
assert not x.duplicated(['COUNTRY_ID','YEAR','INDICATOR_ID']).any()
x=x.sort_values(['INDICATOR_ID','COUNTRY_ID','YEAR'])
x.to_csv(root/'national_law.csv',index=False)
for k,part in x.groupby('INDICATOR_ID'):
    p=part[pd.to_numeric(part.VALUE,errors='coerce').notna()]
    print(k,len(p),p.COUNTRY_ID.nunique(),p.YEAR.min(),p.YEAR.max(),'flags',p.groupby(['MAGNITUDE','QUALIFIER']).size().to_dict())
print('national_law.csv',hashlib.sha256((root/'national_law.csv').read_bytes()).hexdigest())
