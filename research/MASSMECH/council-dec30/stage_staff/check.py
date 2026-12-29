"""Independent stage_staff check. Use the November 2026 UIS OPRI zip.
Run from Council with Python 3, numpy only if the gate passes.
python3 -B stage_staff/check.py /path/to/OPRI.zip guarantees/systems.txt stage_aid/flags.csv
The staff series enter the eligibility check for availability and source continuity.
No changes in staff counts are computed before the gate passes.
"""
from pathlib import Path
import os
for key in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
import sys,csv,io,hashlib
from decimal import Decimal, getcontext
from fractions import Fraction
getcontext().prec=90
from zipfile import ZipFile
from collections import defaultdict,Counter
if len(sys.argv)!=4 or not __debug__:
    raise SystemExit(__doc__)
raw=Path(sys.argv[1])
frame=Path(sys.argv[2])
geo=Path(sys.argv[3])
assert hashlib.sha256(frame.read_bytes()).hexdigest()=='a2c83b20004ecd3910d238247137705d15fa59af5adc072bd2cf4c3fb1f94718'
assert hashlib.sha256(geo.read_bytes()).hexdigest()=='c588b0fbd89e60aacce99864ab27606901d8a98198c7b029002893b9add277e5'
region={}
with geo.open(encoding='utf-8-sig',newline='') as f:
    for row in csv.DictReader(f):
        c,r=row['code'],row['region']
        assert region.get(c,r)==r and r and r!='NA'
        region[c]=r
assert hashlib.sha256(raw.read_bytes()).hexdigest()=='eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'
codes=set(frame.read_text().split())
assert len(codes)==217 and codes==set(region)
teachers=('20164','20170')
rolls=('20064','20070')
pop=('SAP.2','SAP.3')
structure=('999975','999976','999977','999978')
observed={}
flags={}
levels={}
aux=defaultdict(set)
dates={k:(-4,-1,0,3,4,7) for k in teachers}
dates.update({k:(0,3) for k in rolls+pop})
indicators=tuple(dates)
wanted=set(indicators+structure)


def acceptable(s):
    return s.upper().strip() not in {'','NIL','NA','N/A','UNKNOWN','NOT AVAILABLE','NOT APPLICABLE','-'}

def enough(c,t,ind):
    return all((c,k,t+j) in observed for k in ind for j in dates[k])

def stable(c,t,ind):
    for k in ind:
        v=[levels.get((c,k,t+j)) for j in range(-4,8)]
        if None in v or len(set(v))!=1:return False
    return True

def report(x,desc):
    print(desc,len(x),len({c for c,t in x}))

def it(z,fname):
    with z.open(fname) as f:
        rows=csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline=''))
        next(rows)
        for r in rows:
            if r and r[0] in wanted and r[1] in codes and '2000'<=r[2]<='2025':
                yield r
with ZipFile(raw) as z:
    for k,c,y,x,m,q in it(z,'OPRI_DATA_NATIONAL.csv'):
        if not x or m or Decimal(x)<=0:continue
        if q and not (k in pop and q=='NAT_EST'):continue
        if k in pop:flags[c,k,int(y)]=q
        key=(c,k,int(y))
        assert key not in observed
        observed[key]=Decimal(x)
        if k in structure:levels[key]=Decimal(x)
    for k,c,y,kind,x in it(z,'OPRI_METADATA.csv'):
        if k in dates and kind=='Source:Data sources':
            aux[c,k,int(y)].add(x)
mark='POPULATION DATA:'

def single_source(c,k,t):
    cell=aux[c,k,t]
    if len(cell)!=1:return None
    s=next(iter(cell))
    if not acceptable(s):return None
    if k in pop and (mark not in s or not acceptable(s.split(mark,1)[1])):return None
    return s

def unchanged(c,t,ind):
    for k in ind:
        ss={single_source(c,k,t+j) for j in dates[k]}
        if None in ss or len(ss)!=1:return False
    return True

