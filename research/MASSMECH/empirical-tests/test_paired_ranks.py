"""Country jackknife on common-support directional rank correlations."""
import numpy as np
import pandas as pd
from scipy.stats import t
from lead_inputs import here, root
arc = root/'research/overnight-research-2026-12-23/mass-schooling-figures/outcome-matrix'
stocks = pd.read_csv(arc/'rank-entry/stocks.csv').pivot(index=['code','year'],columns='stage',values='pct')
panel = stocks.join(pd.read_csv(arc/'productivity/productivity.csv.gz').set_index(['code','year']))
later = panel.reset_index()
later.year -= 10
data = panel.join(later.set_index(['code','year']),rsuffix='_later').dropna().reset_index()
codes = sorted(data.code.unique())

def fit(frame):
    ranks = frame.drop(columns=['code']).groupby('year').rank(pct=True)
    ranks -= ranks.groupby(frame.year).transform('mean')
    def partial(x,y):
        base = ranks[y]
        def residual(v):
            return v - base*((base@v)/(base@base))
        return residual(ranks[x]).corr(residual(ranks[y+'_later']))
    return np.array([[partial(s,'productivity'),partial('productivity',s)] for s in stocks])

full = fit(data)
ref = pd.read_csv(arc/'productivity/results.csv').query('sample=="common"')
for stage,values in zip(stocks,full):
    assert np.allclose(values,[ref.query('stage==@stage and early==@k').r.item() for k in (stage,'productivity')])
loo = np.array([fit(data[data.code!=c]) for c in codes])
diff = full[:,0]-full[:,1]
se = np.std(loo[:,:,0]-loo[:,:,1],axis=0)*np.sqrt(len(codes)-1)
p = 2*t.sf(np.abs(diff/se),len(codes)-1)
result = pd.DataFrame(dict(stage=stocks.columns,countries=len(codes),windows=len(data),forward=full[:,0],
                           reverse=full[:,1],difference=diff,se=se,p=p)).sort_values('p')
result['holm'] = (result.p*np.arange(4,0,-1)).cummax().clip(upper=1)
result.to_csv(here/'paired_ranks.csv',index=False)
