"""Independent aggregate-only check. Supply the original UIS OPRI zip, optionally --panel."""
from pathlib import Path
import argparse, csv, gzip, hashlib, math, os
from collections import Counter, defaultdict
from statistics import mean
from zipfile import ZipFile
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[k]='1'
import numpy as np

base=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('archive',type=Path)
p.add_argument('--panel',type=Path,default=base.parent/'trajectories/data/panel.csv.gz')
a=p.parse_args()
for path,sha in [(base/'repeaters/PLAN.md','61e96237247806a885d3e7e65a4fb5d179c3514d3fd3f888388f8367bbadb2c8'),
                 (a.panel,'d86e033ea5b5a36e6328a14777f5a6376f562f03257e76d0997ec6ca7a6e359f'),
                 (a.archive,'7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca')]:
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
with gzip.open(a.panel,'rt') as f:
    region={x['code']:x['region'] for x in csv.DictReader(f) if x['stage']=='primary'}
states=set(region)-set('ABW ASM BMU CHI CUW CYM FRO GIB GRL GUM HKG IMN MAC MAF MNP NCL PRI PSE PYF SXM TCA VGB VIR XKX'.split())
assert (len(region),len(states))==(217,193)
ind=['20062','21516','SAP.1','20162','299905','299932']
prefix=tuple(('"'+k+'",').encode() for k in ind)
strict,expanded,nil={},{},set()
with ZipFile(a.archive) as z, z.open('OPRI_DATA_NATIONAL.csv') as f:
    for line in f:
        if not line.startswith(prefix): continue
        i,c,y,v,m,q=next(csv.reader([line.decode()]))
        if c not in region or not 1998<=int(y)<=2024 or not v: continue
        k=(c,int(y),i)
        n=float(v)
        if m and not(m=='NIL' and n==0): continue
        if q in ('','UIS_EST','NAT_EST'): expanded[k]=n
        if not q:
            assert k not in strict
            strict[k]=n
            if m=='NIL' and i=='21516': nil.add((c,int(y)))
def stable(c,t):
    for i in ind[4:]:
        vals={strict.get((c,y,i),0) for y in range(t,t+4)}
        if len(vals)!=1 or min(vals)<=0:return False
    return True
def pair(c,y,d):
    return 0<=d.get((c,y,'21516'),-1)<=d.get((c,y,'20062'),0)>0
def age(c,y,d):return d.get((c,y,'SAP.1'),0)>0
def valid(d):
    return {(c,t) for c in region for t in range(2002,2022)
            if stable(c,t) and all(pair(c,y,d) and age(c,y,d) for y in (t,t+3))}
P,E=valid(strict),valid(expanded)
with (base/'repeaters/results/periods.csv').open() as f:
    saved={(x['code'],int(x['origin'])):x for x in csv.DictReader(f)}
assert E==set(saved) and P=={k for k,x in saved.items() if x['eligible']=='1'}
assert (len(E),len(P),len({c for c,t in P}),len({region[c] for c,t in P}))==(2215,1574,142,7)
assert sum((c,t) in nil or (c,t+3) in nil for c,t in P)==81
dct={1:defaultdict(list),-1:defaultdict(list)}
opp=Counter()
staff=defaultdict(list)
for (c,t) in sorted(P):
    T,R,A,U,V,B=[strict[c,y,i] for y in (t,t+3) for i in ind[:3]]
    dt,dr,dn=U-T,V-R,(U-V)-(T-R)
    assert dt!=0 and math.isclose(dt,dn+dr)
    s=1 if dt>0 else -1
    dct[s][c].append(int(s*dn<=0))
    opposite=s*(U*A-T*B)<0
    if opposite:opp[s]+=1
    row=saved[c,t]
    assert int(row['opposite_sign'])==opposite
    assert all(math.isclose(float(row[k]),v) for k,v in zip(['dT','dR','dN','dA'],(dt,dr,dn,B-A)))
    assert math.isclose(float(row['delta_ratio_T']),100*(U/B-T/A),abs_tol=1e-9)
    h,j=[strict.get((c,y,'20162'),0) for y in (t,t+3)]
    if s>0 and min(h,j)>0:staff[c].append(100*math.log(j/h))
    if c=='PHL' and t==2003:assert (dt,dr,dn,B-A,round(100*T/A,2),round(100*U/B,2))==(36013,84071,-48058,369675,102.73,100.09)
