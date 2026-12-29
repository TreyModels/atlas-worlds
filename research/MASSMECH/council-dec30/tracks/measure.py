"""Compare general and vocational enrolment in three preselected windows. Public aggregates only."""
import csv,sys,io
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from decimal import Decimal as D, getcontext
from collections import defaultdict,Counter
getcontext().prec=60
here=Path(__file__).resolve().parent
def verify(p,h):
    assert sha256(p.read_bytes()).hexdigest()==h
    return p
def write(name,rows):
    assert rows,name
    with (here/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
verify(here/'PLAN.md','2e64861be1970b231d97fce8f493505259fab1bc37290436362d18bd88b48ab5')
codes=sorted(set(verify(here.parent/'guarantees/systems.txt','a2c83b20004ecd3910d238247137705d15fa59af5adc072bd2cf4c3fb1f94718').read_text().split()))
assert len(codes)==217
region={}
with verify(here.parent/'stage_aid/flags.csv','c588b0fbd89e60aacce99864ab27606901d8a98198c7b029002893b9add277e5').open() as f:
    for r in csv.DictReader(f):
        assert region.setdefault(r['code'],r['region'])==r['region'] and r['region']
G,V,P,T,A='GTVP.3.GPV','GTVP.3.V','20070','20170','SAP.3'
structure=['999975','999976','999977','999978']
want=set([G,V,P,T,A]+structure)
src=defaultdict(set)
cells={}
with ZipFile(verify(Path(sys.argv[1]),'eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac')) as z:
    for file in ('DATA_NATIONAL','METADATA'):
        with z.open('OPRI_'+file+'.csv') as raw:
            for row in csv.reader(io.TextIOWrapper(raw,encoding='utf-8-sig',newline='')):
                if not row or row[0] not in want or row[1] not in codes or not '2015'<=row[2]<='2024': continue
                k,c,y=row[:3]
                key=c,int(y),k
                if file=='DATA_NATIONAL':
                    assert key not in cells
                    cells[key]=(D(row[3]) if row[3] else None,row[4],row[5])
                elif row[3]=='Source:Data sources': src[key].add(row[4])
def named(s):
    return s.strip().upper() not in {'','NIL','NA','N/A','UNKNOWN','NOT AVAILABLE','NOT APPLICABLE','-'}
def source(key):
    s=src[key]
    if len(s)==1 and named(next(iter(s))):return next(iter(s))
    return ''
def value(key):
    return cells[key][0]
def check(key):
    if key not in cells:return 'absent'
    x,m,q=cells[key]
    if m:return m
    if q and not (key[2]==A and q=='NAT_EST'):return q
    if x is None:return 'missing'
    if key[2] in (G,V):
        if not 0<=x<=100:return 'out_of_range'
    elif x<=0:return 'nonpositive'
    return ''
def routes(c,years):
    names=set()
    for y in years:
        for k in [G,V,P]:
            q=(c,y,k)
            if bad:=check(q):return k+'_'+bad
            if not source(q):return k+'_source'
            names.add(source(q))
        if abs(value((c,y,G))+value((c,y,V))-100)>D('.00002'):return 'sum'
    return 'ok' if len(names)==1 else 'different_sources'
def aux(c,years,k):
    keys=[(c,y,k) for y in years]
    for q in keys:
        if bad:=check(q):return bad
        if not source(q):return 'unnamed'
    if len({cells[q][2] for q in keys})!=1:return 'flag_change'
    names=[source(q) for q in keys]
    if k==A:
        names=[s.partition('POPULATION DATA:')[2].strip() for s in names]
        if not all(map(named,names)):return 'population_source'
    return 'ok' if len(set(names))==1 else 'source_change'
def school(c,years):
    for k in structure:
        qs=[(c,y,k) for y in years]
        for q in qs:
            if bad:=check(q):return k+'_'+bad
        if len({value(q) for q in qs})!=1:return k+'_change'
    return 'ok'
starts=[2015,2018,2021]
frame=[]
for c in codes:
    for t in starts:
        ends=[t,t+3]
        years=range(t,t+4)
        keep=routes(c,ends)
        stages=school(c,years)
        frame.append(dict(code=c,region=region[c],start=t,end=t+3,
            routes=keep,structure=stages,annual=routes(c,years),age=aux(c,ends,A),staff=aux(c,ends,T),
            status=keep if keep!='ok' else stages))
write('coverage.csv',frame)
used=[x for x in frame if x['status']=='ok']
n=Counter(r['code'] for r in used)
print('Coverage',len(used),len(n),len({r['region'] for r in used}))
print('First failure',Counter(r['status'] for r in frame))
print('Age',Counter(r['age'] for r in used),'Staff',Counter(r['staff'] for r in used))
if len(n)<30 or len(set(r['region'] for r in used))<3:sys.exit('Stop at coverage')
def sign(x):return '+' if x>0 else '-' if x<0 else '0'
def bound(a,b):return '+' if a>0 else '-' if b<0 else '?'
h=D('.5')
e=D('.005')
panel=[]
for r in used:
    c,t,u=r['code'],r['start'],r['end']
    def x(k,y):return value((c,y,k))
    d=dict(**r,balanced=int(n[c]==3),common=int(r['age']==r['staff']=='ok'),
           route_source=source((c,t,P)),**{k:x(k,t) for k in structure})
    for y,end in [(t,'a'),(u,'b')]:
        p=x(P,y)
        d['total_'+end]=p
        for k,label in [(V,'v'),(G,'g')]:
            share=x(k,y)
            d[label+'_share_'+end]=share
            d[label+'_'+end]=share*p/100
            d[label+'_low_'+end]=max(D(0),share-e)*(p-h)/100
            d[label+'_high_'+end]=min(D(100),share+e)*(p+h)/100
        d['residual_'+end]=p-d['v_'+end]-d['g_'+end]
        for k,label in [(A,'age'),(T,'staff')]:
            ok=r[label]=='ok'
            d[label+'_'+end]=x(k,y) if ok else ''
            d[label+'_source_'+end]=source((c,y,k)) if ok else ''
        d['age_flag']=cells[c,y,A][2] if r['age']=='ok' else ''
    for label in ('v','g','total'):
        delta=d[label+'_b']-d[label+'_a']
        if label=='total':lo,hi=delta-1,delta+1
        else:
            lo=d[label+'_low_b']-d[label+'_high_a']
            hi=d[label+'_high_b']-d[label+'_low_a']
            d[label+'_large']=int(lo>D('.02')*(d['total_a']+h))
        d[label+'_delta']=delta
        d[label+'_delta_low']=lo
        d[label+'_delta_high']=hi
        d[label+'_raw']=sign(delta)
        d[label]=bound(lo,hi)
    d['remainder']=d['total_delta']-d['v_delta']-d['g_delta']
    d['teachers']=sign(x(T,u)-x(T,t)) if r['staff']=='ok' else ''
    d['per_age']=bound((x(P,u)-h)*x(A,t)-(x(P,t)+h)*x(A,u),
                        (x(P,u)+h)*x(A,t)-(x(P,t)-h)*x(A,u)) if r['age']=='ok' else ''
    panel.append(d)
write('periods.csv',panel)
