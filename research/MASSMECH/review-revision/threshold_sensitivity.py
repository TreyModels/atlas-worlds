"""Rebuild the risk sets and flag large five-year falls in either school series."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import pandas as pd
import numpy as np

p=ArgumentParser()
p.add_argument("repo",type=Path)
p.add_argument("lee_stata",type=Path)
args=p.parse_args()
root=args.repo/"research/overnight-research-2026-12-23"
out=Path(__file__).resolve().parent
assert sha256(args.lee_stata.read_bytes()).hexdigest()=="892573a50e9b435bef212e61208a481fe2dc4f4f32b8e46e58726f4eab258b58"
raw=pd.read_stata(args.lee_stata,convert_categoricals=False).query("sex=='F'").merge(pd.read_csv(root/"global-history-dec26/historical_membership.csv"),on="country")
cases=pd.read_csv(root/"mass-schooling-figures/threshold_cases.csv").query("cap==5 and comparison=='global'")
results=[]
for c in cases.itertuples():
    previous="pri" if c.level=="sec" else "sec"
    y=raw.pivot(index="year",columns="code",values=c.level)
    x=raw.pivot(index="year",columns="code",values=previous)
    t=c.year
    dates=[t-5,t,t+5,t+10]
    initial=y.loc[t]-y.loc[t,c.case]
    trend=y.loc[t]-y.loc[t-5]
    delta=trend-trend[c.case]
    eligible=(y.loc[:t].max()<50)&y.loc[dates].notna().all()&(y.loc[[t+5,t+10]].min()<50)&(initial.abs()<=5)&(delta.abs()<=5)
    order=(initial**2+delta**2)[eligible].sort_index().sort_values(kind="stable").index
    diff=x.loc[t,c.case]-x.loc[t,order]
    assert order[0]==c.nearest_code and abs(diff.mean()-c.all_mean)<2e-5
    # A flag identifies an abrupt fall, which could also be a real contraction.
    flags=(y.loc[dates].diff().min()<=-15)|(x.loc[dates].diff().min()<=-15)
    keep=order[~flags[order]]
    valid=len(keep)>0 and not flags[c.case]
    results.append(dict(level=c.level,case=c.case,year=t,old_nearest=diff.iloc[0],old_all=diff.mean(),
                        flagged_case=flags[c.case],flagged_controls=sum(flags[order]),
                        retained=valid,new_nearest=diff[keep].iloc[0] if valid else np.nan,
                        new_all=diff[keep].mean() if valid else np.nan))
data=pd.DataFrame(results)
data.to_csv(out/"threshold-jumps.csv",index=False)
print(data.groupby("level").agg(n=("case","count"),retained=("retained","sum"),nearest=("new_nearest","median"),all_controls=("new_all","median")))
