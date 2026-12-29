"""Aggregate data only. Rebuild from the Atlas tree at 1fa837eb."""
from pathlib import Path
import sys,hashlib,gzip
import pandas as pd
import numpy as np
root=Path(sys.argv[1]); dest=Path(__file__).resolve().parent/'data'
source=root/'research/MASSMECH'
old=root/'research/overnight-research-2026-12-23/mass-schooling-figures'
manifest=[]
def read(p,cols):
    manifest.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(root)))
    return pd.read_csv(p,usecols=cols.split(),low_memory=False)
def put(d,name):
    payload=d.to_csv(index=False,float_format='%.14g').encode()
    (dest/(name+'.csv.gz')).write_bytes(gzip.compress(payload,mtime=0))
k=['code','year','stage']
a=read(source/'sustained-expansion/countries/input.csv.gz','stage code year region roll age income P H W source notes real_total population roll_flag age_flag hhGDP_flag spend_flag')
a['stage']=a.stage.replace({'upper_secondary':'secondary'})
b=read(source/'motor-test/aggregate.csv.gz','stage code year urban fertility wage_emp')
b['stage']=b.stage.map({'1':'primary','3':'secondary','5T8':'tertiary'})
a=a.merge(b.dropna(subset=['stage']),how='left',on=k,validate='1:1')
p=read(source/'diagnostics-dec29/productivity.csv.gz','code year productivity')
a=a.merge(p,how='left',on=['code','year'],validate='m:1')
assert len(a)==217*27*3
a['fold']=a.code.apply(lambda c:int(hashlib.sha256(c.encode()).hexdigest(),16)%5)
assert not a.duplicated(k).any()
put(a.sort_values(['stage','code','year']),'national')
e=read(source/'entrant-coverage/windows.csv','level years code t three_plus_prior_entry')
e=e[(e.years==3)&e.three_plus_prior_entry]
r=read(old/'upper-tertiary-direction/source.csv.gz','code year entrant')
q=read(old/'entry-validation/annual_registers.csv','code year count classification flag')
flows=[]
for row in e.itertuples():
    yrs=[row.t-3,row.t,row.t+3]
    if row.level=='tertiary':
        y=r[r.code.eq(row.code)].set_index('year').loc[yrs,'entrant'].values
    else:
        h=q[(q.code==row.code)&q.year.isin(yrs)&(q['count']>0)]
        h=h[h.groupby('classification').year.transform('size')==3]
        y=h.set_index('year').loc[yrs,'count'].values
    assert len(y)==3 and (y>0).all()
    flows.append([row.code,row.t,row.level,*y])
put(pd.DataFrame(flows,columns=k+['prior','now','later']),'register')
d=read(source/'dhs-advantage/changes.csv','iso3 stage start end top0 bottom0 top1 bottom1').rename(columns={'iso3':'code'})
m=read(source/'four-tests/01/results/predictions.csv','iso variant overlap start end p0 r0 p1 r1')
m=m[(~m.overlap)&m.variant.isin(['primary','secondary','higher'])].rename(columns={'iso':'code','variant':'stage','p0':'bottom0','p1':'bottom1','r0':'top0','r1':'top1'}).drop(columns='overlap')
d[['top0','top1','bottom0','bottom1']]/=100
assert not set(d.code)&set(m.code)
z=pd.concat([d.assign(sample='DHS'),m.assign(sample='MICS')],ignore_index=True)
z['stage']=z.stage.replace({'higher':'tertiary'})
assert not z.duplicated(['sample','code','stage']).any()
put(z,'completion')
f=dest/'SOURCES.sha256'
if f.exists(): assert f.read_text()==''.join(t+'\n' for t in manifest)
else:f.write_text(''.join(t+'\n' for t in manifest))
print('National years, eligible entrant windows, survey pairs',len(a),len(flows),len(z))
