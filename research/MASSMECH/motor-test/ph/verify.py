"""Recompute the gap from aggregate weighted totals. Replicates stay in memory."""
from pathlib import Path
import sys,pyreadstat,numpy as np,pandas as pd
from scipy.stats import t
root=Path(sys.argv[1]).expanduser()
file,=(root/'2022').glob("PHPR*/PHPR82FL.DTA")
folder=Path(__file__).parent
x,_=pyreadstat.read_dta(file,usecols='hv005 hv021 hv022 sh16 hv102 hv103 hv105 hv121 hv270 sh17b'.split())
x=x.loc[x.hv005.gt(0)].copy()
a=pd.read_csv(folder/'floor.csv')
def f(v):
    n,b,c,m,p,q=v.T
    u=100*(b/n-p/m)
    w=100*(c/n-q/m)
    return np.column_stack([u+w,u,w,100*u/(u+w)])
rows=[]
for lo,hi in [(18,20),(21,22)]:
    for r in ['hv103','hv102']:
        sample=x.hv105.between(lo,hi)&x[r].eq(1)&x.hv121.between(0,2)
        low=x.hv270.le(2)
        g=x.sh17b
        early=(g.between(0,2)|g.between(101,106)|g.between(201,203)|x.sh16.eq(0))
        late=(g.eq(204)|(g.between(301,308)&g.mod(2).eq(1)))
        top=g.eq(205)|(g.between(301,308)&g.mod(2).eq(0))|g.between(401,802)
        out=x.hv121.eq(0)
        ok=sample&(~out|early|late|top)
        panels=[]
        for grp in [low,~low]:
            d=grp&ok
            assert d.sum()>100 and (d&out&early).sum()>10 and (d&out&late).sum()>10
            panels.extend([x.hv005*t for t in [d,d&out&early,d&out&late]])
        u=pd.concat(panels,axis=1).groupby([x.hv022,x.hv021]).sum().to_numpy()
        counts=x.drop_duplicates(['hv021','hv022']).groupby('hv022').size().to_numpy()
        assert min(counts)>1 and sum(counts)==len(u)
        total=u.sum(axis=0)
        estimate=f(total)[0]
        var=np.zeros(4)
        off=0
        for m in counts:
            block=u[off:off+m]
            off+=m
            replicas=f(total+(block.sum(axis=0)-m*block)/(m-1))
            var+=((replicas-estimate)**2).sum(axis=0)*(m-1)/m
        error=t.ppf(.975,len(u)-len(counts))*var**.5
        for k,est,err in zip(['named_grades','below_grade_10','grade_10_or_11_last','gap_composition'],estimate,error):
            if r=='hv103':
                p=a[(a.age==f'{lo}-{hi}')&(a.measure==k)&a.group.isin(['Q12_minus_Q345','early_share_of_gap_pct'])].iloc[0]
                assert abs(est-p.pct)<0.00051
            rows.append([f'{lo}-{hi}',r,k,est,est-err,est+err])
pd.DataFrame(rows,columns='age domain measure point lo hi'.split()).to_csv(folder/'check.csv',index=False,float_format='%.3f')
