"""Frozen comparison of aid disbursements and earlier versus later primary school changes."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal, getcontext
from hashlib import sha256
import os
from pathlib import Path
from statistics import mean
for name in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:
    os.environ[name]='1'
import numpy as np
getcontext().prec=64
root=Path(__file__).resolve().parent
for name,expected in [
    ('PLAN.md','ba1577af08b7885cfa9686f3b0cf121287ca8fdaa0bc769364a1c41583acd9e4'),
    ('national.csv','76cd16febbc4c8059e3f8f10334415676e6f6832161f63443a23e0f21e01c7f4')]:
    assert sha256((root/name).read_bytes()).hexdigest()==expected

def save(name,rows):
    with (root/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

with (root/'national.csv').open(newline='') as f:
    panel=list(csv.DictReader(f))
keys=[(r['code'],int(r['t'])) for r in panel]
assert keys==sorted(set(keys)) and len(keys)==202
usable=[]
audit=[]
for r in panel:
    d={k:Decimal(x) for k,x in r.items() if k not in ('code','t')}
    assert all(v.is_finite() for v in d.values())
    assert all(v>0 for k,v in d.items() if not k.startswith('aid'))
    adj=min(d['aid0'],d['aid1'])<0
    audit.append(dict(code=r['code'],t=r['t'],negative_adjustment=int(adj)))
    if not adj:usable.append((r['code'],int(r['t']),d))
save('eligibility',audit)
if len({c for c,t,x in usable})<30:
    raise SystemExit('Stop at coverage')
def sign(d):
    return (d>0)-(d<0)
def delta(d,key,time):
    return sign(d[key+'_'+time+'1']-d[key+'_'+time+'0'])
def ratio(d,key,time):
    a,b=time+'0',time+'1'
    return sign(d[key+'_'+b]*d['population_'+a]-d[key+'_'+a]*d['population_'+b])
def same(d,s):
    return int(d*s>0)
def pct(x):
    return round(100*x,8)
def equal(rows,key):
    group=defaultdict(list)
    for r in rows:group[r['code']].append(r[key])
    return mean(mean(x) for x in group.values())

primary='staff_per_child'
metrics=[primary,'staff','pupils','population','pupils_per_child']
directions=[]
last={}
years=defaultdict(dict)
for c,t,d in usable:
    ds=sign(d['aid1']-d['aid0'])
    years[t][c]=ds
    take=c not in last or t>=last[c]+10
    if take:last[c]=t
    for metric in metrics:
        row=dict(code=c,t=t,metric=metric,disjoint=int(take),aid=ds)
        for time in ['before','after']:
            s=ratio(d,metric.split('_')[0],time) if metric.endswith('_child') else delta(d,metric,time)
            row[time]=s
            row[time+'_match']=same(ds,s)
        row['difference']=row['after_match']-row['before_match']
        directions.append(row)
save('directions',directions)
cross=[]
scores=[]
systems=[]
for metric in metrics:
    obs=[r for r in directions if r['metric']==metric]
    by=defaultdict(list)
    for r in obs:by[r['code']].append(r)
    for c,g in sorted(by.items()):
        systems.append(dict(metric=metric,code=c,n=len(g),before=sum(q['before_match'] for q in g),
            after=sum(q['after_match'] for q in g),difference_pp=pct(mean(q['difference'] for q in g))))
    for when in ['before','after']:
        counts=Counter((r['aid'],r[when]) for r in obs)
        for movement in [-1,0,1]:
            cross.append(dict(metric=metric,period=when,aid=movement,
                decline=counts[movement,-1],same=counts[movement,0],rise=counts[movement,1]))
    scores.append(dict(metric=metric,n=len(obs),systems=len(by),before_matches=sum(r['before_match'] for r in obs),
         after_matches=sum(r['after_match'] for r in obs),before_pct=pct(equal(obs,'before_match')),
         after_pct=pct(equal(obs,'after_match')),difference_pp=pct(equal(obs,'difference'))))
save('cross',cross)
save('by_system',systems)
save('summary',scores)
obs=[r for r in directions if r['metric']==primary]
by=defaultdict(list)
for r in obs:by[r['code']].append(r['difference'])
codes=sorted(by)
v=np.array([mean(by[c]) for c in codes])
samples=np.random.default_rng(30122026).integers(0,len(v),size=(9999,len(v)))
lo,hi=np.quantile(v[samples].mean(axis=1),[.025,.975],method='linear')
omit=[dict(excluded=c,difference_pp=pct(np.delete(v,i).mean())) for i,c in enumerate(codes)]
save('omit',omit)
disjoint=[r for r in obs if r['disjoint']]
common=[]
for r in obs:
    c,t=r['code'],r['t']
    other=[same(d,r['after'])-same(d,r['before']) for k,d in years[t].items() if k!=c]
    if other:common.append(dict(code=c,t=t,n_others=len(other),difference=r['difference'],
                             other_difference=mean(other),net=r['difference']-mean(other)))
save('same_year',common)
staff={(r['code'],r['t']):r['after'] for r in directions if r['metric']=='staff'}
up=[r for r in obs if r['after']==1]
counts=Counter(r['aid'] for r in obs)
out=dict(negative_pairs=len(panel)-len(obs),aid_fell=counts[-1],aid_flat=counts[0],aid_rose=counts[1],
         primary_pp=pct(v.mean()),lo_pp=pct(lo),hi_pp=pct(hi),
         systems_negative=int((v<0).sum()),systems_zero=int((v==0).sum()),systems_positive=int((v>0).sum()),
         later_ratio_rose=len(up),no_extra_staff=sum(staff[r['code'],r['t']]<=0 for r in up),
         omit_min_pp=min(x['difference_pp'] for x in omit),omit_max_pp=max(x['difference_pp'] for x in omit),
         disjoint_n=len(disjoint),disjoint_pp=pct(equal(disjoint,'difference')),common_n=len(common),
         common_systems=len({r['code'] for r in common}),common_raw_pp=pct(equal(common,'difference')),
         other_pp=pct(equal(common,'other_difference')),common_net_pp=pct(equal(common,'net')))
out['clear_later_advantage']=int(min(lo,out['omit_min_pp'],out['disjoint_pp'],out['common_net_pp'])>0)
save('checks',[out])
print(out)
