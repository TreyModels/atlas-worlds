"""Build the portable annual panel, from public aggregate tables only."""
from pathlib import Path
import pandas as pd,numpy as np,gzip,sys,hashlib
from zipfile import ZipFile
D=Path(__file__).resolve().parent
repo=Path(sys.argv[1]);raw=Path(sys.argv[2]);mm=repo/'research/MASSMECH'
src=[]
def take(f):
    src.append(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+(str(f.relative_to(repo)) if f.is_relative_to(repo) else f.name))
    return f
stages={'primary':'1','lower':'2','upper':'3','tertiary':'5T8'}
rolls=['20062','20064','20070','25053']
staff=['20162','20164','20170','25003']
ids={v:(s,f) for s,a,r,t in zip(stages,stages.values(),rolls,staff) for f,v in [('roll',r),('age','SAP.'+a),('staff',t)]}
with ZipFile(take(raw)) as z:
    reader=pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),dtype=str,keep_default_na=False,chunksize=200000)
    o=pd.concat([v[v.INDICATOR_ID.isin(ids)] for v in reader])
o['code']=o.COUNTRY_ID;o['year']=o.YEAR.astype(int)
o['stage']=o.INDICATOR_ID.map(lambda s:ids[s][0]);o['field']=o.INDICATOR_ID.map(lambda s:ids[s][1])
o['value']=pd.to_numeric(o.VALUE,errors='coerce')
o['flag']=(o.MAGNITUDE.str.strip()+' '+o.QUALIFIER.str.strip()).str.strip()
idx=['code','year','stage']
def wide(key):return o.pivot(index=idx,columns='field',values=key)
a=wide('value').join(wide('flag').add_suffix('_flag')).reset_index()
w=pd.read_csv(take(mm/'stage-mechanisms/data/aggregate.csv.gz'),low_memory=False)
q=pd.concat([w[w.stage.eq('secondary')].assign(stage='lower'),w.replace({'stage':{'secondary':'upper'}})])
x=q[idx+['region','fold','income','fertility','urban','wage_emp','W','source','notes','real_total','population','spend_flag','H','electricity','dpt']].copy()
x=x.merge(a,on=idx,how='left',validate='1:1')
k=pd.read_csv(take(mm/'motor-test/aggregate.csv.gz'),dtype={'stage':str})
k['stage']=k.stage.map({a:s for s,a in stages.items()})
k['private_share']=k.private_share.where(k.private.notna()&k.public.notna())
x=x.merge(k[idx+['private_share']],on=idx,how='left',validate='1:1')
d=pd.read_csv(take(mm/'stage-mechanisms/data/duration.csv'))
x=x.merge(d.rename(columns={'years':'duration'}),on=['code','year'],how='left',validate='m:1')
x=x.sort_values(['stage','code','year']).reset_index(drop=True)
for f in ['age','roll','staff','income','duration','real_total','population']:
    x[f]=x[f].where(x[f].gt(0))
x['ratio']=100*x.roll/x.age
x['clean']=(x.ratio.notna()&x.age_flag.fillna('').eq('')&x.roll_flag.fillna('').eq('')).astype(int)
assert not x.duplicated(idx).any() and len(x)==217*4*27
assert x.groupby(['code','stage']).year.diff().dropna().eq(1).all()
s=''.join(y+'\n' for y in src)
d=D/'data';m=d/'UPSTREAM.sha256'
if m.exists():assert m.read_text()==s
m.write_text(s)
(d/'panel.csv.gz').write_bytes(gzip.compress(x.to_csv(index=False,float_format='%.16g').encode(),mtime=0))
print('panel',x.shape); print(x.groupby('stage')[['age','roll','staff','income','W','real_total','private_share']].count())
