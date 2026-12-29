"""Published cutoff estimates, before and after rounding sensitivity. No individual data."""
import csv,sys
from pathlib import Path
from decimal import Decimal
from hashlib import sha256
from math import erfc,sqrt
from statistics import NormalDist
base=Path(__file__).resolve().parent
assert sha256((base/'PLAN.md').read_bytes()).hexdigest()=='6bfd6b5d4b40f3089df16efd899cc8dbfd4db6c0a9d863809be817fbac8a2bb7'
if len(sys.argv)!=1:
    assert len(sys.argv)==3
    for filename,h in zip(sys.argv[1:],['a8219a96cb5de4a2113b4a18b60cd8d112e8da4b800149d32e2f0b338f01bafe',
            '96aa06c6fc86aa024c9145c3d2c7b4a669a8055c17eb052c3d4261f423e4c9fe']):
        assert sha256(Path(filename).read_bytes()).hexdigest()==h
    print('Both paper versions match. The cells were transcribed by hand.')
primary=('college_year1','college_ever','college_degree','T7_C_6','T7_D_6','T7_E_6')
source={}
for location in ('texas','england'):
    with (base/(location+'.csv')).open(newline='') as f:
        for r in csv.DictReader(f):
            key=r['key']
            assert key not in source
            source[key]=(location,Decimal(r['estimate']),Decimal(r['se']))
assert len(source)==21 and set(primary)<=set(source)
def adj(ps):
    result={}
    running=0
    for i,k in enumerate(sorted(ps,key=ps.get)):
        running=max(running,(len(ps)-i)*ps[k])
        result[k]=min(running,1.)
    return result
def half(x):
    return Decimal('0.5').scaleb(x.as_tuple().exponent)
def calculate(key,amount):
    loc,estimate,se=source[key]
    unit={'college_credits':'credits','earnings_pooled':'annual_USD'}.get(key,'points')
    b=estimate+half(estimate)*amount*estimate.compare(0)
    s=se-half(se)*amount
    assert s>0
    p=erfc(abs(float(b/s))/sqrt(2))
    scale=100 if unit=='points' else 1
    b,s=float(b*scale),float(s*scale)
    halfwidth=NormalDist().inv_cdf(.975)*s
    return dict(place=loc,key=key,unit=unit,estimate=b,se=s,lo95=round(b-halfwidth,7),hi95=round(b+halfwidth,7),p2=p)
rows=[]
for case,amount in [('printed',0),('toward_zero',-1),('away_from_zero',1)]:
    part=[dict(scenario=case,**calculate(k,amount)) for k in (source if not amount else primary)]
    adjusted=adj({r['key']:r['p2'] for r in part if r['key'] in primary})
    for row in part:
        k=row['key']
        row['holm6']=adjusted.get(k,'')
        row['passes']=int(adjusted[k]<=.05) if k in adjusted else ''
        if row['p2']==0.0: row['p2']='<1e-300'
        rows.append(row)
    print(case,{k:format(v,'.7g') for k,v in adjusted.items()})
with (base/'results.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
