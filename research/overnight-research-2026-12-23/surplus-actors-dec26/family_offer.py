"""Aggregate randomized voucher offer differences among surveyed Bogotá 1995 applicants."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import t

out=Path(__file__).resolve().parent
data=pd.read_sas(Path(sys.argv[1])/"district-cohorts-dec26/aerdat4.sas7bdat")
d=data[data.BOG95SMP.eq(1)]
rows=[]
for variable,unit in [("WORKING3","percentage points"),("HOURSUM","hours"),("INSCHL","percentage points"),("FINISH8","percentage points")]:
    sample=d[d.TAB3SMPL.eq(1)] if variable in ["INSCHL","FINISH8"] else d
    for label,subset in [("surveyed",sample),("mother_at_most_primary",sample[sample.MOM_SCH.le(5)]),("mother_above_primary",sample[sample.MOM_SCH.gt(5)])]:
        arms=[subset.loc[subset.VOUCH0.eq(i),variable].dropna() for i in [0,1]]
        if unit=="percentage points":
            assert all(a.isin([0,1]).all() for a in arms)
            arms=[100*a for a in arms]
        means=[a.mean() for a in arms]
        v=np.array([a.var()/len(a) for a in arms])
        df=v.sum()**2/sum(s*s/(len(a)-1) for s,a in zip(v,arms))
        delta=means[1]-means[0]
        w=t.ppf(.975,df)*np.sqrt(v.sum())
        rows.append(dict(measure=variable,unit=unit,subgroup=label,comparison=means[0],offered=means[1],
                         difference=delta,low=delta-w,high=delta+w,n_rounded=round(sum(map(len,arms))/10)*10))
pd.DataFrame(rows).to_csv(out/"family_offer.csv",index=False,float_format="%.5g")
