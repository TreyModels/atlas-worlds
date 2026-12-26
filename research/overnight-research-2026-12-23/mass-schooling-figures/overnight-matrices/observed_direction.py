"""One-year separation, reported endpoints, six directional completion comparisons."""
from pathlib import Path
import numpy as np
import pandas as pd
import subprocess



root = Path(__file__).resolve().parent
stages = ['primary','lower_secondary','upper_secondary']
parts = []
for i, name in enumerate(stages, 1):
    a = np.load(root.parent / f'observed-audit/draws/CR.{i}-chart.npz')
    values = np.where(a['reported'], a['values'][:,:,0], np.nan)
    parts.append(pd.DataFrame(values,index=a['codes'],columns=a['years']).rename_axis(
        index='system',columns='year').stack().rename(name))
panel = pd.concat(parts,axis=1).dropna()
def offset(k):
    frame = panel.reset_index()
    frame.year -= k
    return frame.set_index(['system','year'])
past = offset(5)-panel
future = offset(11)-offset(6)
ids = past.dropna().index.intersection(future.dropna().index)
# Iteratively remove singleton fixed-effect groups, which supply no within variation.
while True:
    keys = ids.to_frame(index=False)
    keep = (keys.groupby('system').year.transform('size')>1) & (keys.groupby('year').system.transform('size')>1)
    if keep.all(): break
    ids = ids[keep]
dummies = pd.get_dummies(keys.astype(str),dtype=float).values
q,singular,_ = np.linalg.svd(dummies,full_matrices=False)
rank = np.linalg.matrix_rank(dummies)
q = q[:,:rank]
def residual(frame):
    v = frame.loc[ids].values
    u = v-q@(q.T@v)
    assert np.max(abs(q.T@u))<1e-8
    return u
x,y = residual(past),residual(future)
groups = pd.factorize(keys.system)[0]
g,n = len(set(groups)),len(ids)
rows = []
for i,early in enumerate(stages):
    for j,late in enumerate(stages):
        if i==j: continue
        v,w = x[:,i],y[:,j]
        ss = v@v
        b = (v@w)/ss
        scores = np.bincount(groups,weights=v*(w-b*v))
        se = np.linalg.norm(scores)/ss*np.sqrt(g/(g-1)*(n-1)/(n-rank-1))
        crit,prob = map(float, subprocess.check_output(["Rscript","-e",f"cat(qt(.975,{g-1}),2*pt(-abs({b/se}),{g-1}))"],text=True).split())
        margin = crit*se
        rows.append(dict(early=early,late=late,systems=g,windows=n,b=b,low=b-margin,
                         high=b+margin,p=prob))
result = pd.DataFrame(rows)
result['holm_six'] = result.p.sort_values().mul(np.arange(len(result),0,-1)).cummax().clip(upper=1)
result.to_csv(root/'observed_direction.csv',index=False)
