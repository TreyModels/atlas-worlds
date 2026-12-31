"""Robust regression, paired country comparisons, and timing support."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from scipy.optimize import least_squares
from scipy.stats import median_abs_deviation
from zipfile import ZipFile
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'windows.csv.gz')
def train(g,y,drop=None):
    x=g.copy()
    cols=['log_roll','log_age_count','log_age','net0','gross0','ptr0','year']
    if drop:cols.remove(drop)
    X=np.column_stack([np.ones(len(x)),x[cols].to_numpy()])
    obs=x[y].to_numpy()
    w=1/x.groupby('code').year.transform('size').to_numpy()
    b=np.linalg.lstsq(X*np.sqrt(w[:,None]),obs*np.sqrt(w),rcond=None)[0]
    error=obs-X@b
    scale=max(1.4826*median_abs_deviation(error),1.)
    for k in range(12):
        weights=np.sqrt(w*np.minimum(1,1.5*scale/np.maximum(np.abs(error),.001)))
        b=np.linalg.lstsq(X*weights[:,None],obs*weights,rcond=None)[0]
        error=obs-X@b
    return dict(zip(['intercept']+cols,b))
def jack(g,y):
    estimated=train(g,y)
    z=pd.DataFrame([train(g[g.code!=c],y) for c in g.code.unique()])
    results=[]
    for col in ['log_roll','log_age_count']:
        n=len(z)
        coef=estimated[col]*10
        ci=10*t.ppf(.975,n-1)*np.sqrt((n-1)*z[col].var(ddof=0))
        results.append(dict(term=col,coef=coef,lo=coef-ci,hi=coef+ci))
    return results
rows=[]
for (ed,stage),g in d.groupby(['edition','stage']):
    for label,b in [('all',g),('flat',g[g.age_flat]),('common',g[g.both]),('timing',g[g.stable_timing]),('unflagged',g[g.clean])]:
        for y in ['log_staff'] if label!='timing' else ['log_staff_before','log_staff','log_staff_after']:
            for result in jack(b,y):
                rows.append(dict(edition=ed,stage=stage,sample=label,outcome=y,systems=b.code.nunique(),windows=len(b),**result))
r=pd.DataFrame(rows)
r.to_csv(out/'robust.csv',index=False)
print(r.query("edition=='nov' and sample in ['all','timing']")[['stage','sample','outcome','term','coef','lo','hi']].round(2).to_string(index=False))
