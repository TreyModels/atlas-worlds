from pathlib import Path
import pandas as pd

folder = Path(__file__).resolve().parent
data = pd.concat(pd.read_csv(folder/f'{region}-{start}.csv').assign(block=start)
                 for region in ['china','europe'] for start in [1007,2007])
data['ending'] = data.final_states.eq(1).astype(int)
data['early'] = data.first_unified.between(1,250).astype(int)
keys = ['block','profile','region','admin','territory']
assert data.groupby(keys).size().eq(24).all() and len(data)==768
summary = data.groupby(keys).agg(ending=('ending','sum'),early=('early','sum'),years=('unified_years','mean'))
summary.to_csv(folder/'summary.csv')
print(summary.round().unstack('region').to_string())
effects = []
for (block,profile,region),group in data.groupby(keys[:3]):
    for metric in ['ending','early','unified_years']:
        arms = group.pivot(index='seed',columns=['admin','territory'],values=metric)
        assert len(arms)==24 and not arms.isna().any().any()
        for label,change in [('admin',arms[1,0]-arms[0,0]),('territory',arms[0,1]-arms[0,0]),
                             ('joint',arms[1,1]-arms[0,0]),('interaction',arms[1,1]-arms[1,0]-arms[0,1]+arms[0,0])]:
            effects.append(dict(block=block,profile=profile,region=region,metric=metric,contrast=label,
                                mean=change.mean(),increases=(change>0).sum(),decreases=(change<0).sum(),ties=(change==0).sum()))
pd.DataFrame(effects).to_csv(folder/'paired.csv',index=False)
