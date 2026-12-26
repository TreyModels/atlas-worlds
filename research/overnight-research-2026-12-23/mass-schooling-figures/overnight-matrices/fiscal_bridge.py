"""Held-country-out validation of joint random-walk bridges for measured tax and completion."""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
rng = np.random.default_rng(811302)
raw = Path.home()/'overnight-research-local/global-goals-dec26/GC.TAX.TOTL.GD.ZS.zip'
with ZipFile(raw) as z:
    tax = pd.read_csv(z.open(next(k for k in z.namelist() if k.startswith('API_'))),
                      skiprows=4).set_index('Country Code')
a = np.load(root.parent/'observed-audit/draws/CR.3-chart.npz')
years = a['years']
panels = {}
increments = {}
for code, values, flags in zip(a['codes'], a['values'], a['reported']):
    if code not in tax.index: continue
    revenue = tax.loc[code, years.astype(str)].to_numpy(float)
    revenue[(revenue<0)|(revenue>100)] = np.nan
    panel = np.column_stack([np.where(flags,values[:,0],np.nan),revenue])
    panels[code] = panel
    dif = np.diff(panel,axis=0)
    increments[code] = dif[np.isfinite(dif).all(1)]
def conditional(panel, target, sigma):
    # Integrate over an unrestricted country-specific starting level for each series.
    t,j = np.where(np.isfinite(panel))
    t0,j0 = target
    def cov(t1,j1,t2,j2):
        return np.minimum.outer(t1,t2)*sigma[np.ix_(j1,j2)]
    X = np.eye(2)[j]
    K = cov(t,j,t,j)
    block = np.block([[K,X],[X.T,np.zeros((2,2))]])
    cross = np.column_stack([cov(t0,j0,t,j),np.eye(2)[j0]])
    weights = np.linalg.solve(block,cross.T).T
    mu = weights[:,:len(t)]@panel[t,j]
    var = np.diag(cov(t0,j0,t0,j0)-weights@cross.T)
    return mu,np.sqrt(np.maximum(var,0))
rows=[]
for code,panel in panels.items():
    training=[v for c,v in increments.items() if c!=code and len(v)]
    for j,name in enumerate(['upper_completion','tax_share']):
        ix=np.flatnonzero(np.isfinite(panel[:,j]))
        if len(ix)<4 or np.isfinite(panel[:,1-j]).sum()<2:continue
        choices=[k for k in range(1,len(ix)-2) if ix[k+2]-ix[k-1]<=10]
        if not choices:continue
        k=rng.choice(choices)
        hidden=ix[k:k+2]
        masked=panel.copy()
        masked[hidden[0]:hidden[-1]+1,j]=np.nan
        draws=[]
        for _ in range(100):
            sample=np.concatenate([training[i] for i in rng.integers(len(training),size=len(training))])
            sigma=np.cov(sample.T)
            mu,sd=conditional(masked,(hidden,np.repeat(j,2)),sigma)
            draws.append(np.clip(rng.normal(mu,sd),0,100))
        est=np.mean(draws,axis=0)
        lo,hi=np.quantile(draws,[.025,.975],axis=0)
        linear=np.interp(hidden,ix[[k-1,k+2]],panel[ix[[k-1,k+2]],j])
        for i,h in enumerate(hidden):
            rows.append(dict(code=code,year=years[h],field=name,gap=ix[k+2]-ix[k-1],
                             actual=panel[h,j],estimate=est[i],low=lo[i],high=hi[i],linear=linear[i]))
d=pd.DataFrame(rows)
d.to_csv(root/'fiscal_masked.csv',index=False)
for name,g in d.groupby('field'):
    print(name,g.code.nunique(),len(g),(g.estimate-g.actual).abs().mean(),
          (g.linear-g.actual).abs().mean(),g.actual.between(g.low,g.high).mean())
