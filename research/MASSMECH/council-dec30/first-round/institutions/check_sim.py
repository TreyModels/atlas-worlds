"""Audit published panel summaries with closed-form and fresh synthetic calculations."""
import os
for name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS"):
    os.environ[name]="1"
import csv, math
from pathlib import Path
from collections import defaultdict
import numpy as np

folder = Path(__file__).resolve().parents[1]/"decision"
def rows(table):
    with (folder/(table+".csv")).open() as f:
        yield from csv.DictReader(f)
def key(r):
    return tuple(r[k] for k in ("design","ministries","effect","truth","options","observed"))
r={key(t): t for t in rows('recovery')}
s=defaultdict(float)
for z in rows("confusion"):
    i=key(z)
    s[i]+=float(z['share'])
    if z['guess']==z['truth']:
        assert z['share']==r[i]['credit']
assert set(s)==set(r) and all(abs(t-1)<1e-9 for t in s.values())
for t in r.values():
    assert abs(sum(float(t[x]) for x in ['decisive_right','decisive_wrong','unresolved'])-1)<1e-9
for z in rows("paired"):
    i=key(z)
    assert abs(float(z['gain'])-float(r[i]['credit'])+float(r[i[:-1]+('records',)]['credit']))<1e-9
print('Checked summaries',len(s),'paired',len(list(rows('paired'))))
# Under B=F, P(A)=.30 and P(F=1|A)=.75. Conditional on adoption,
# paid probabilities for irrelevant cues, mixture and F are:
q = np.array([.05+.75*x for x in (.5,.625,.75)])
def binom(n,k,p):
    return math.comb(n,k)*p**k*(1-p)**(n-k)
prob=0.
for a in range(161):
    pa=binom(160,a,.3)
    for m in range(a+1):
        v=m*np.log(q)+(a-m)*np.log1p(-q)
        if v[2]-max(v[:2])>=math.log(10):
            prob+=pa*binom(a,m,q[2])
print("exact decisive false offer from records", prob)
# Direct independent coins and individual log-likelihood sums. No pilot imports.
rng=np.random.default_rng(2026123001)
for same in (True,False):
    parts=[]
    for _ in range(100):
        R,S,F,H,B=rng.integers(0,2,(5,200,160),dtype=np.int8)
        if same: F=B
        A=rng.random(B.shape)<(.15+.30*B)
        def logp(x):
            p=.15+.30*x
            return np.where(A,np.log(p),np.log1p(-p)).sum(axis=1)
        ll=np.stack([logp(x) for x in (R,S,F,H,.5,(R+F)/2,B)])
        best_nondraft=np.max(ll[:-1],axis=0)
        decisive_F=ll[2]-np.max(ll[[0,1,3,4,5]],axis=0)>=math.log(10)
        decisive_B=ll[-1]-best_nondraft>=math.log(10)
        parts.append(np.stack([decisive_F,decisive_B]))
    print("B=F",same,"decisive F (6), decisive B (7)",np.concatenate(parts,axis=1).mean(1))
