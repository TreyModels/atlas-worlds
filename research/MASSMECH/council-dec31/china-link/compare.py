"""A provincial timing check using published school and recruitment counts."""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

root = Path(__file__).resolve().parent
markets = ['junior_possible', 'junior_no_degree', 'tax_junior_possible', 'bachelor_possible']
periods = [(2020, 2021), (2021, 2024), (2024, 2026), (2019, 2021), (2020, 2024)]
controls = ['start_share', 'start_intensity', 'graduates_growth']


def panel():
    school = pd.read_csv(root.parent/'china-provinces/panel.csv').query("province!='总计'")
    a, b = [school[school.year.eq(y)].set_index('province') for y in [2021, 2024]]
    d = pd.DataFrame(dict(start_share=100*a.share, start_intensity=100*a.intensity,
                          graduates_growth=100*(b.junior_graduates/a.junior_graduates-1),
                          graduates=a.junior_graduates, shift=100*(b.share-a.share),
                          intensity=100*(b.intensity-a.intensity),
                          ordinary_per_graduate=100*(b.ordinary_ratio-a.ordinary_ratio)))
    h = pd.read_csv(root.parent/'china-hiring/provincial.csv')
    h = h[h.province_name.ne('Unknown')].set_index(['year','province_name'])
    for y in range(2020, 2027):
        assert set(h.loc[y].index) == set(d.index)
    for col in markets:
        denomin = 'tax_openings' if col.startswith('tax_') else 'openings'
        for start, end in periods:
            rates = 100 * h[col]/h[denomin].where(h[denomin].gt(0))
            d[f'{col}_{start}_{end}'] = rates.loc[start] - rates.loc[end]
            d[f'{col}_count_{start}_{end}'] = h.loc[start, col] - h.loc[end, col]
        d[col+'_baseline'] = rates.loc[2020]
    trend=pd.read_csv(root.parent/'china-earlier/trend.csv').set_index('province')
    d['above_earlier']=trend.observed_above_anchor
    assert d.above_earlier.notna().all()
    return d


def fit(p, field, outcome, weights=False):
    X = sm.add_constant(p[controls+[field]], has_constant='add')
    w = p.graduates if weights else np.ones(len(p))
    return sm.WLS(p[outcome], X, weights=w).fit(cov_type='HC3', use_t=True)


def predict(p, field, outcome):
    # Refit all coefficients on each training set, including the baseline model.
    e0, e1, coefficients = [], [], []
    for idx in p.index:
        train = p.drop(idx)
        x = sm.add_constant(train[controls], has_constant='add')
        base = sm.OLS(train[outcome], x).fit()
        if np.linalg.matrix_rank(train[['start_share','start_intensity','graduates_growth', field]].assign(one=1)) < 5:
            e1.append(np.nan)
            continue
        full = fit(train, field, outcome)
        test = sm.add_constant(p.loc[[idx], controls+[field]], has_constant='add')
        e0.append(float(p.at[idx,outcome] - base.predict(test[base.model.exog_names]).iloc[0]))
        e1.append(float(p.at[idx,outcome] - full.predict(test).iloc[0]))
        coefficients.append(full.params[field])
    return dict(rmse_baseline=np.sqrt(np.mean(np.square(e0))),rmse_fitted=np.sqrt(np.mean(np.square(e1))),
                min_drop_one=min(coefficients),max_drop_one=max(coefficients),unsupported_folds=int(np.isnan(e1).sum()))


def test(d, col, start, end, outcome):
    field = f'{col}_{start}_{end}'
    p = d.dropna(subset=[field, outcome])
    fit1 = fit(p, field, outcome)
    values = p[field]
    low, high = fit1.conf_int().loc[field]
    within = p.loc[values.abs().sort_values().index[:-2]]
    if within[field].nunique() < 2:
        trimmed = np.nan
    else:
        trimmed = fit(within, field, outcome).params[field]
    summary = dict(period=f'{start}-{end}',exposure=col,outcome=outcome,n=len(p),
                   lost=(values>0).sum(),gained=(values<0).sum(),unchanged=(values==0).sum(),
                   median_loss=values.median(),minimum=values.min(),maximum=values.max(),
                   loss_count=(p[f'{col}_count_{start}_{end}']>0).sum(),
                   slope=fit1.params[field],low=low,high=high,p=fit1.pvalues[field],
                   spearman=values.corr(p[outcome], method='spearman'),
                   weighted=fit(p, field, outcome, True).params[field],
                   without_two_largest=trimmed)
    return {**summary, **predict(p, field, outcome)}


def main():
    d = panel()
    d.round(6).to_csv(root/'province_changes.csv')
    focus = [test(d,m,*periods[0],'shift') for m in markets]
    main = pd.DataFrame(focus)
    main['holm'] = multipletests(main.p, method='holm')[1]
    main.round(5).to_csv(root/'primary.csv', index=False)
    other = [test(d,m,*period,o) for m in markets for period in periods
             for o in ['shift','intensity','ordinary_per_graduate','above_earlier'] if (period,o)!=(periods[0],'shift')]
    pd.DataFrame(other).round(5).to_csv(root/'checks.csv',index=False)
    print(main.round(3).to_string(index=False))
    print('Change in ordinary share when loss was positive vs all others')
    for col in markets:
        print(col, d.groupby(d[col+'_2020_2021'].gt(0))['shift'].mean().round(2).to_dict())


if __name__=='__main__':
    main()
