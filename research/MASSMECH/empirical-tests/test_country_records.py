"""Eleven sign tests locked in rule-country-checks.md."""
from scipy.stats import binomtest
import numpy as np
import pandas as pd
from lead_inputs import here, root

study = root/'research/overnight-research-2026-12-23'
matrix = study/'mass-schooling-figures/overnight-matrices'
cases = []

def disjoint(frame, first, second, year):
    used = set()
    keep = []
    for index, row in frame.sort_values([year,first,second]).iterrows():
        countries = {row[first],row[second]}
        if not countries.intersection(used):
            used.update(countries)
            keep.append(index)
    return frame.loc[keep]

def save(label, country, value, partner='', year=None):
    cases.append(pd.DataFrame(dict(test=label, country=country, partner=partner,
                                   year=year, contrast=value)))

wealth = pd.read_csv(study/'wealth-definition-audit-dec26/systems.csv')
assert wealth.code.is_unique
for group in ('all','grade_status','grade_age_status'):
    w = wealth if group=='all' else wealth[wealth[group]=='stable']
    save('wealth '+group,w.code,w.contrast)

pairs = pd.read_csv(matrix/'luna-service-reach/pairs.csv.gz')
for stage, group in pairs.query('service=="electricity" and spec=="primary_match"').groupby('stage'):
    field = 'change_'+stage
    p = disjoint(group.dropna(subset=[field]), 'high','low','year')
    save('electricity '+stage,p.high,p[field],p.low,p.year)

for stage, group in pd.read_csv(matrix/'budget_timing_pairs.csv').groupby('stage'):
    p = disjoint(group.dropna(subset=['after_minus_during']), 'higher','comparison','base')
    save('budget '+stage,p.higher,p.after_minus_during,p.comparison,p.base)

data = pd.concat(cases,ignore_index=True)
data.to_csv(here/'country_record_cases.csv',index=False)
results = []
for label, group in data.groupby('test'):
    delta = group.contrast
    n = int(delta.ne(0).sum())
    hits = int(delta.gt(0).sum())
    results.append(dict(test=label, units=len(group),positive=hits,ties=len(group)-n,
                        median=delta.median(),p=binomtest(hits,n).pvalue if n else 1.))
scores = pd.DataFrame(results).sort_values('p')
assert len(scores)==11
scores['holm'] = (scores.p * np.arange(11,0,-1)).cummax().clip(upper=1.)
scores.to_csv(here/'country_record_scores.csv',index=False)
