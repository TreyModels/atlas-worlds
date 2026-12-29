"""Replay the timing sensitivity on the MASSMECH panel at e365000f."""
from pathlib import Path
from argparse import ArgumentParser
import numpy as np
import pandas as pd

parser = ArgumentParser()
parser.add_argument('repo', type=Path)
repo = parser.parse_args().repo
out = Path(__file__).resolve().parent
root = repo / 'research/overnight-research-2026-12-23/mass-schooling-figures'
panel = pd.read_csv(root / 'direction-111/source.csv.gz').set_index(['code','year'])
columns = ['primary_intake','lower_roll','primary_age','lower_age']
panel = np.log(panel[columns].where(panel[columns] > 0))
assert panel.index.is_unique
folds = {c:i%5 for i,c in enumerate(sorted(panel.index.get_level_values('code').unique()))}
targets = {'1_to_6':(1,6), '0_to_3':(0,3), '0_to_1':(0,1), '0_to_6':(0,6)}
baseline = ['level','trend','age']

def at(series, offset):
    code, year = series.index.to_frame(index=False).to_numpy().T
    return pd.Series(series.to_numpy(), index=pd.MultiIndex.from_arrays([code,year-offset],names=['code','year']))

def predict(train, test, cols):
    center = train[cols].mean()
    scale = train[cols].std(ddof=0).replace(0, 1)
    x = ((train[cols]-center)/scale).to_numpy()
    y = train.target
    beta = np.linalg.solve(x.T @ x + np.eye(len(cols)), x.T @ (y-y.mean()))
    return y.mean()+((test[cols]-center)/scale).to_numpy() @ beta

def forecast(src, dst, start, end):
    age = panel['primary_age' if dst=='primary_intake' else 'lower_age']
    frame = pd.DataFrame(dict(level=panel[dst],trend=panel[dst]-at(panel[dst],-5),
                              age=age-at(age,-5),source=panel[src]-at(panel[src],-5),
                              target=at(panel[dst],end)-at(panel[dst],start))).dropna().reset_index()
    frame['fold'] = frame.code.map(folds)
    pieces = []
    for (year, fold), test in frame.groupby(['year','fold']):
        train = frame[(frame.year+end<=year)&(frame.fold!=fold)]
        if train.code.nunique()<30:
            continue
        part = test[['code','year','fold','target']].copy()
        for name,cols in [('base',baseline),('added',baseline+['source'])]:
            part[name+'_forecast'] = predict(train,test,cols)
            part[name] = (part.target-part[name+'_forecast'])**2
        pieces.append(part)
    return pd.concat(pieces).set_index(['code','year']).sort_index()

def change(base, added):
    return 100*(added/base-1)

def intervals(draws, count):
    q = np.quantile(draws,[.025,.975,.025/count,1-.025/count])
    return dict(zip(['low','high','family_low','family_high'],q))

scores, losses, comparisons = [], [], []
published = pd.read_csv(repo/'research/MASSMECH/empirical-tests/mechanism_cases.csv')
for src,dst in [('primary_intake','lower_roll'),('lower_roll','primary_intake')]:
    direction = src+' to '+dst
    results = {label:forecast(src,dst,*target) for label,target in targets.items()}
    original = published[published.test==direction].set_index(['code','year']).sort_index()
    pd.testing.assert_frame_equal(results['1_to_6'][['base','added']],original[['base','added']],atol=1e-11,rtol=1e-9)
    common = original.index
    for data in results.values():
        common = common.intersection(data.index)
    for label,data in results.items():
        losses.append(data.assign(direction=direction,horizon=label,common=data.index.isin(common)))
        for sample,part in [('available',data), ('common',data.loc[common])]:
            avg = part.groupby('code')[['base','added']].mean()
            rng = np.random.default_rng(429)
            idx = rng.integers(0,len(avg),size=(50000,len(avg)))
            dist = change(avg.base.to_numpy()[idx].mean(axis=1), avg.added.to_numpy()[idx].mean(axis=1))
            value = change(avg.base.mean(),avg.added.mean())
            scores.append(dict(direction=direction,horizon=label,sample=sample,systems=len(avg),origins=len(part),
                               improved=(avg.added<avg.base).sum(),base=avg.base.mean(),added=avg.added.mean(),
                               pct_change=value,**intervals(dist,16)))
            if sample=='common':
                if label=='1_to_6':
                    reference, ref_dist = value, dist
                else:
                    comparisons.append(dict(direction=direction,horizon=label,delta_pp=value-reference,
                                            **intervals(dist-ref_dist,6)))
pd.concat(losses).to_csv(out/'origin-losses.csv')
for rows,file in [(scores,'scores.csv'),(comparisons,'horizon-contrasts.csv')]:
    table = pd.DataFrame(rows)
    table.to_csv(out/file,index=False)
    print(table.round(4).to_string(index=False))
