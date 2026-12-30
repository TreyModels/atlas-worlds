import pandas as pd
from pathlib import Path
d=pd.read_csv(Path.home()/'code/atlas-wt-mass-schooling-figures/research/MASSMECH/dhs-wealth-transitions/wide/cells.csv')
out=[]
for key,g in d.dropna(subset=['q1','q5']).groupby(['survey','metric','iso3']):
 g=g.sort_values('year')
 if len(g)<3 or g.year.duplicated().any():continue
 for h in [80,90]:
  for a,b,c in zip(g.itertuples(),list(g.itertuples())[1:],list(g.itertuples())[2:]):
   if a.q5>=h:continue
   if b.q5>=h:kind='cross'
   elif c.q5<h:kind='below'
   else:continue
   before=(b.q1-a.q1)/(b.year-a.year)
   after=(c.q1-b.q1)/(c.year-b.year)
   out.append((*key,h,kind,a.year,b.year,c.year,a.q5,b.q5,c.q5,a.q1,b.q1,c.q1,before,after,after-before))
r=pd.DataFrame(out,columns='survey level country threshold group first middle last rich1 rich2 rich3 poor1 poor2 poor3 before after change'.split())
r.to_csv('crossings.csv',index=False)
print(r.groupby(['level','threshold','group']).agg(n=('country','size'),countries=('country','nunique'),mean=('change','mean'),median=('change','median')).round(2))
print(r[r.group=='cross'][['survey','level','country','threshold','change']].round(2).to_string(index=False))
print(d.groupby('metric').q5.max())
