"""Country deletion uncertainty allowing for the same countries serving as training data."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
out=Path(__file__).resolve().parent
def leave_out(g,omit):
    g=g[g.code!=omit].reset_index(drop=True)
    x=pd.DataFrame({'constant':1.,'net':g.net0,'prior':g.prior,'earlier':g.earlier})
    for k in [60,80,95]:
        x['spline'+str(k)]=(g.net0-k).clip(lower=0)
    x=pd.concat([x,pd.get_dummies(g.t,drop_first=True,dtype=float)],axis=1).to_numpy()
    y=g.gain.to_numpy()
    w=1/g.groupby('code').t.transform('size').to_numpy()
    countries=g.code.to_numpy()
    s=x.T*w
    xtx=s@x
    xty=s@y
    preds=[]
    for country in g[g.target].code.unique():
        omit=countries==country
        test=omit&g.target.to_numpy()
        b=np.linalg.lstsq(xtx-s[:,omit]@x[omit],xty-s[:,omit]@y[omit],rcond=None)[0]
        preds.append(g.loc[test,['code','t']].assign(resid=y[test]-x[test]@b))
    return pd.concat(preds,ignore_index=True)
all_rows=[]
for folder in [out,out/'november']:
    a=pd.read_csv(folder/'histories.csv.gz').query('stable')
    upper=a[a.stage=='upper']
    lower=a[a.stage=='lower']
    rows=[]
    for country in [None,*a.code.unique()]:
        u=leave_out(upper,country)
        l=leave_out(lower,country)
        paired=u.merge(l,on=['code','t'],suffixes=('_U','_L'))
        paired['resid']=paired.resid_U-paired.resid_L
        rows.append(dict(country=country,upper=u.groupby('code').resid.mean().mean(),gap=paired.groupby('code').resid.mean().mean()))
    z=pd.DataFrame(rows)
    z.to_csv(folder/'jackknife.csv',index=False)
    for k in ['upper','gap']:
        n=len(z)-1
        center=z[k].iloc[0]
        se=np.sqrt((n-1)*z[k].iloc[1:].var(ddof=0))
        margin=se*t.ppf(.975,n-1)
        all_rows.append(dict(vintage=folder.name,outcome=k,systems=n,estimate=center,se=se,lo=center-margin,hi=center+margin))
summ=pd.DataFrame(all_rows)
summ.to_csv(out/'jackknife_intervals.csv',index=False)
print(summ.round(3).to_string(index=False))
