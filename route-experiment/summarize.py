"""Summarize paired 2x2 outcomes after both regional runs complete."""
from pathlib import Path
import pandas as pd

folder = Path(__file__).resolve().parent
data = pd.concat([pd.read_csv(folder/f'{r}.csv') for r in ('china','europe')])
data['early'] = data.first_unified.between(1,250)
data['ending'] = data.final_states.eq(1)
group = ['profile','region','internal','external']
assert data.groupby(group).seed.apply(lambda x: sorted(x)==list(range(1007,1031))).all()
summary = data.groupby(group).agg(early=('early','sum'), ending=('ending','sum'),
                                    mean_unified_years=('unified_years','mean'))
summary.to_csv(folder/'summary.csv')
print(summary.round(1))
paired = []
for (profile,region),rows in data.groupby(['profile','region']):
    for metric in ('early','ending','unified_years'):
        matrix = rows.pivot(index='seed',columns=['internal','external'],values=metric).astype(int)
        base = matrix[0,0]
        changes = {'internal_only':matrix[1,0]-base,'external_only':matrix[0,1]-base,
                   'both':matrix[1,1]-base,'interaction':matrix[1,1]-matrix[1,0]-matrix[0,1]+base}
        for arm,change in changes.items():
            paired.append(dict(profile=profile,region=region,metric=metric,arm=arm,
                               mean_change=change.mean(),increases=(change>0).sum(),
                               decreases=(change<0).sum(),ties=(change==0).sum()))
pd.DataFrame(paired).to_csv(folder/'paired.csv',index=False)
