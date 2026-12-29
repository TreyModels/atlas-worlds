"""Independent checks using only the archived forecasts, inputs and NumPy. No fits."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse, csv, gzip, hashlib, math
from statistics import mean
from collections import defaultdict
from pathlib import Path
import numpy as np

base=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--panel',type=Path,default=base.parent/'trajectories/data/panel.csv.gz')
parser.add_argument('--study',type=Path,default=base/'consumption')
args=parser.parse_args()
d=args.study
def rows(path):
    with (gzip.open(path,'rt') if path.suffix=='.gz' else path.open()) as f:
        return list(csv.DictReader(f))
def output(name):return rows(d/'results'/(name+'.csv'))
def close(a,b):
    assert math.isclose(float(a),float(b),abs_tol=1e-8,rel_tol=1e-8),(a,b)
def delta(i,j):
    return 100*math.log(j/i)
assert hashlib.sha256((d/'PLAN.md').read_bytes()).hexdigest()=='f0ab76a1bdfba982dd9d314bc2ab59785831e6c78b306eb91185d4367e8a7ac8'
assert hashlib.sha256(args.panel.read_bytes()).hexdigest()=='d86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f'
data={(r['code'],int(r['year']),r['stage']):r for r in rows(args.panel)}
cons={(r['code'],int(r['year'])):float(r['cons_pc'] or 0) for r in rows(d/'data/consumption.csv.gz')}
eligible={}
for c in sorted({c for c,y in cons}):
    for t in range(2002,2022):
        a,b=t-4,t-1
        A,B=data[c,a,'upper'],data[c,b,'upper']
        g,h=cons[c,a],cons[c,b]
        i,j=float(A['income'] or 0),float(B['income'] or 0)
        if min(g,h,i,j)<=0:continue
        v={(k,l,y):float(data[c,y,l][k] or 0) for k in ['roll','age']
           for l in ['lower','upper'] for y in [a,b,t,t+3]}
        if min(v.values())<=0:continue
        u,l=[delta(v['roll',level,t],v['roll',level,t+3]) for level in ['upper','lower']]
        eligible[c,t]=dict(income=math.log(j),incgrow=delta(i,j),g=delta(g,h),
                            upper=u,difference=u-l,fold=int(B['fold']))
assert set(eligible)=={(r['code'],int(r['year'])) for r in output('eligibility') if r['pair']=='True'}
f=defaultdict(dict)
for r in output('forecasts'):
    k=(r['scenario'],r['outcome'])
    i=(r['code'],int(r['year']))
    assert i not in f[k]
    f[k][i]=r
names=['difference','upper']
dates={i for i in eligible if i[1]>=2012}
for name in names: assert dates==set(f['main',name])
for extra in ['aid','secondary_budget','policy']:
    sets=[set(f[extra+'_'+version,name]) for version in ['common','adjusted'] for name in names]
    assert all(s==sets[0] and s<=dates for s in sets)
assert set(f['forward_common','upper'])==set(f['forward_common','difference'])==set(f['reverse','consumption'])
assert len({frozenset(f[k+'_common',k]) for k in ['primary','lower','upper','tertiary']})==1
support=set()
for r in output('folds'):
    if r['scenario']!='main':continue
    t,b=int(r['year']),int(r['fold'])
    train={k:x for k,x in eligible.items() if x['fold']!=b and k[1]+3<t}
    test={k:x for k,x in eligible.items() if x['fold']==b and k[1]==t}
    assert r['status']=='fit'
    close(r['eligible_test'],len(test))
    close(r['training'],len(train))
    close(r['systems'],len({c for c,y in train}))
    close(r['latest_end'],max(y for c,y in train)+3)
    close(r['contracting'],len({c for (c,y),x in train.items() if x['g']<0}))
    for i,x in test.items():
        near=[(c,z['g']) for (c,y),z in train.items() if abs(x['income']-z['income'])<=math.log(3)
              and abs(x['incgrow']-z['incgrow'])<=5]
        supported=min(len({c for c,g in near if -7.5<=g< -2.5}),len({c for c,g in near if -2.5<=g<=2.5}))>=3
        if supported:support.add(i)
        for name in names:
            p=f['main',name][i]
            for field in ['g','income','incgrow','fold']:close(p[field],x[field])
            close(p['actual'],x[name])
            assert bool(p['contrast'])==supported
print('Paired origins, supported origins and supported systems:',len(dates),len(support),len({c for c,y in support}))
def score(forecasts):
    groups=defaultdict(list)
    contrasts=defaultdict(list)
    for (c,t),v in forecasts.items():
        groups[c].append([abs(float(v['actual'])-float(v[k])) for k in ['baseline','augmented','prior']]+[abs(float(v['actual']))])
        if v['contrast']:contrasts[c].append(float(v['contrast']))
    errors=np.array([list(map(mean,zip(*groups[c]))) for c in sorted(groups)])
    a,b,prior,zero=errors.mean(axis=0)
    gains=errors[:,0]-errors[:,1]
    return dict(origins=len(forecasts),systems=len(groups),wins=sum(gains>0),baseline=a,augmented=b,
                prior=prior,zero=zero,gain=a-b,contractions=sum(float(r['g'])<0 for r in forecasts.values()),
                supported=sum(map(len,contrasts.values())),support_systems=len(contrasts),
                contrast=mean(map(mean,contrasts.values())) if contrasts else None),gains
for row in output('scores'):
    q,gains=score(f[row['scenario'],row['outcome']])
    for k,v in q.items():
        if v is not None:close(v,row[k])
print('Score rows reproduced:',len(f))
summary={r['outcome']:r for r in output('primary')}
rng=np.random.default_rng(301230)
n=len({c for c,t in dates})
for name in names:
    q,gains=score(f['main',name])
    for field,val in q.items(): close(val,summary[name][field])
    archived={r['code']:r for r in output('countries') if r['outcome']==name}
    for country,gain in zip(sorted(archived),gains):close(archived[country]['gain'],gain)
    assert len(archived)==len(gains)==n
    if name==names[0]:idx=rng.integers(n,size=(40000,n))
    draws=gains[idx].mean(axis=1)
    tail=.05/(2*len(names))
    lo,hi=np.quantile(draws,[tail,1-tail])
    close(lo,summary[name]['low'])
    close(hi,summary[name]['high'])
    passed=(lo>0 and q['contrast']<0 and min(q['systems'],q['support_systems'])>=30)
    assert bool(passed)==(summary[name]['supported_rule']=='True')
    print(name,'baseline, augmented, gain, bounds, contrast, passed:',q['baseline'],q['augmented'],q['gain'],lo,hi,q['contrast'],passed)
    if name=='upper':
        print('Numerical diagnostic only. Nonnegative upper gains in fixed draws, target tail count, approximate MC SD of count:',
              sum(draws>=0),tail*len(draws),math.sqrt(tail*(1-tail)*len(draws)))
    contraction={k:r for k,r in f['main',name].items() if float(r['g'])<0}
    q,_=score(contraction)
    archived=next(r for r in output('sensitivity') if r['subset']=='contraction' and r['outcome']==name)
    for field,val in q.items():close(val,archived[field])
    print('Contraction subset',q['origins'],q['systems'],q['gain'])
