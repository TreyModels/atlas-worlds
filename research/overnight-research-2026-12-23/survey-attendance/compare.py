from pathlib import Path
import hashlib,json,re
from zipfile import ZipFile
import pandas as pd
D=Path(__file__).resolve().parent
p=Path.home()/'overnight-research-local/astra-inputs/OPRI-202602.zip'
s=pd.read_csv(D/'estimates.csv',dtype={'wave':str});s=s[s.status=='ok'].copy()
s['year']=s.wave.str.extract(r'(\d{4})').astype(int)
s['code']=s.country.map({'KH':'KHM','ID':'IDN','PH':'PHL','VN':'VNM'})
s['indicator']=s.sex.map({'all':'NERT.2.CP','male':'NERT.2.M.CP','female':'NERT.2.F.CP'})
parts=[]
with ZipFile(p) as z:
 for c in pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),usecols=['INDICATOR_ID','COUNTRY_ID','YEAR','VALUE'],chunksize=200000,low_memory=False):
  parts.append(c[c.COUNTRY_ID.isin(s.code.dropna().unique()) & c.INDICATOR_ID.isin(s.indicator.unique()) & c.YEAR.isin(s.year.unique())])
u=pd.concat(parts).rename(columns={'INDICATOR_ID':'indicator','COUNTRY_ID':'code','YEAR':'year','VALUE':'unesco'})
assert not u.duplicated(['indicator','code','year']).any()
r=s.merge(u,on=['indicator','code','year'],how='left',validate='many_to_one')
r['survey_minus_unesco']=r.estimate-r.unesco
r.to_csv(D/'comparison.csv',index=False)
print('matched',r.unesco.notna().sum(),'of',len(r),'cells')
print(r[r.unesco.notna()][['country','wave','sex','estimate','se','unesco','survey_minus_unesco']].round(1).to_string(index=False))
print('archive_sha256',hashlib.sha256(p.read_bytes()).hexdigest())
