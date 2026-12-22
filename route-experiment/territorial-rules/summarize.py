"""Positive gaps are China minus Europe. Allocate interactions over all six switch orders."""
from itertools import permutations
from pathlib import Path
import numpy as np
import pandas as pd

folder = Path(__file__).resolve().parent
rules = ['challenger','defender','absorption']
data = pd.concat(pd.read_csv(folder/f'{region}-{start}.csv').assign(block=start)
                 for region in ['china','europe'] for start in [1007,2007])
assert len(data)==1536
means = data.groupby(['block','profile',*rules,'region']).unified_years.mean().unstack()
means['gap']=means.china-means.europe
means.to_csv(folder/'means.csv')
rows = []
for (block,profile),group in data.groupby(['block','profile']):
    matched = group.pivot(index=['seed',*rules],columns='region',values='unified_years')
    gap = (matched.china-matched.europe).unstack(rules)
    assert gap.shape==(24,8) and not gap.isna().any().any()
    contributions = np.zeros((24,3))
    for order in permutations(range(3)):
        arm = [0]*3
        for rule in order:
            before = gap[tuple(arm)]
            arm[rule]=1
            contributions[:,rule] += (before-gap[tuple(arm)]).to_numpy()/6
    np.testing.assert_allclose(contributions.sum(axis=1),gap[0,0,0]-gap[1,1,1],atol=1e-9)
    draws=np.random.default_rng(1234).integers(0,24,(20000,24))
    for i,rule in enumerate(rules):
        values=contributions[:,i]
        lo,hi=np.quantile(values[draws].mean(axis=1),[.025,.975])
        rows.append(dict(block=block,profile=profile,rule=rule,gap_reduction=values.mean(),lo=lo,hi=hi))
effects=pd.DataFrame(rows)
effects.to_csv(folder/'contributions.csv',index=False)
print(means.gap.unstack(rules).round().to_string())
print(effects.round().to_string(index=False))
