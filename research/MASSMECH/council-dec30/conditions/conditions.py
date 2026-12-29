"""Ten contrasts calculated from published aggregate tables only. No microdata."""
from decimal import Decimal as D
import csv

def holm(p):
    n=len(p)
    ordered=sorted(range(n),key=lambda i:p[i])
    high=D(0)
    adjusted=[None]*n
    for pos,i in enumerate(ordered):
        high=max(high, (n-pos)*p[i])
        adjusted[i]=min(D(1),high)
    return adjusted

def half_unit(s):
    return D(1).scaleb(D(s).as_tuple().exponent)/2

assert holm([D('.10'),D('.01'),D('.11')])==[D('.20'),D('.03'),D('.20')]
with open('inputs.csv',newline='') as f:
    rows=list(csv.DictReader(f))
assert [r['id'] for r in rows]=='M1 M2 B1 B2 Z1 Z2 M3 M4 B3 B4'.split()
out=[]
for r in rows:
    l,c=r['less'],r['conditional']
    sign=int(r['sign'])
    assert (r['outcome']=='dropout')==(sign==-1)
    k=100*sign
    if r['source']=='morocco':
        # All columns after the first estimate use the labelled offer to fathers as reference.
        m,v=r['morocco_mother_minus_father'],r['morocco_conditional_mother']
        father=k*D(c)
        mother=k*(D(v)-D(m))
        diff=(father+mother)/2
        err=100*sum(half_unit(s) for s in (m,c,v))/2
        less=k*(D(l)+D(m)/2)
    else:
        father=mother=''
        less=k*D(l)
        diff=k*(D(c)-D(l))
        err=100*(half_unit(c)+half_unit(l))
    pv=D(r['p'])
    eps=half_unit(r['p'])
    out.append(dict(id=r['id'],n=r['n'],less_vs_control_pp=less,
                    more_vs_control_pp=less+diff,conditional_increment_pp=diff,
                    increment_round_low=diff-err,increment_round_high=diff+err,
                    father_pp=father,mother_pp=mother,
                    p=pv,p_low=max(D(0),pv-eps),p_high=min(D(1),pv+eps)))
for suffix in ('','_low','_high'):
    adj=holm([r['p'+suffix] for r in out])
    for r,h in zip(out,adj):
        r['holm'+suffix]=h
for r in out:
    assert r['holm_low']<=r['holm']<=r['holm_high']
    safe=r['increment_round_low']>0 or r['increment_round_high']<0
    r['clear_sign']=int(safe)
    r['passes']=int(safe and r['holm_high']<=D('.05'))
with open('results.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(out)
