"""Same DHS windows as next_level. Q2+3 and Q3+4 are alternative middle
groups. Compare the fixed lower-level exposure with each group's acceleration.
"""
import pandas as pd
import numpy as np
from scipy.stats import t
from pathlib import Path
w=pd.read_csv('next_windows.csv').query("survey=='DHS'")
r=pd.read_csv('intervals.csv').query("survey=='DHS'")
output=[]
details=[]
groups={'Q1':[1],'Q2':[2],'Q3':[3],'Q4':[4],'Q5':[5],'Q2+3':[2,3],'Q3+4':[3,4]}
for name,qs in groups.items():
 rates=r[r.q.isin(qs)].groupby(['iso','level','year','end'])[['own','accel','gain']].mean().reset_index()
 s=w.merge(rates,left_on=['iso','level_high_post','year_post','end_post'],right_on=['iso','level','year','end'],validate='many_to_one')
 assert len(s)==len(w)
 s['group']=name
 s['start']=10*s.own-(s.gain-s.accel)*s.duration_high_pre
 details.append(s[['pair','iso','year_pre','year_post','end_post','group','start','own','gain','accel','catch_low_pre']])
 for pair,g in s.groupby('pair'):
  for mode in ['raw','adjusted','own_start','reverse','below90']:
   if mode=='below90':g=g[g.own_high_post<9].copy()
   x,y=('gain','catch_low_post') if mode=='reverse' else ('catch_low_pre','accel')
   if mode=='reverse':
    g=g.copy()
    g['gain']=g.gain-g.accel
   cols=[x]
   if mode!='raw':cols+=['bottom_low_pre','own_low_pre','own_high_pre','year_pre','duration_low_pre','duration_low_post']
   if mode=='own_start':cols[3]='start'
   X=np.column_stack([np.ones(len(g)),g[cols]])
   n,k=X.shape
   m=g.iso.nunique()
   assert np.linalg.matrix_rank(X)==k
   inv=np.linalg.pinv(X)
   beta=inv@g[y].values
   scores=pd.Series(inv[1]*(g[y].values-X@beta)).groupby(g.iso.values).sum()
   se=np.sqrt((scores**2).sum()*m/(m-1)*(n-1)/(n-k))
   lo,hi=beta[1]+np.array([-1,1])*t.ppf(.975,m-1)*se
   loo=[np.linalg.lstsq(X[g.iso!=i],g.loc[g.iso!=i,y],rcond=None)[0][1] for i in g.iso.unique()]
   output.append(dict(pair=pair,group=name,mode=mode,n=n,countries=m,slope=beta[1],lo=lo,hi=hi,p=2*t.sf(abs(beta[1]/se),m-1),loo_min=min(loo),loo_max=max(loo),middle_median=g.own.median()*10,above90=(g.own>=9).sum()))
f=pd.DataFrame(output)
from scipy.stats import rankdata
a=f.query("mode=='adjusted' and group in ['Q1','Q2','Q3','Q4','Q5']").p
f.loc[a.index,'holm']=np.minimum(1,(a.sort_values()*np.arange(len(a),0,-1)).cummax())
f.to_csv('quintile_results.csv',index=False)
pd.concat(details).to_csv('quintile_windows.csv',index=False)
print(f.query("mode=='below90' and group=='Q5'").round(2))
print(f.holm.min())
