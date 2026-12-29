"""Independent calculation, Jules. python3 -B check.py texas.csv england.csv
Only the six declared schooling effects enter the same family. Read printed precision.
"""
from decimal import Decimal
from csv import DictReader, writer
from math import erfc, sqrt
from statistics import NormalDist
import sys

def read(path,keys):
    selected={}
    with open(path,encoding='utf-8-sig',newline='') as f:
        for row in DictReader(f):
            k=row['key']
            if k not in keys:continue
            assert k not in selected
            pair=[row[x].strip() for x in ('estimate','se')]
            selected[k]=tuple(map(Decimal,pair)) if all(pair) else None
    return [(k,selected.get(k)) for k in keys]
def shift(pair,direction):
    if pair is None:return None
    est,se=pair
    def half(x):
        return Decimal(1).scaleb(x.as_tuple().exponent)/2
    ab=max(Decimal(0),abs(est)+direction*half(est))
    s=se-direction*half(se)
    assert s>0 and se>0
    return ab.copy_sign(est),s
def closed(ps):
    result=[0.0]*len(ps)
    for mask in range(1,1<<len(ps)):
        subset=[i for i in range(len(ps)) if mask&(1<<i)]
        adjusted=min(1.0,len(subset)*min(ps[i] for i in subset))
        for i in subset:result[i]=max(result[i],adjusted)
    return result
def holm(ps):
    top=0.0
    result=[None]*len(ps)
    for j,i in enumerate(sorted(range(len(ps)),key=ps.__getitem__)):
        top=max(top,min(1.0,(len(ps)-j)*ps[i]))
        result[i]=top
    return result

def main(tx,en):
    tests=read(tx,['college_year1','college_ever','college_degree'])+read(en,['T7_C_6','T7_D_6','T7_E_6'])
    z=NormalDist().inv_cdf(.975)
    out=writer(sys.stdout,lineterminator='\n')
    out.writerow(['rounding','key','estimate_pp','se_pp','lower95_pp','upper95_pp','p_two_sided','closed_bonferroni','reject05'])
    for label,d in [('printed',0),('towards_zero',-1),('away_from_zero',1)]:
        x=[shift(pair,d) for k,pair in tests]
        ps=[1.0 if a is None else erfc(abs(float(a[0]/a[1]))/sqrt(2)) for a in x]
        adjusted=closed(ps)
        assert adjusted==holm(ps)
        for i,(k,_) in enumerate(tests):
            if x[i] is None:values=['']*4
            else:
                e,s=[float(v*100) for v in x[i]]
                values=[e,s,e-z*s,e+z*s]
            out.writerow([label,k,*values,ps[i],adjusted[i],int(adjusted[i]<=.05)])
if __name__=='__main__':main(*sys.argv[1:])
