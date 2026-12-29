"""Build only the aggregate data used in the comparison. No source record from a household survey."""
import sys,hashlib,json,gzip
from pathlib import Path
import pandas as pd,numpy as np
root=Path(sys.argv[1]);aux=Path(sys.argv[2])
p=root/'research/MASSMECH'
d=Path(__file__).resolve().parent/'data'
refs=[]
def get(a):
    refs.append(hashlib.sha256(a.read_bytes()).hexdigest()+'  '+str(a.relative_to(root) if a.is_relative_to(root) else a.relative_to(aux)))
    return a
def read(a):return pd.read_csv(get(a),low_memory=False)
k=['code','year']
x=read(p/'regional-alternatives/data/national.csv.gz')
assert not x.duplicated(k+['stage']).any()
for file in ['links.csv','duration.csv']:
    (d/file).write_bytes(get(p/'regional-alternatives/data'/file).read_bytes())
u=read(p/'motor-test/aggregate.csv.gz')
e=u[u.stage=='1'][k+['electricity']]
x=x.merge(e,on=k,how='left',validate='m:1')
lower=u[u.stage=='2'][k+['roll','age']].copy()
lower['lower']=100*lower.roll/lower.age.where(lower.age>0)
x=x.merge(lower[k+['lower']],on=k,how='left',validate='m:1')
t=read(p/'surplus-motor/fiscal/annual.csv.gz')
x=x.merge(t[k+['tax_share']],on=k,how='left',validate='m:1')
h=read(p/'persistence-hysteresis/household.csv').rename(columns={'real_total':'purchases','flag':'purchase_flag'})
x=x.merge(h[k+['stage','purchases','purchase_flag']],on=k+['stage'],how='left',validate='1:1')
z=read(root/'research/overnight-research-2026-12-23/mass-schooling-figures/outcome-matrix/rank-entry/stocks.csv')
z=z[z.stage.isin(['lower','upper','tertiary'])].pivot(index=k,columns='stage',values='pct').add_prefix('adult_')
x=x.merge(z.reset_index(),on=k,how='left',validate='m:1')
v=json.loads(get(aux/'SH.IMM.IDPT.json').read_text())[1]
v=pd.DataFrame([[i['countryiso3code'],int(i['date']),i['value']] for i in v if i['value'] is not None],columns=k+['dpt'])
x=x.merge(v[v.code.isin(x.code)],on=k,how='left',validate='m:1')
ilo=read(aux/'ilo_activity')
ilo=ilo[ilo.sex.eq('SEX_T')&ilo.source.str.startswith(('BA:','BB:'))&ilo.obs_status.isna()&ilo.time.between(1998,2024)]
for name,var,den in [('farm','ECO_SECTOR_AGR','ECO_SECTOR_TOTAL'),('admin','ECO_ISIC4_O','ECO_ISIC4_TOTAL')]:
    w=ilo[ilo.classif1.isin([var,den])].pivot(index=['ref_area','time','source'],columns='classif1',values='obs_value').dropna().reset_index()
    w[name]=100*w[var]/w[den].where(w[den]>0)
    # Fixed priority by source string at the date. No choice based on future completeness.
    w=w[w[name].between(0,100)].sort_values('source').drop_duplicates(['ref_area','time']).rename(columns={'ref_area':'code','time':'year'})
    x=x.merge(w[k+[name]],how='left',on=k,validate='m:1')
assert len(x)==217*3*27
x=x.sort_values(['code','stage','year'])
(d/'aggregate.csv.gz').write_bytes(gzip.compress(x.to_csv(index=False,float_format='%.14g').encode(),mtime=0))
f=d/'SOURCES.sha256'
manifest=''.join(e+'\n' for e in refs)
if f.exists():assert manifest==f.read_text()
else:f.write_text(manifest)
print(x[['electricity','lower','tax_share','purchases','adult_upper','adult_lower','dpt','farm','admin']].count())
