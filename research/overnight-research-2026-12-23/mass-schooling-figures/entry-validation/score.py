"""Compute the frozen headcount calls, proxy comparisons and separate timing diagnostic."""
from pathlib import Path

import pandas as pd

out = Path(__file__).resolve().parent
universe = pd.read_csv(out/'universe.csv').set_index('code')
cells = pd.read_csv(out/'attainment_cells.csv')
registers = pd.read_csv(out/'annual_registers.csv', keep_default_na=False)

def call(low, high):
    if low > 0:
        return 'rise'
    if high < 0:
        return 'fall'
    return 'open'

def verdict(prediction, change):
    if prediction == 'open':
        return 'abstention'
    if pd.isna(prediction):
        return 'missing cohort'
    if change == 0:
        return 'register tie'
    return 'agreement' if prediction == ('rise' if change > 0 else 'fall') else 'disagreement'

cohorts = []
for (code,year), g in cells.groupby(['code','year']):
    if len(g) != 12 or g.epop.isna().any() or g.epop.sum() <= 0:
        continue
    upper = g.loc[g.education.isin(['Upper Secondary','Post Secondary']), 'epop'].sum()
    lower = upper + g.loc[g.education.eq('Lower Secondary'),'epop'].sum()
    cohorts.append(dict(code=code,year=year,U=upper,L=lower,N=g.epop.sum()))
wide = pd.DataFrame(cohorts).pivot(index='code', columns='year',values=['U','L','N'])
wide.columns = [f'{v}{y}' for v,y in wide.columns]
wide = wide.dropna().copy()
wide['low'] = (wide.U2020 - wide.L2005 - .5).round(5)
wide['high'] = (wide.L2020 - wide.U2005 + .5).round(5)
slack = .02 * (wide.N2005 + wide.N2020)
wide['stress_low'] = (wide.low - slack).round(6)
wide['stress_high'] = (wide.high + slack).round(6)
for field,low,high in [('prediction','low','high'),('stress_prediction','stress_low','stress_high')]:
    wide[field] = [call(a,b) for a,b in zip(wide[low], wide[high])]
# Verify the full discovery sample against the archived endpoints before excluding it.
prior = pd.read_csv(out.parent/'entry-duration/entry_bounds.csv').query("age=='20--24' and start==2005 and end==2020").set_index('code')
assert set(wide.index[wide.index.isin(universe.index[universe.original_29])]) == set(prior.index)
for new,old in [('low','low_after_rounding'),('high','high_after_rounding'),('stress_low','low_thousands_2pp_stress'),('stress_high','high_thousands_2pp_stress')]:
    # Archived table stores six significant digits.
    import numpy as np
    assert np.allclose(wide.loc[prior.index,new], prior[old], rtol=.000006, atol=.000001)
card = universe.loc[~universe.original_29].join(wide)
card['main_proxy_status'] = 'no paired register years'
main, diagnostics = [], []
for code, g in registers.loc[registers.code.isin(card.index)].groupby('code'):
    name = card.at[code,'name']
    pred = card.at[code,'prediction']
    stress = card.at[code,'stress_prediction']
    g = g.set_index('year')
    pairs = [y for y in range(1998,2001) if y in g.index and y+15 in g.index]
    if pairs:
        early, late = g.loc[pairs], g.loc[[y+15 for y in pairs]]
        assert early.classification.eq('ISCED97').all() and late.classification.eq('ISCED11').all()
        diff = late['count'].mean() - early['count'].mean()
        result = verdict(pred, diff)
        main.append(dict(code=code,name=name,early_years=' '.join(map(str,early.index)),late_years=' '.join(map(str,late.index)),
                         pairs=len(pairs),early_mean=early['count'].mean(),late_mean=late['count'].mean(),change=diff,
                         early_flags='|'.join(early.flag),late_flags='|'.join(late.flag),definition='ISCED97 to ISCED11',
                         prediction=pred,result=result,stress_prediction=stress,stress_result=verdict(stress,diff)))
        card.at[code,'main_proxy_status'] = result
    for classification,h in g.loc[g.index>=2000].groupby('classification'):
        h = h.sort_index()
        start,end = h.index.min(),h.index.max()
        if end-start < 5:
            continue
        diff = h.at[end,'count'] - h.at[start,'count']
        diagnostics.append(dict(code=code,name=name,classification=classification,start=start,end=end,first=h.at[start,'count'],
                                last=h.at[end,'count'],change=diff,flags=' '.join(sorted(set(h.flag)-{''})),
                                prediction=pred,result=verdict(pred,diff),stress_prediction=stress,stress_result=verdict(stress,diff)))
card.to_csv(out/'systems.csv', float_format='%.9g')
pd.DataFrame(main).to_csv(out/'matched_registers.csv', index=False,float_format='%.9g')
pd.DataFrame(diagnostics).to_csv(out/'timing_diagnostic.csv', index=False)
