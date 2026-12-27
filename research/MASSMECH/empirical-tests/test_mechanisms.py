"""Score the twelve cells in mechanism-rule.md."""
from pathlib import Path
import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
fig = here.parents[1] / "overnight-research-2026-12-23/mass-schooling-figures"
cases, summaries = [], []

def predict(train, test, columns, outcome):
    x = train[columns]
    scale = x.std(ddof=0).replace(0, 1)
    z = ((x - x.mean()) / scale).to_numpy()
    y = train[outcome]
    coef = np.linalg.solve(z.T @ z + np.eye(len(columns)), z.T @ (y - y.mean()))
    return y.mean() + ((test[columns] - x.mean()) / scale).to_numpy() @ coef

def score(name, groups, baseline, predictor, target, minimum):
    pieces = []
    for train, test in groups:
        if train.code.nunique() < minimum or test.empty:
            continue
        rows = test[['code','year','region']].copy()
        for key, cols in [('base', baseline), ('added', baseline + [predictor])]:
            rows[key] = (test[target] - predict(train, test, cols, target)) ** 2
        pieces.append(rows.assign(test=name))
    result = dict(test=name, countries=0, rows=0)
    if pieces:
        data = pd.concat(pieces)
        cases.append(data)
        gains = (data.base-data.added).groupby(data.code).mean()
        result.update(countries=len(gains), rows=len(data), improved=int((gains>0).sum()),
                      mean_gain=gains.mean(), baseline_mse=data.groupby('code').base.mean().mean())
        if len(gains)>=10:
            dist=np.random.default_rng(429).choice(gains,(10000,len(gains))).mean(axis=1)
            result['low'],result['high']=np.quantile(dist,[.025/12,1-.025/12])
    summaries.append(result)

panel = pd.read_csv(fig/'direction-111/source.csv.gz').set_index(['code','year'])
for col in panel.columns.difference(['primary_survey']):
    panel[col] = np.log(panel[col].where(panel[col]>0))
folds = {c:i%5 for i,c in enumerate(sorted(set(panel.index.get_level_values('code'))))}
def shifted(series, offset):
    series=series.reset_index()
    series.year-=offset
    return series.set_index(['code','year']).iloc[:,0]

for pair in [('primary_intake','lower_roll'),('primary_survey','lower_staff')]:
    for src,dst in (pair,pair[::-1]):
        age=panel['primary_age' if dst.startswith('primary') else 'lower_age']
        prior=lambda s: s-shifted(s,-5)
        frame=pd.concat(dict(level=panel[dst],trend=prior(panel[dst]),age=prior(age),
                             source=prior(panel[src]),target=shifted(panel[dst],6)-shifted(panel[dst],1)),axis=1).dropna().reset_index()
        frame['fold']=frame.code.map(folds)
        frame['region']=''
        batches=((frame[(frame.year+6<=year)&(frame.fold!=fold)], test)
                 for (year,fold),test in frame.groupby(['year','fold']))
        score(src+' to '+dst,batches,['level','trend','age'],'source','target',30)

pairs=pd.read_csv(fig/'feedback_pairs.csv')
for method,measure in [('global_long','post'),('survey_observed','reported')]:
    for src,dst in [('primary','fewer'),('fewer','primary'),('lower','fewer'),('fewer','lower')]:
        base=['primary0','lower0','f0','base_income']
        if 'lower' in (src,dst):
            base.append('primary')
        frame=pairs[(pairs.method==method)&(pairs.measure==measure)].dropna(subset=base+[src,dst,'region'])
        assert not frame.code.duplicated().any()
        batches=((frame[frame.region!=region],test) for region,test in frame.groupby('region'))
        score(f'{method}: {src} to {dst}',batches,base,src,dst,20)

pd.concat(cases).to_csv(here/'mechanism_cases.csv',index=False)
pd.DataFrame(summaries).to_csv(here/'mechanism_scores.csv',index=False)
