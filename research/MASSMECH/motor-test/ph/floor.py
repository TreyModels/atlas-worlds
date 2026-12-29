"""2022 only. Estimate an aggregate stock of nonattendance below a secondary credential.
No household identifiers, individual estimates or small cells leave memory.
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, pyreadstat
from scipy.stats import t
out=Path(__file__).resolve().parent
root=Path(sys.argv[1]).expanduser()
file,=(root/'2022').glob("PHPR*/PHPR82FL.DTA")
cols="hv103 hv005 hv021 hv022 hv105 hv121 hv109 hv270 sh17b sh16".split()
d,_=pyreadstat.read_dta(file,usecols=cols)
d=d.loc[d.hv005.gt(0)].reset_index(drop=True)
psu=d[['hv022','hv021']].copy()
assert psu.notna().all().all() and d.groupby('hv021').hv022.nunique().max()==1
n=psu.drop_duplicates().groupby('hv022').size()
assert n.min()>1
critical=t.ppf(.975,n.sum()-len(n))
w=d.hv005
known=d.hv121.isin([0,1,2])
outschool=d.hv121.eq(0)
# Only named grades. Code 205 (former high school graduates) counts as completed.
below=d.sh17b.isin([0,1,2,101,102,103,104,105,106,201,202,203,204,301,303,305,307]) | d.sh16.eq(0)
above=d.sh17b.isin([205,302,304,306,308]) | d.sh17b.between(401,802)
assert not (above&below).any()
late=d.sh17b.isin([204,301,303,305,307])
early=below & ~late
assert (early.astype(int)+late.astype(int)==below.astype(int)).all()
rows=[]
for lo,hi in [(18,20),(21,22)]:
    gaps={}
    for measure,mask,valid in [
        ('named_grades',outschool&below,known&(~outschool|below|above)),
        ('below_grade_10',outschool&early,known&(~outschool|below|above)),
        ('conditional_after_10',outschool&late,known&(late|above)),
        ('HV109',outschool&d.hv109.isin(range(4)),known&(~outschool|d.hv109.isin(range(6)))),
        ('grade_10_or_11_last',outschool&d.sh17b.isin([204,301,303,305,307]),known&(~outschool|below|above))]:
        scores={}; point={}
        for label,q in [('Q12',[1,2]),('Q345',[3,4,5])]:
            base=d.hv103.eq(1)&d.hv105.between(lo,hi)&d.hv270.isin(q)
            if measure=="conditional_after_10":base=base&(late|above)
            m=base&valid
            assert m.sum()>=100 and psu[m].drop_duplicates().shape[0]>=20
            assert (m&mask).sum()>=10
            den=w[m].sum()
            p=100*w[m&mask].sum()/den
            point[label]=(p,round(m.sum(),-1),100*(1-den/w[base].sum()))
            scores[label]=m*w*(100*mask-p)/den
        scores['Q12_minus_Q345']=scores['Q12']-scores['Q345']
        point['Q12_minus_Q345']=(point['Q12'][0]-point['Q345'][0],None,None)
        label="Q12_minus_Q345"
        gaps[measure]=(point[label][0],scores[label])
        if measure=="grade_10_or_11_last":
            total,dt=gaps["named_grades"]
            e,de=gaps["below_grade_10"]
            assert np.isclose(e+gaps[measure][0],total)
            assert np.allclose(de+gaps[measure][1],dt)
            # Delta method for 100 times the early component divided by total gap.
            scores["early_share_of_gap_pct"]=100*(de-e/total*dt)/total
            point["early_share_of_gap_pct"]=(100*e/total,None,None)
        z=pd.concat([psu,pd.DataFrame(scores)],axis=1).groupby(['hv022','hv021']).sum()
        v=z.groupby(level=0).var(ddof=1).mul(n,axis=0).sum()
        for label,(p,count,missing) in point.items():
            err=critical*np.sqrt(v[label])
            rows.append([f'{lo}-{hi}',"gap_composition" if label=="early_share_of_gap_pct" else measure,label,count,missing,p,p-err,p+err])
pd.DataFrame(rows,columns="age measure group n_nearest10 missing_pct pct lo hi".split()).to_csv(out/'floor.csv',index=False,float_format="%.3f")
