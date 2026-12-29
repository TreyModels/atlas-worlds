"""Audit published assignment effects using their marginal uncertainty, Python 3.10+."""
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from statistics import NormalDist
import csv

here=Path(__file__).resolve().parent
assert sha256((here/'PLAN.md').read_bytes()).hexdigest()=='6fc55e78bb9efda3c31b1a799976eae50dc37e843302561df31950946d9a8f2f'
with (here/'published.csv').open() as f:
    data=list(csv.DictReader(f))
assert len(data)==14
z=NormalDist().inv_cdf
pointwise=z(.975)
critical=z(1-.025/len(data))
pad=0.0005
print('Critical values',pointwise,critical)
def write(name,rows):
    with (here/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:(f'{x:.8f}' if isinstance(x,float) else x) for k,x in r.items()})
def direction(lo,hi):
    return 'positive' if lo>0 else ('negative' if hi<0 else 'uncertain')
tab={}
for r in data:
    b,s=map(float,(r['b'],r['se']))
    assert s>0
    u=critical*(s+pad)+pad
    key=(r['population'],r['measure'],r['route'])
    assert key not in tab
    tab[key]=dict(**r,point_low=b-pointwise*s,point_high=b+pointwise*s,
                  low=b-u,high=b+u,direction=direction(b-u,b+u))
write('intervals.csv',list(tab.values()))
contrasts=[]
def reconcile(a,b,c,field):
    delta=D(c[field])-D(a[field])-D(b[field])
    print(field,'total minus component sum',delta,'rounding compatible',abs(delta)<=D('0.0015'))
for side in ('youth','firm'):
    for period in ('started','midline'):
        f,t,y=[tab[side,period,k] for k in ('formal','traditional','total')]
        print(side,period,'formal/traditional/total',*[p['direction'] for p in (f,t,y)])
        print('full offset contradicted',min(f['low'],y['low'])>0)
        for field in ('b','control'):
            reconcile(f,t,y,field)
    for route in ('total','formal','traditional'):
        a,b=[tab[side,when,route] for when in ('started','midline')]
        low,high=a['low']-b['high'],a['high']-b['low']
        contrasts.append(dict(population=side,route=route,starts_minus_midline=D(a['b'])-D(b['b']),
                              low=low,high=high,direction=direction(low,high)))
write('differences.csv',contrasts)
print('whole roster minus newcomers and incumbents')
reconcile(*[tab['firm',m,'total'] for m in ('midline','incumbents','roster')],'b')
