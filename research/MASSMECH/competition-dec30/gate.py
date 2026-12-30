"""Exploratory gate proxy. No microdata. Run with python3 gate.py."""
from pathlib import Path
import numpy as np
import pandas as pd

root = Path.home() / 'code/atlas-wt-mass-schooling-figures/research/MASSMECH'
ads = pd.read_csv(root / 'subic-occupations/occupations.csv')
workers = pd.read_csv(root / 'philippines-jobs/matched_occupations.csv')
codes = [1,2,3,4,5,7,8,9]
counts = ads.query('2019 <= year <= 2021').groupby('occupation').sum(numeric_only=True).loc[codes]
gap = workers.pivot(index='occupation',columns='year',values='employee_gap')
gap = gap.loc[workers.query('year==2022').occupation]
assert len(gap)==8 and not gap.isna().any().any()
y = gap[2022].to_numpy()
target = gap[[2023,2024]].to_numpy()
# A common net conditional value, normalized to 100 points, gives
# the gate difference in points. Estimate conversion to employment
# gap in 2022 with an intercept and nonnegative coefficient.
# Unknown general HS wording: one common share q requiring grade 12.
# Hold the occupation totals fixed. Draw conditional multinomial
# shares using a uniform Dirichlet prior on three categories.
rng = np.random.default_rng(20261230)
draws = 50000
def test(denominator, q):
    n = counts[denominator].to_numpy()
    explicit = counts.shs.to_numpy()
    generic = counts.high.to_numpy()
    cells = np.stack([explicit,generic,n-explicit-generic],axis=1)
    assert (cells>=0).all()
    shares = rng.gamma(cells+1, size=(draws,8,3))
    shares /= shares.sum(axis=2,keepdims=True)
    x = 100*(shares[:,:,0]+q*shares[:,:,1])
    fitted = []
    for j in range(8):
        keep = np.arange(8)!=j
        train = x[:,keep]
        centered = train-train.mean(axis=1,keepdims=True)
        slope = np.maximum(0, (centered@y[keep])/(centered**2).sum(axis=1))
        fitted.append(y[keep].mean()+slope*(x[:,j]-train.mean(axis=1)))
    pred = np.stack(fitted,axis=1)
    error = np.abs(pred[:,:,None]-target).mean(axis=1)
    print(denominator, 'q',np.mean(q), 'MAE',error.mean(axis=0).round(3),
          'MCSE', (error.std(axis=0)/np.sqrt(draws)).round(4),
          'joint 5/95',np.quantile(error.mean(axis=1),[.05,.95]).round(3))
    return pred.mean(axis=0)
if __name__=='__main__':
    print('n',counts.n.sum(),'explicit',counts.shs.sum(),'generic',counts.high.sum())
    for name,base in [('other occupations mean',(y.sum()-y)/7),('persistence',y)]:
        print(name,np.abs(base[:,None]-target).mean(axis=0))
    for denom in ['n','known']:
        for q in [0,1,rng.uniform(size=(draws,1))]:
            prediction = test(denom,q)
            if denom=='n' and np.ndim(q):
                gap['forecast'] = prediction
                print(gap.round(2))
                gap.to_csv('forecasts.csv')
