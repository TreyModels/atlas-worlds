"""Rebuild the aggregate extracts. Inputs: prior release, SDG zip, OECD CSV."""
from pathlib import Path
import sys, hashlib
from zipfile import ZipFile
import pandas as pd
import numpy as np
import gzip
D=Path(__file__).resolve().parent
def check(path, expected):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==expected,path.name
    return path
P=Path(sys.argv[1])
uis=check(Path(sys.argv[2]),'cb74bb6a8d81f4aed1a173732545954a1ddd09008dbd55a4a14a4036723b0fea')
oe=check(Path(sys.argv[3]),'21a88e4dae9da627857f63b75a11fc3289211c40d457abe66c588673d1956ccd')
if (D/'oe_data.csv.gz').exists():
    assert gzip.decompress((D/'oe_data.csv.gz').read_bytes())==oe.read_bytes()
else:
    (D/'oe_data.csv.gz').write_bytes(gzip.compress(oe.read_bytes(),mtime=0))
def save(d,name):
    d.to_csv(D/(name+'.csv'),index=False,float_format='%.15g')
a=pd.read_csv(check(P/'main_cases.csv','4135dd0682d6730aa2025528eaf240ef6e0ef3e09f6dc55c25b18f4c0fae087b'))
events=a[['id','code','stage','t','still_low','known_above_cut','known_recovered']].drop_duplicates()
assert len(events)==54 and events.id.is_unique
av=a[a.outcome.isin(['household','government'])].pivot(index='id',columns='outcome',values='after').notna().all(axis=1)
events['prior_pair']=events.id.map(av)
save(events,'dates')
keys=['code','year','stage']
pop=pd.read_csv(check(P/'government/spending.csv','fb09dbb4b5d7c50108ecfb6ddb0d6fb85b95337cefa3fcc9f8326c3fea4cecdc'))[keys+['population']]
O=pd.read_csv(oe)
assert O.MEASURE.eq('EXP').all() and O.EXP_DESTINATION.eq('INST_EDU').all() and O.EXPENDITURE_TYPE.eq('DIR_EXP').all()
assert O.PRICE_BASE.eq('Q').all() and O.UNIT_MEASURE.eq('USD_PPP').all() and O.UNIT_MULT.eq(6).all() and O.BASE_PER.eq(2015).all()
O['stage']=O.EDUCATION_LEV.map({'ISCED11_1':'primary','ISCED11_2_3':'secondary','ISCED11_5T8':'tertiary'})
O['source']=O.EXP_SOURCE.map({'S13':'g','S14':'h','_T':'z','S1D_NON_EDU':'private','S1D_NON_EDU_O':'other','S2':'intl'})
assert O.stage.notna().all() and O.source.notna().all()
O=O.rename(columns={'REF_AREA':'code','TIME_PERIOD':'year'})
def pivot(X,price,flag):
    Y=X.pivot(index=keys,columns='source',values=price)
    F=X.pivot(index=keys,columns='source',values=flag).add_prefix('flag_')
    return Y.join(F).reset_index()
u=pivot(O,'OBS_VALUE','OBS_STATUS').merge(pop,how='left',on=keys,validate='1:1')
save(u,'oecd_input')
ids={f'XUNIT.PPPCONST.{s}.{v}.FFNTR':(k,h)
     for s,k in zip(['1','2T3','5T8'],['primary','secondary','tertiary'])
     for v,h in zip(['FSGOV','FSHH'],['g','h'])}
with ZipFile(uis) as z:
    it=pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=250000,keep_default_na=False,
                   dtype={'INDICATOR_ID':str,'VALUE':str})
    f=pd.concat(w for x in it if len(w:=x[x.INDICATOR_ID.isin(ids)]))
f=f[f.YEAR<=2024].rename(columns={'COUNTRY_ID':'code','YEAR':'year'})
f['VALUE']=pd.to_numeric(f.VALUE,errors='coerce')
f['source']=f.INDICATOR_ID.map(lambda j:ids[j][1])
f['stage']=f.INDICATOR_ID.map(lambda j:ids[j][0])
f['flag']=f.MAGNITUDE.where(f.MAGNITUDE.ne(''),f.QUALIFIER)
f.loc[f.MAGNITUDE.ne(''),'VALUE']=np.nan
save(pivot(f,'VALUE','flag'),'uis_input')
