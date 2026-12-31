from pathlib import Path
import pandas as pd
import numpy as np
from zipfile import ZipFile
from io import BytesIO

r=pd.read_csv('estimates.csv')
d=pd.read_sas('aerdat4.sas7bdat',encoding='latin1')
d=d.loc[d.BOG95ASD.eq(1)&d.TAB3SMPL.eq(1)]
def verify(item,values):
    a=values[d.VOUCH0.eq(1)]
    b=values[d.VOUCH0.eq(0)]
    estimate=100*(a.mean()-b.mean())
    stderr=100*np.sqrt(a.var(ddof=0)/len(a)+b.var(ddof=0)/len(b))
    actual=r.query('country=="Colombia" and item==@item').iloc[0]
    assert np.allclose([estimate,stderr],[actual.effect,actual.se])
verify('completion_minus_early',d.FINISH8-d.FINISH6)
verify('grade8_no_repeat',d.FINISH8*(1-d.REPT))
verify('grade8_repeat',d.FINISH8*d.REPT)
verify('below8_current_school',(1-d.FINISH8)*d.INSCHL)
with ZipFile('kenya.zip') as z:
    x=pd.read_stata(BytesIO(z.read('ozier2018JHRv1_1/dta/ozier_jhr_rep_data_v1_1.dta')),convert_categoricals=False)
a=x.loc[x.rkcpe.abs().lt(.8)]
for label,s in [('all',a),('older_men',a.loc[a.female.eq(0)&a.psdp_std98.gt(5)])]:
    y=s.finishsecondary-s.anysecondary
    v=s.rkcpe
    pred=[]
    for k in [0,1]:
        part=s.passrkcpe.eq(k)
        pred.append(np.polyfit(v[part],y[part],1)[1])
    actual=r.query('country=="Kenya" and sample==@label and bandwidth==80 and item=="completion_minus_early"').iloc[0]
    assert np.isclose(100*(pred[1]-pred[0]),actual.effect)
a=pd.read_csv('ghana-counts.csv')
s=a.groupby('offer')[['early','late','n']].sum()
assert s.n.sum()==1980
assert s.early.loc[0]==672 and s.early.loc[1]==558
assert s.late.loc[0]==375 and s.late.loc[1]==419
print('Independent grade, path and sample checks passed.')
for c in ['Ghana','Colombia','Kenya']:
    print(c,r.query('country==@c').p.count(),r.query('country==@c').holm_joint.lt(.05).sum())