def same_flags(c,t):
    return all(flags[c,k,t]==flags[c,k,t+3] for k in pop)

def cross(c,t):
    diff_flag=False
    diff_suffix=False
    for j in (t,t+3):
        diff_flag |= flags[c,pop[0],j]!=flags[c,pop[1],j]
        suffix={single_source(c,k,j).split(mark,1)[1] for k in pop}
        diff_suffix |= len(suffix)>1
    return diff_flag,diff_suffix
pool={(c,t) for c in codes for t in range(2004,2019)}
report(pool,'all anchors')
for ind in (teachers,rolls,pop):
    pool={(c,t) for c,t in pool if enough(c,t,ind)}
    report(pool,'complete and positive '+str(ind))
pool={(c,t) for c,t in pool if same_flags(c,t)}
report(pool,'constant population flags')
for ind in (teachers,rolls,pop):
    pool={(c,t) for c,t in pool if unchanged(c,t,ind)}
    report(pool,'constant exact sources '+str(ind))
pool={(c,t) for c,t in pool if not any(cross(c,t))}
report(pool,'cross-stage flag and population sources agree')
for k in structure:
    pool={(c,t) for c,t in pool if stable(c,t,(k,))}
    report(pool,'constant '+k)
strict={(c,t) for c,t in pool if not any(flags[c,k,t] for k in pop)}
report(strict,'strict')

def systems(rows):
    return {c for c,t in rows}

def sign(x):
    return int(x>0)-int(x<0)

def predictor(key,ind):
    assert ind==rolls or ind==pop
    c,t=key
    low,high=ind
    before=(observed[c,low,t],observed[c,high,t])
    after=(observed[c,low,t+3],observed[c,high,t+3])
    s=sign(after[1]*before[0]-before[1]*after[0])
    assert s==sign(Fraction(after[1])/Fraction(after[0])-Fraction(before[1])/Fraction(before[0]))
    return s
direction={i:(predictor(i,rolls),predictor(i,pop)) for i in sorted(pool)}
source={(c,t):single_source(c,pop[0],t).split(mark,1)[1].strip() for c,t in pool}

def split_by(rows,which):
    d=defaultdict(set)
    for i in rows:d[which(i)].add(i)
    return sorted(d.items())
groups={'source':lambda i:source[i],'region':lambda i:region[i[0]],'anchor':lambda i:i[1],'system':lambda i:i[0]}

def opposite(i):
    a,b=direction[i]
    return a*b<0

def profile(rows):
    n=Counter(direction[i][0]*direction[i][1] for i in rows)
    return [len(rows),len(systems(rows)),n[1],n[0],n[-1],len(systems(i for i in rows if opposite(i)))]
print('availability: histories systems same ties opposing opposing_systems')
print('total',*profile(pool))
print('pupils/age signs',sorted(Counter(direction.values()).items()))
for name,f in groups.items():
    for v,rows in split_by(pool,f):print(name,v,*profile(rows))
eligible=sorted(i for i in pool if opposite(i))
nsys=len(systems(eligible))
nreg=len({region[c] for c in systems(eligible)})
print('gate:',len(eligible),'histories',nsys,'systems',nreg,'regions')
if nsys<30 or nreg<3:
    print('STOP. No staffing directions evaluated.')
    sys.exit(0)

for label,rows in [('all complete',pool),('opposing only',eligible)]:
    unique_cells={(c,k,t+j) for c,t in rows for k in wanted for j in dates.get(k,range(-4,8))}
    assert unique_cells<=observed.keys()
    print('Distinct national source cells',label,len(unique_cells),sorted(Counter(k for c,k,y in unique_cells).items()))

# The gate above has passed. Only now construct staffing directions.
import numpy as np
import math

def mean(v):
    v=list(v)
    return sum(v,Fraction(0))/len(v)

