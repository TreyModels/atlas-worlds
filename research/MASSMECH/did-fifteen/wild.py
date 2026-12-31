"""Exact enumeration of the restricted Rademacher wild cluster bootstrap for the 11-country informal-work comparison."""
import pandas as pd,numpy as np
from pathlib import Path
from statsmodels.stats.multitest import multipletests
root=Path(__file__).resolve().parent
R=root.parent if (root.parent/'progression-dec30').exists() else Path('/Users/treymenefee/code/atlas-wt-massmech-dec30/research/MASSMECH')
o=root if (root/'results.csv').exists() else root/'fifteen'
d=pd.read_csv(R/'progression-dec30/labour/age_panel.csv').query("age=='Y25-54'").rename(columns={'iso':'code'})
d['gap']=d.informalrate2-d.informalrate3
d=d[['code','source','year','gap','spread3']].dropna()
a=d.merge(d.assign(year=d.year+3),on=['code','source','year'],suffixes=['','_old'],validate='1:1')
a=a.merge(d.assign(year=d.year+6),on=['code','source','year'],suffixes=['','_earlier'],validate='1:1')
a=a[a.groupby('code').year.transform('size')>=2].reset_index(drop=True)
r=pd.read_csv(o/'results.csv')
r=r[r['mode']!='wild'].copy()
codes=pd.get_dummies(a.code,dtype=float)
years=pd.get_dummies(a.year,dtype=float).iloc[:,1:]
trend=codes.mul(a.year-a.groupby('code').year.transform('mean'),axis=0).iloc[:,1:]
x=(a.spread3-a.spread3_old)/10
y=a.gap-a.gap_old
prior=a.gap_old-a.gap_earlier
Z=np.column_stack([a.gap_old,a.spread3_old,prior,codes,years,trend])
X=np.column_stack([x,Z])
H=np.linalg.pinv(X)
b=H@y
assert np.isclose(b[0],r.query('test==11 and name=="2 to 3 prime informal" and mode=="trend"').estimate.iloc[0])
u=y-Z@np.linalg.lstsq(Z,y,rcond=None)[0]
G=codes.to_numpy()
B=G.shape[1]
signs=2*((np.arange(2**B)[:,None]>>np.arange(B))&1)-1
Y=u.to_numpy()[:,None]*(G@signs.T)
def score(target):
    beta=H@target
    resid=target-X@beta
    se=np.linalg.norm(G.T@(H[0,:,None]*resid),axis=0)
    return beta[0]/se
observed=score(y.to_numpy()[:,None])[0]
replay=score(Y)
prob=np.mean(np.abs(replay)>=abs(observed)-1e-10)
print('wild p',prob,'signs',len(replay),'T',observed)
new=dict(test=11,name='2 to 3 prime informal',mode='wild',n=B,windows=len(a),estimate=b[0],p=prob)
r=pd.concat([r,pd.DataFrame([new])],ignore_index=True)
r['holm']=multipletests(r.p,method='holm')[1]
r.to_csv(o/'results.csv',index=False)
print('tests',len(r),'adjusted',r.iloc[-1].holm)
print(r.query('holm<.05')[['test','name','mode','n','estimate','holm']].round(5).to_string(index=False))
