"""Counting cohort and staffing changes. Invoke from the MASSMECH root."""
import numpy as np,pandas as pd
from pathlib import Path
import sys
out=Path(__file__).resolve().parent
s=pd.read_csv('trajectories/data/panel.csv.gz',low_memory=False)
k=pd.read_csv('trajectories/data/school_structure.csv.gz').rename(columns={'duration':'length'})
s=s.merge(k,on=['code','stage','year'],validate='1:1',how='left')
assert not s.duplicated(['stage','code','year']).any()
s=s.sort_values(['stage','code','year']).reset_index(drop=True)
g=s.groupby(['stage','code'])
assert g.year.diff().dropna().eq(1).all()
s['unflagged']=s.clean.eq(1)&s.staff_flag.isna()
def at(x,j):return g[x].shift(-j)
def delta(x,a,b):return 100*np.log(at(x,b)/at(x,a))
def diff(x,a,b):return at(x,b)-at(x,a)
s['ger']=100*s.roll/s.age
s['density']=1000*s.staff/s.roll
s['rate']=1000*s.staff/s.age
s['log_income']=np.log(s.income)
s['period']=s.year
a=s[['stage','code','year','region']].copy()
a['start']=at('ger',-3)
a['base_income']=at('log_income',-3)
a['baseline_staff']=at('density',-3)
a['ratio_change']=diff('ger',-3,0)
a['age_change']=delta('age',-3,0)
a['roll_change']=delta('roll',-3,0)
a['staff_change']=delta('staff',-3,0)
a['density_change']=delta('density',-3,0)
a['growth']=a.staff_change>=100*np.log(1.02)
a['both']=a.growth&(a.roll_change>=100*np.log(1.02))
a['pause']=a.ratio_change.abs()<=3
a['stable']=True
for j in range(-9,4):
 a['stable']&=(at('entry',j)==at('entry',-3))&(at('length',j)==at('length',-3))
a.loc[a.stage=='tertiary','stable']=True
a['clean']=True
for j in range(-9,4):a['clean']&=at('unflagged',j).eq(True)
for j,b in [(-9,'early'),(-6,'prior'),(0,'later')]:
 for k in ['roll','age','staff','density','rate']:
  a[b+'_'+k]=delta(k,j,j+3)
 a[b+'_ger']=diff('ger',j,j+3)
 a[b+'_excess']=a[b+'_roll']-a[b+'_age']
a['later_ratio']=at('ger',3)
a['end_ratio']=at('ger',0)
a['future_roll']=at('roll',3)
a['future_age']=at('age',3)
a['roll0']=s.roll
a['age0']=s.age
a['staff0']=s.staff
a['lead']=delta('roll',1,4)
a['lead_excess']=a.lead-delta('age',1,4)
a['lead_ger']=diff('ger',1,4)
a=a.replace([np.inf,-np.inf],np.nan)
a=a[a.pause & a.stable & a.year.between(2007,2021)]
base=['start','base_income','baseline_staff','ratio_change','age_change','roll_change','staff_change','prior_roll','prior_age','prior_staff','later_roll','later_age']
a=a.dropna(subset=base)
a.to_csv(out/'capacity.csv',index=False)
print(a.groupby(['stage','growth']).agg(countries=('code','nunique'),windows=('code','size'),clean=('clean','sum'),complete=('early_roll','count'),both=('both','sum')))
print(a.dropna(subset=['early_roll','early_staff','early_age']).groupby(['stage','growth']).code.nunique())
print(a[a.roll_change>=100*np.log(1.02)].groupby(['stage','growth']).code.nunique())
print(a.groupby(['stage','growth']).year.agg(['min','max']))