def stage_signs(i,ind,start):
    c,t=i
    lo,hi=ind
    a,b=observed[c,lo,t+start],observed[c,hi,t+start]
    x,y=observed[c,lo,t+start+3],observed[c,hi,t+start+3]
    ratio=sign(y*a-b*x)
    assert ratio==sign(Fraction(y)/Fraction(x)-Fraction(b)/Fraction(a))
    return sign(x-a),sign(y-b),ratio
windows=(-4,0,4)
staff={(i,start):stage_signs(i,teachers,start) for i in eligible for start in windows}
score={(i,start):direction[i][0]*staff[i,start][2] for i in eligible for start in windows}

def sysmeans(rows):
    return {c:tuple(mean(score[i,s] for i in g) for s in windows)
            for c,g in split_by(rows,groups['system'])}

def distribution(values):
    count=Counter(values)
    return tuple(count[x] for x in (-1,0,1))

def show(name,rows):
    if not rows:
        print(name,'empty')
        return
    d=sysmeans(rows)
    mus=tuple(mean(x[j] for x in d.values()) for j in range(3))
    counts=[distribution(score[i,j] for i in rows) for j in windows]
    print(name,len(rows),len(d),tuple(round(float(x),10) for x in (*mus,mus[-1]-mus[0])),counts)
print('Group: histories systems (before concurrent after after-minus-before) raw scores (-1,0,+1) by period')
show('main',eligible)
for window in windows:
    print('teacher signs at',window,'counts ordered (-1,0,+1) for lower, upper and ratio',
          *[distribution(staff[i,window][j] for i in eligible) for j in range(3)])
    print('stage sign combinations (lower, upper)',
          sorted(Counter(staff[i,window][:2] for i in eligible).items()))
for label,pair in [('pupils',rolls),('age',pop)]:
    print(label,'stage sign combinations (lower, upper)',sorted(Counter(stage_signs(i,pair,0)[:2] for i in eligible).items()))
for name in ('source','region'):
    for label,g in split_by(eligible,groups[name]):show(name+' '+label,g)
for orientation in (-1,1):
    show('pupil sign '+str(orientation),[i for i in eligible if direction[i][0]==orientation])
show('through 2019',[i for i in eligible if i[1]+7<=2019])
kept=[]
for i in eligible:
    if not kept or kept[-1][0]!=i[0] or i[1]>=kept[-1][1]+12:kept.append(i)
show('disjoint',kept)
d=sysmeans(eligible)
ordered=sorted(d)
delta={c:d[c][2]-d[c][0] for c in ordered}
theta=mean(delta.values())
omit={c:mean(v for k,v in delta.items() if k!=c) for c in ordered}
print('main exact',theta,'omissions',float(min(omit.values())),float(max(omit.values())))
print('omission extremes',[(c,float(omit[c])) for c in ordered if omit[c] in (min(omit.values()),max(omit.values()))])
n=len(ordered)
indices=np.random.default_rng(301704).integers(0,n,(19999,n))
denominator=math.lcm(*(x.denominator for x in delta.values()))
z=np.array([int(delta[c]*denominator) for c in ordered],dtype=np.int64)
assert n*max(abs(int(x)) for x in z)<2**63
sums=np.sort(z[indices].sum(axis=1))

def quantile(p):
    h=p*(len(sums)-1)
    j=int(h)
    return (int(sums[j])+(h-j)*(int(sums[j+1])-int(sums[j])))/(n*denominator)
bounds=[quantile(Fraction(p,40)) for p in (1,39)]
assert np.allclose([float(x) for x in bounds],np.percentile(sums/(n*denominator),[2.5,97.5]),rtol=0,atol=1e-12)
print('19999 whole-system draws; 95% percentile interval',*[float(x) for x in bounds])
print('Detail: system anchor pupil_ratio age_ratio; teacher lower,upper,ratio,alignment at three intervals')
for i in eligible:
    print(*i,*direction[i],*[(*staff[i,start],score[i,start]) for start in windows])
