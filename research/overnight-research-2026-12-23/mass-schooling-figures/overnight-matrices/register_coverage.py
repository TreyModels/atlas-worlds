"""Partial bounds on agreement when validation registers cover a selected subset."""
from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parent
src=root.parent/'entry-validation'
u=pd.read_csv(src/'systems.csv')
r=pd.read_csv(src/'matched_registers.csv')
d=u.merge(r[['code','change']],how='left',on='code',validate='one_to_one')
rows=[]
for rule in ['prediction','stress_prediction']:
    called=d[d[rule].isin(['rise','fall'])]
    for name,g in [('both',called),*called.groupby(rule)]:
        available=g[g.change.notna()]
        hits=((available[rule]=='rise')&(available.change>0))|((available[rule]=='fall')&(available.change<0))
        n=len(g); m=len(available); h=int(hits.sum())
        rows.append(dict(rule=rule,direction=name,calls=n,verified=m,hits=h,misses=m-h,unverified=n-m,
                         min_possible_agreement=h/n,max_possible_agreement=(h+n-m)/n))
out=pd.DataFrame(rows)
assert out.iloc[0][['calls','verified','hits']].tolist()==[89,12,11]
out.to_csv(root/'register_coverage.csv',index=False)
print(out.to_string(index=False))