for s,d in dct.items():
    a1=np.array([mean(d[c]) for c in sorted(d)])
    res=np.random.default_rng(301230).choice(a1,size=(10000,len(d))).mean(axis=1)
    counts=(sum(map(sum,d.values())),sum(map(len,d.values())),sum(map(any,d.values())),len(d))
    print(s,'events, periods, systems with events, systems',counts,'mean, 95% bounds',a1.mean(),np.quantile(res,[.025,.975]))
assert opp=={1:341,-1:179}
print('Opposite signs',sum(opp.values()),len(P),'rising-period staff',sum(map(len,staff.values())),len(staff),mean(map(mean,staff.values())))
# Compare dates on a single clock. Grade support labels the second of four years.
G={(c,t) for c in states for t in range(1998,2022) if stable(c,t) and all(pair(c,y,strict) for y in range(t,t+4))}
with (base/'grade_support/results/countries.csv').open() as f:
    archive={(r['code'],int(t)-1) for r in csv.DictReader(f) if r['sample']=='primary' for t in r['origins'].split()}
assert G==archive
freq=Counter(c for c,t in G)
print('Grade support',len(G),len(freq),'at least five',sum(v for v in freq.values() if v>=5),sum(v>=5 for v in freq.values()))
late={(c,t) for c,t in G if t>=2002}
both={(c,t) for c,t in late if age(c,t,strict) and age(c,t+3,strict)}
assert both==G&P
print('Starts from 2002',len(late),'also age endpoints',len(both),'allow intermediate gaps',sum(c in states for c,t in P),'all systems',len(P))
# Check pre-structure coverage, sensitivity counts, transitions, and ratio arithmetic.
def state(pp):return 1 if pp>=3 else -1 if pp<=-3 else 0
for d,n in [(expanded,2291),(strict,1630)]:
    assert sum(all(pair(c,y,d) and age(c,y,d) for y in (t,t+3)) for c in region for t in range(2002,2022))==n
assert sum((c,t-1) in P or (c,t-2) in P for c,t in P)==1342
assert sum(all(strict.get((c,y,'20162'),0)>0 for y in (t,t+3)) for c,t in P)==1270
terms=defaultdict(list)
paths=Counter()
checks=defaultdict(lambda:defaultdict(list))
for c,t in E:
    T,R,A,U,V,B=[expanded[c,y,i] for y in (t,t+3) for i in ind[:3]]
    old,new=100*T/A,100*U/B
    if U>T:
        for j,keep in enumerate([True,(t-2002)%3==0,t+3<2020,old<90,max(old,new)<=130 and abs(new-old)<=20,True]):
            if keep and (j==5 or (c,t) in P):checks[j][c].append(int(V-R>=U-T))
    if (c,t) not in P:continue
    if new-old>=3:
        dr=50*(V-R)*(1/A+1/B)
        dn=50*(U-T-V+R)*(1/A+1/B)
        terms[c].append([new-old,dr,dn,new-old-dr-dn])
    if all(stable(c,y) for y in range(t-4,t+1)) and all(strict.get((c,y,k),0)>0 for y in (t-4,t-1) for k in ['20062','SAP.1']):
        u,v=[100*strict[c,y,'20062']/strict[c,y,'SAP.1'] for y in (t-4,t-1)]
        paths[state(v-u),state(new-old)]+=1
for j,target in enumerate([(27,864,127,2.85),(8,298,112,1.99),(19,661,119,2.90),(4,158,31,1.15),(21,799,125,2.57),(40,1170,164,3.90)]):
    w=checks[j]
    assert (sum(map(sum,w.values())),sum(map(len,w.values())),len(w),round(100*mean(map(mean,w.values())),2))==target
assert sum(map(len,terms.values()))==343 and len(terms)==100
np.testing.assert_array_equal(np.mean([np.mean(v,axis=0) for v in terms.values()],axis=0).round(2),[7.49,.35,8.23,-1.10])
assert sum(paths.values())==1313 and [paths[1,j] for j in [1,0,-1]]==[122,132,97]
assert paths[-1,1]==50 and sum(paths[-1,q] for q in (-1,0,1))==329
print('Coverage, five sensitivity checks, ratio terms and prior states match.')
