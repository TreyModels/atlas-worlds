"""WHEN test on real national CCDI case filings (2013-2025), plus frozen 2026/2027 forecasts.

Caveats (stated in RESULTS.md): national filings are mostly low-level cases, not the senior population the
rival theories are about; the denominator is unknown; 13 annual points cannot identify much; the 2020-25
outcomes were already known when this code was written, so the holdout is retrospective, not prospective.

Model: log(cases_t) - log(ramp_t) = a + b'x_t, OLS; held-out log RMSE.
  flat     constant
  tor      trend + succession year        (rising temperature, pre-Congress bumps)
  bus      land-receipt drop from peak, lagged one year (rent contraction -> delivery failure -> intervention)
  stalin   front-loaded consolidation term exp(-(t-2013)/5)
"""
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
import json
from pathlib import Path
import numpy as np
import pandas as pd
from model import LAND, ramp, succession

HERE = Path(__file__).resolve().parent
V7 = HERE.parent / 'D_chatgpt_v7_identification' / 'data'


def load():
    c = pd.concat([pd.read_csv(V7 / 'train_cases.csv'), pd.read_csv(V7 / 'holdout_cases.csv')])
    c = c[['year', 'value']].rename(columns={'value': 'cases'}).astype({'year': int})
    return c.sort_values('year').reset_index(drop=True)


def feats(years):
    d = pd.DataFrame({'year': years})
    d['trend'] = d.year - 2013
    d['succ'] = d.year.map(succession)
    d['land_drop'] = [(max(LAND[t] for t in range(2008, y)) - LAND[y - 1]) / max(LAND[t] for t in range(2008, y)) for y in d.year]
    d['consol'] = np.exp(-(d.year - 2013) / 5)
    d['off'] = np.log(d.year.map(ramp))
    return d


COLS = {'flat': [], 'tor': ['trend', 'succ'], 'bus': ['land_drop'], 'stalin': ['consol']}


def fit_predict(train, test, cols):
    X = np.column_stack([np.ones(len(train))] + [train[c] for c in cols])
    b, *_ = np.linalg.lstsq(X, np.log(train.cases) - train.off, rcond=None)
    Xt = np.column_stack([np.ones(len(test))] + [test[c] for c in cols])
    return np.exp(Xt @ b + test.off), b


def main():
    c = load(); f = feats(list(range(2013, 2028)))
    d = f.merge(c, on='year', how='left')
    out = {'label': 'Retrospective: 2020-25 outcomes were known when this was written.', 'splits': {}}
    for train_end in (2019, 2021):
        tr = d[d.year <= train_end]; te = d[(d.year > train_end) & d.cases.notna()]
        res = {}
        for m, cols in COLS.items():
            pred, b = fit_predict(tr, te, cols)
            res[m] = dict(log_rmse=float(np.sqrt(np.mean((np.log(pred) - np.log(te.cases)) ** 2))),
                          pred=[round(x) for x in pred], coef=[round(x, 3) for x in b])
        res['actual'] = te.cases.astype(int).tolist(); res['years'] = te.year.tolist()
        out['splits'][f'train_2013_{train_end}'] = res
    # frozen forecasts from all data through 2025
    tr = d[d.cases.notna()]; fut = d[d.year.isin([2026, 2027])]
    out['forecast_2026_2027'] = {m: [round(x) for x in fit_predict(tr, fut, cols)[0]] for m, cols in COLS.items()}
    out['note_2026'] = 'CCDI Jan-Sep 2026 already reports ~800,000 cases filed (data/monitoring_2026.csv); not a clean test.'
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results' / 'real_aggregate.json').write_text(json.dumps(out, indent=1))
    for k, res in out['splits'].items():
        print(k, 'actual', res['actual'])
        for m in COLS:
            print(f'  {m:7s} logRMSE {res[m]["log_rmse"]:.3f}  pred {res[m]["pred"]}')
    print('forecast 2026, 2027:', out['forecast_2026_2027'])


if __name__ == '__main__':
    main()
