"""Five-year forecasts using earlier outcomes from other World Bank regions."""
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
DATA = Path.home() / 'atlas-work-2026-11-23/lead_verify/mirror/data/data'
SERIES = ['sec', 'fertility', 'u5mr']
ORIGINS = (2000, 2005, 2010, 2015)
meta = json.loads((DATA / 'meta.json').read_text())
regions = {code: info['region'].strip() for code, info in meta.items()
           if info['region'].strip() != 'Aggregates'}


def series(name, offset, column):
    rows = json.loads((DATA / f'{name}.json').read_text())
    data = pd.DataFrame(rows, columns=['code', 'year', column])
    data['year'] -= offset
    return data.set_index(['code', 'year'], verify_integrity=True)


def predict(train, test, columns, target):
    x, z = train[columns].to_numpy(), test[columns].to_numpy()
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    z = (z - x.mean(axis=0)) / scale
    x = (x - x.mean(axis=0)) / scale
    y = train[target + '_next'] - train[target]
    coef = np.linalg.solve(x.T @ x + np.eye(len(columns)), x.T @ (y - y.mean()))
    return test[target] + y.mean() + z @ coef


frames = [series(name, lag, name + suffix) for name in SERIES
          for lag, suffix in [(-5, '_prev'), (0, '')]]
frames.extend(series(name, 5, name + '_next') for name in SERIES[:2])
panel = pd.concat(frames, axis=1).dropna().reset_index()
panel['region'] = panel.code.map(regions)
panel = panel[panel.region.notna() & panel.year.between(1960, 2015) & (panel.year % 5 == 0)].copy()
for name in SERIES:
    panel[name + '_change'] = panel[name] - panel[name + '_prev']

predictions = []
for origin in ORIGINS:
    for region, test in panel[panel.year == origin].groupby('region'):
        train = panel[(panel.year + 5 <= origin) & (panel.region != region)]
        assert len(train) >= 30 and set(train.code).isdisjoint(test.code)
        for target, other in [('sec', 'fertility'), ('fertility', 'sec')]:
            frame = test[['code', 'year', 'region']].copy()
            frame['target'], frame['actual'] = target, test[target + '_next']
            frame['persistence'] = test[target]
            frame['drift'] = test[target] + test[target + '_change']
            for label, names in [('own', [target]), ('cross', [target, other]),
                                 ('health', [target, 'u5mr']), ('both', [target, 'u5mr', other])]:
                cols = [col for name in names for col in (name, name + '_change')]
                frame[label] = predict(train, test, cols, target)
            predictions.append(frame)

p = pd.concat(predictions, ignore_index=True)
assert not p.duplicated(['code', 'year', 'target']).any()
assert len(p) == 2 * panel.year.isin(ORIGINS).sum()
p.to_csv(OUT / 'forecast_predictions.csv', index=False)
models = ['persistence', 'drift', 'own', 'cross', 'health', 'both']
scores = []
for target, frame in p.groupby('target'):
    err = frame[models].subtract(frame.actual, axis=0)
    for region in ['All', *sorted(frame.region.unique())]:
        use = frame.index if region == 'All' else frame.index[frame.region == region]
        mse = err.loc[use].pow(2).groupby(frame.loc[use, 'code']).mean()
        mae = err.loc[use].abs().groupby(frame.loc[use, 'code']).mean()
        row = dict(target=target, region=region, countries=len(mse), periods=len(use))
        for model in models:
            row[model + '_rmse'] = np.sqrt(mse[model].mean())
            row[model + '_mae'] = mae[model].mean()
        row['countries_lower_cross_mse'] = (mse.cross < mse.own).sum()
        scores.append(row)
scores = pd.DataFrame(scores)
scores.to_csv(OUT / 'forecast_scores.csv', index=False)
print(scores[['target','region','countries','periods','own_rmse','cross_rmse','health_rmse','both_rmse']].round(4).to_string(index=False))
inputs = {f: hashlib.sha256((DATA / (f + '.json')).read_bytes()).hexdigest() for f in ['meta', *SERIES]}
(OUT / 'forecast_inputs.json').write_text(json.dumps(inputs, indent=2) + '\n')
