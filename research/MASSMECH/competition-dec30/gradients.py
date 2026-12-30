"""WIDE April 2026. Same survey programme, consecutive complete dates.
Crossings: first below, middle above, next observed. Continuous: next annual
gain per 10 points of Q5 at start, adjusted for own starting rate (quadratic),
year, duration and country. Compare pooled and within-country estimates.
"""
import hashlib
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t as student
path=Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv'
assert hashlib.sha256(path.read_bytes()).hexdigest()=='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
levels={'primary':'comp_prim_1524','lower':'comp_lowsec_1524','upper':'comp_upsec_2029','two':'comp_higher_2yrs_2529','four':'comp_higher_4yrs_2529'}
d=pd.read_csv(path,encoding='latin1',usecols=['survey','iso_code','year','wealth','category']+[v+s for v in levels.values() for s in ['_m','_no']],low_memory=False)
d=d.query("category=='Wealth' and survey in ['DHS','MICS']").copy()
d['q']=d.wealth.str[-1].astype(int)
d=d.drop_duplicates(["survey","iso_code","year","q"],keep=False)
rows=[]
for (survey,iso),z in d.groupby(['survey','iso_code']):
 for level,v in levels.items():
  rates=z.pivot(index='year',columns='q',values=v+'_m')*100
  counts=z.pivot(index='year',columns='q',values=v+'_no')
  rates=rates.where(counts>=50).dropna().sort_index()
  for i in range(len(rates)-1):
   b,c=rates.iloc[i:i+2].itertuples(name=None)
   a=tuple(rates.iloc[i-1]) if i else None
   for q in range(1,6):
    gain=(c[q]-b[q])/(c[0]-b[0])
    prior=(b[q]-a[q-1])/(b[0]-rates.index[i-1]) if i else np.nan
    rows.append(dict(survey=survey,iso=iso,level=level,q=q,year=b[0],end=c[0],duration=c[0]-b[0],rich=b[5]/10,own=b[q]/10,gain=gain,prior=prior,accel=gain-prior,early=a[4] if i else np.nan,late=c[5],gapclosed=gain-(c[5]-b[5])/(c[0]-b[0])))
r=pd.DataFrame(rows)
r.to_csv('intervals.csv',index=False)
out=[]
for (survey,level,q),g in r.groupby(['survey','level','q']):
 for h in [60,70,80,90]:
  cross=g[(g.early<h)&(g.rich*10>=h)]
  below=g[(g.early<h)&(g.rich*10<h)&(g.late<h)]
  out.append(dict(survey=survey,level=level,q=q,h=h,n=len(cross),countries=' '.join(cross.iso),faster=(cross.accel>0).sum(),accel=cross.accel.mean(),below_n=len(below),below_accel=below.accel.mean(),gapclosed=cross.gapclosed.mean()))
t=pd.DataFrame(out)
t.to_csv('thresholds.csv',index=False)
print(t.query("survey=='DHS' and q==1 and h<=70").round(2).to_string(index=False))
print(t.query("survey=='MICS' and q==1 and h<=70")[['level','h','n']])
res=[]
for (survey,level,q),g in r.query('q<5').groupby(['survey','level','q']):
 for mode in ['pooled','within','acceleration']:
  s=g if mode=='pooled' else g[g.iso.isin(g.iso.value_counts().loc[lambda x:x>=2].index)]
  if mode=='acceleration':s=g.dropna(subset=['prior'])
  if s.iso.nunique()<8:continue
  formula='gain ~ rich + own + I(own**2) + year + duration'
  if mode=='within':formula+=' + C(iso)'
  if mode=='acceleration':formula+=' + prior'
  X=np.column_stack([np.ones(len(s)),s.rich,s.own,s.own**2,s.year-2000,s.duration])
  if mode=='within':X=np.column_stack([X,pd.get_dummies(s.iso,drop_first=True).values])
  if mode=='acceleration':X=np.column_stack([X,s.prior])
  if np.linalg.matrix_rank(X)<X.shape[1]:continue
  inv=np.linalg.pinv(X)
  beta=inv@s.gain.values
  scores=pd.Series(inv[1]*(s.gain.values-X@beta)).groupby(s.iso.values).sum()
  n,k=X.shape
  m=len(scores)
  se=np.sqrt((scores**2).sum()*m/(m-1)*(n-1)/(n-k))
  lo,hi=beta[1]+np.array([-1,1])*student.ppf(.975,m-1)*se
  res.append(dict(survey=survey,level=level,q=q,mode=mode,n=len(s),countries=s.iso.nunique(),slope=beta[1],lo=lo,hi=hi))
f=pd.DataFrame(res)
f.to_csv('gradients.csv',index=False)
print(f.query("survey=='DHS' and level in ['upper','two','lower'] and mode!='acceleration'").round(2).to_string(index=False))
