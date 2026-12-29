"""Independent council replication, Jules. Usage: python3 -B check.py national.csv
Checks only the supplied candidate extract. Does not recreate source eligibility.
"""
import os
for k in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k]='1'
import csv, sys, math
from collections import Counter, defaultdict
from decimal import Decimal, getcontext
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import numpy as np

getcontext().prec=90
path=Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest()=='76cd16febbc4c8059e3f8f10334415676e6f6832161f63443a23e0f21e01c7f4'
frame=path.parent.parent/'guarantees/systems.txt'
if frame.is_file():
    codes=set(frame.read_text().split())
    assert len(codes)==217
else:codes=None
def mean(xs):
    v=list(xs)
    return sum(v,Fraction(0))/len(v)
def pct(n):
    return round(100*float(n),10)
def order(a,b):
    return int(b>a)-int(a>b)
def match(a,b):
    return int(a*b>0)

measures=('staff_per_child','staff','pupils','population','pupils_per_child')
obs={}
aid_values={}
school={}
excluded=[]
candidates=set()
with path.open(encoding='utf-8-sig',newline='') as f:
    for rec in csv.DictReader(f):
        c,t=rec.pop('code'),int(rec.pop('t'))
        assert (not codes or c in codes) and 2002<=t<=2014
        assert (c,t) not in candidates
        candidates.add((c,t))
        v={k:Decimal(x) for k,x in rec.items()}
        assert all(x.is_finite() for x in v.values())
        a,b=v['aid0'],v['aid1']
        for yr,z in [(t,a),(t+1,b)]:
            assert aid_values.setdefault((c,yr),z)==z
        if min(a,b)<0:
            excluded.append((c,t))
            continue
        data={'d':order(a,b)}
        for when,offset in [('before',-4),('after',2)]:
            def ends(k):
                return [v[f'{k}_{when}{n}'] for n in (0,1)]
            for k in ('staff','pupils','population'):
                x,y=ends(k)
                assert x>0 and y>0
                for yr,z in [(t+offset,x),(t+offset+3,y)]:
                    assert school.setdefault((c,yr,k),z)==z
                data[k,when]=order(x,y)
                if k!='population':
                    n,m=ends('population')
                    s=order(x*m,y*n)
                    assert s==order(Fraction(x)/Fraction(n),Fraction(y)/Fraction(m))
                    data[k+'_per_child',when]=s
        obs[c,t]=data
keys=sorted(obs)
systems=sorted({c for c,t in keys})
assert len(candidates)==202 and len({c for c,t in candidates})==47
print('numpy',np.__version__,'frame verified',codes is not None,'exclusions',excluded,'eligible',len(keys),len(systems))
if len(systems)<30:sys.exit('Coverage stop')
print('aid signs',sorted(Counter(obs[i]['d'] for i in keys).items()),'reported zero years',sum(z==0 for z in aid_values.values()))
print('history frequencies',sorted(Counter(Counter(c for c,t in keys).values()).items()))

def by_system(subset,fn):
    grouped=defaultdict(list)
    for c,t in subset:grouped[c].append(fn((c,t)))
    return {c:mean(x) for c,x in sorted(grouped.items())}
def score(i,k,w):
    return match(obs[i]['d'],obs[i][k,w])
primary='staff_per_child'
for k in measures:
    print(k, 'rows aid -,0,+ ; columns outcome -,0,+')
    av=[]
    for w in ('before','after'):
        tab=Counter((r['d'],r[k,w]) for r in obs.values())
        cells=[[tab[a,b] for b in (-1,0,1)] for a in (-1,0,1)]
        matches=tab[-1,-1]+tab[1,1]
        assert matches==sum(score(i,k,w) for i in keys)
        av.append(mean(by_system(keys,lambda i:score(i,k,w)).values()))
        print(w,cells,'raw matches',matches,'pct',pct(av[-1]))
    print('difference pp',pct(av[1]-av[0]))
    if k==primary:target=av[1]-av[0]
later_up=[r for r in obs.values() if r[primary,'after']==1]
print('later staffing per child up',len(later_up),'without more staff',sum(r['staff','after']<=0 for r in later_up))
def contrast(i,d):
    r=obs[i]
    return match(d,r[primary,'after'])-match(d,r[primary,'before'])
def own(i):return contrast(i,obs[i]['d'])
deltas=by_system(keys,own)
assert mean(deltas.values())==target
print('system differences signs',Counter(order(0,x) for x in deltas.values()))
rng=np.random.default_rng(30122026)
n=len(systems)
draws=rng.integers(0,n,size=(9999,n))
vector=np.array([float(deltas[c]) for c in systems])
drawmeans=100*vector[draws].mean(axis=1)
ci=np.percentile(drawmeans,[2.5,97.5],method='linear')
# Recheck every bootstrap mean as integer counts over a shared denominator.
unit=math.lcm(*(d.denominator for d in deltas.values()))
counts=np.array([int(unit*deltas[c]) for c in systems],dtype=np.int64)
exact_num=np.array([np.bincount(z,minlength=n)@counts for z in draws])
assert len(exact_num)==9999 and np.allclose(100*exact_num/(unit*n),drawmeans,atol=2e-12,rtol=0)
exact_num.sort()
def interpolated(q):
    position=(len(exact_num)-1)*q
    lo=int(position)
    left,right=[int(v) for v in exact_num[lo:lo+2]]
    return (left+(position-lo)*(right-left))*100/(unit*n)
refci=[interpolated(q) for q in [Fraction(1,40),Fraction(39,40)]]
assert np.allclose(ci,[float(x) for x in refci],atol=2e-12,rtol=0)
print('95% pp',ci.tolist(),'exact linear interpolation',refci)
omits={c:mean(v for k,v in deltas.items() if k!=c) for c in systems}
print('omit minimum',pct(min(omits.values())),[k for k,v in omits.items() if v==min(omits.values())],
      'maximum',pct(max(omits.values())),[k for k,v in omits.items() if v==max(omits.values())])
last={}; disjoint=[]
for c,t in keys:
    if c not in last or t-last[c]>=10:
        disjoint.append((c,t));last[c]=t
dis=mean(by_system(disjoint,own).values())
print('disjoint',len(disjoint),len(last),'before after',*[pct(mean(by_system(disjoint,lambda i:score(i,primary,w)).values())) for w in ('before','after')],'diff pp',pct(dis))
years=defaultdict(list)
for i in keys: years[i[1]].append(i)
print('year counts',[(t,len(v)) for t,v in sorted(years.items())])
common=[i for i in keys if len(years[i[1]])>1]
def reference(i):
    return mean(contrast(i,obs[j]['d']) for j in years[i[1]] if i!=j)
real=by_system(common,own)
placebo=by_system(common,reference)
adjusted=mean(by_system(common,lambda i:own(i)-reference(i)).values())
assert adjusted==mean(real.values())-mean(placebo.values())
print('common',len(common),len(real),'raw, reference, adjusted pp',pct(mean(real.values())),pct(mean(placebo.values())),pct(adjusted))
print('positive mean',target>0,'clear per plan',bool(target>0 and ci[0]>0 and min(omits.values())>0 and dis>0 and adjusted>0 and mean(real.values())>0))
