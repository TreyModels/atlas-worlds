"""Descriptive matching after the first tables. See FOLLOWUP.md."""
from hashlib import sha256
from pathlib import Path
import numpy as np
import pandas as pd
D=Path(__file__).resolve().parent
assert sha256((D/'FOLLOWUP.md').read_bytes()).hexdigest()==(D/'FOLLOWUP.sha256').read_text().split()[0]
x=pd.read_csv(D/'series.csv.gz',low_memory=False)
q=pd.read_csv(D.parent/'countries/input.csv.gz',usecols=['code','year','stage','income'])
q['stage']=q.stage.replace({'upper_secondary':'secondary'})
x=x.merge(q,how='left',validate='1:1').sort_values(['stage','code','year'])
x['ger']=(100*x['roll']/x.age).where((x['roll']>0)&(x.age>0))
b=x.groupby(['stage','code'])
x['e4']=b.ger.shift(-4)
x['delta']=x.e4-x.ger
x['inc']=np.log(b.income.shift(-4))
x['g4']=b.government.shift(-4)/x.government
x['g5']=b.government.shift(-5)/x.government
x['future']=b.ger.shift(-9)-x.e4
elig=pd.read_csv(D/'episodes.csv').query("rule=='main' and indicator=='government' and horizon==5 and calendar_eligible and ger_y4>ger_y0")
assert not elig.duplicated(['stage','code']).any()
results=[]
for event in elig.itertuples():
    t=x[(x.stage==event.stage)&(x.year==event.base_year)&(x.delta>0)].copy()
    r=t[t.code==event.code].iloc[0]
    assert r.g4>=1.10 and r.g5<=1.05
    t=t[t.code!=event.code].copy()
    v=t[t.future.notna()]
    out=dict(code=event.code,stage=r.stage,start=r.year,year4=r.year+4,ger4=r.e4,change=r.delta,g4=r.g4,g5=r.g5,post=r.future,
             other_n=len(t),other_observed=len(v),other_up=int(v.future.gt(0).sum()),other_fraction=v.future.gt(0).mean())
    t=t[(t.g4>=1.10)&(t.g5>=1.10)].copy()
    out['eligible_donors']=len(t)
    dist=(t[['e4','delta','inc']]-r[['e4','delta','inc']].astype(float))/[15,10,np.log(2.)]
    t['distance']=(dist**2).sum(axis=1,min_count=3)
    t=t[dist.abs().le(1).all(axis=1)].sort_values(['distance','code'])
    out['within_calipers']=len(t)
    if len(t):
        d=t.iloc[0]
        out.update(donor=d.code,donor_ger4=d.e4,donor_change=d.delta,log_income_diff=r.inc-d.inc,donor_g4=d.g4,donor_g5=d.g5,donor_post=d.future,gap=r.future-d.future)
    results.append(out)
a=pd.DataFrame(results)
a.to_csv(D/'matches.csv',index=False,float_format='%.10g')
summary=[]
for level,t in a.groupby('stage'):
    p=t.dropna(subset=['post','other_fraction'])
    m=t[t.donor.notna()]
    j=m[m.gap.notna()]
    summary.append(dict(stage=level,eligible=len(t),observed=len(p),rise=int(p.post.gt(0).sum()),share=p.post.gt(0).mean(),other_share=p.other_fraction.mean(),
      matched=len(m),paired_observed=len(j),unique_donors=j.donor.nunique(),paired_up=int(j.post.gt(0).sum()),donor_up=int(j.donor_post.gt(0).sum()),
      greater_change=int(j.gap.gt(0).sum()),median_gap=j.gap.median()))
out=pd.DataFrame(summary)
out.to_csv(D/'matches_summary.csv',index=False,float_format='%.10g')
print(out.to_string(index=False))
