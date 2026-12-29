"""Published treatment contrasts. The direct South African test accounts for the shared controls."""
from csv import DictReader,DictWriter
from math import erfc,sqrt
from statistics import NormalDist
from decimal import Decimal as D
from pathlib import Path
from hashlib import sha256
import sys
root=Path(__file__).resolve().parent
assert sha256((root/'PLAN.md').read_bytes()).hexdigest()=='4ca57a29c1ae0dbc8bb2bada6049970c7382abf2bc9a3731c47beb73fff0eafd'
if len(sys.argv)>1:
    assert len(sys.argv)==3
    for name,h in zip(sys.argv[1:],['9fbceda905958df7745cd0847f6d71aca33acfc1c24fdb4f85e16f128624ef94',
                                  'aa882a310cd23da7a2c726f10b1c8a6bdffe461ee9b0bced2168101547518b91']):
        assert sha256(Path(name).read_bytes()).hexdigest()==h
    print('Paper hashes agree. Inputs are manual transcriptions.')
def read(name):
    with (root/name).open(newline='') as stream:
        return list(DictReader(stream))
def unit(x):
    return D(1).scaleb(x.as_tuple().exponent)
def holm(ps):
    assert len(ps)==10
    pmax=0
    adjusted={}
    for i,k in enumerate(sorted(ps,key=ps.get)):
        pmax=max(pmax,(len(ps)-i)*ps[k])
        adjusted[k]=min(1,pmax)
    return adjusted
rows=[]
for case,delta in [('reported',0),('weaker',1),('stronger',-1)]:
    part=[]
    for r in read('public_private.csv'):
        x=D(r['public'])-D(r['private'])
        p=D(r['p_direct'])
        # A printed zero is a bound. Keep the floor in the reported calculation.
        p=min(D(1),max(D(0),p+delta*unit(p)/(1 if p==0 else 2)))
        part.append(dict(case=case,country='ZAF',key=r['key'],unit=r['unit'],b=x,se='',lo95='',hi95='',
                         p_input=float(p),printed_zero=int(D(r['p_direct'])==0)))
    for r in read('interviews.csv'):
        x,s=D(r['estimate']),D(r['se'])
        x-=delta*x.compare(0)*unit(x)/2
        s+=delta*unit(s)/2
        p=erfc(abs(float(x/s))/sqrt(2))
        rad=NormalDist().inv_cdf(.975)*float(s)
        part.append(dict(case=case,country='UGA',key=r['key'],unit=r['unit'],b=x,se=s,
                         lo95=round(float(x)-rad,8),hi95=round(float(x)+rad,8),p_input=p,printed_zero=0))
    probabilities=holm({r['key']:r['p_input'] for r in part})
    for r in part:
        r['holm10']=probabilities[r['key']]
        r['pass05']=int(r['holm10']<=.05)
    print(case,[(r['key'],round(r['holm10'],5)) for r in part if r['holm10']<.10])
    rows.extend(part)
with (root/'results.csv').open('w',newline='') as f:
    out=DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
