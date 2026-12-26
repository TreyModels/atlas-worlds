"""Reconstruct secondary GER and attribute observed changes to its two components."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
ARCHIVE = Path.home() / 'overnight-research-local/astra-inputs/OPRI-202602.zip'
PAIRS = OUT.parent / 'astra-review/bundle/pairs_school_year.csv'
COLUMNS = {'20082': 'pupils', 'SAP.2T3': 'population', 'GER.2T3': 'ger',
           '999975': 'entry_age', 'THDUR.2T3': 'duration', '20182': 'teachers'}
with ZipFile(ARCHIVE) as archive, archive.open('OPRI_DATA_NATIONAL.csv') as data:
    chunks = pd.read_csv(data, chunksize=150000, dtype={'INDICATOR_ID': str, 'MAGNITUDE': str, 'QUALIFIER': str})
    series = pd.concat([x[x.INDICATOR_ID.isin(COLUMNS)] for x in chunks])
series['name'] = series.INDICATOR_ID.map(COLUMNS)
index = ['COUNTRY_ID', 'YEAR']
panel = series.pivot(index=index, columns='name', values='VALUE')
flags = series.assign(flag=(series.MAGNITUDE.fillna('') + '/' + series.QUALIFIER.fillna('')))
panel = panel.join(flags.pivot(index=index, columns='name', values='flag').add_suffix('_flag'))
panel.index.names = ['code', 'year']
prior = panel.reset_index()
later = prior.copy()
later.year -= 5
w = prior.merge(later, on=['code','year'], suffixes=('_0','_1'), validate='one_to_one')
w = w[w.year.between(1990,2015) & (w.year % 5 == 0)].copy()
for i in [0,1]:
    ratio = 100 * w[f'pupils_{i}'] / w[f'population_{i}']
    w[f'closure_{i}'] = ratio - w[f'ger_{i}']
w['usable'] = ((w[['closure_0','closure_1']].abs() <= 0.25).all(axis=1) &
               (w[['pupils_0','pupils_1','population_0','population_1']] > 0).all(axis=1))
w['same_definition'] = (w.entry_age_0 == w.entry_age_1) & (w.duration_0 == w.duration_1)
w['pupil_growth_pct'] = 100*(w.pupils_1 / w.pupils_0 - 1)
w['population_growth_pct'] = 100*(w.population_1 / w.population_0 - 1)
w['teacher_growth_pct'] = 100*(w.teachers_1 / w.teachers_0 - 1)
w['ger_change'] = w.ger_1 - w.ger_0
w['pupil_points'] = 50*(w.pupils_1-w.pupils_0)*(1/w.population_0 + 1/w.population_1)
w['population_points'] = 50*(w.pupils_0+w.pupils_1)*(1/w.population_1 - 1/w.population_0)
check = w[w.usable]
assert np.allclose(check.pupil_points + check.population_points,
                   check.ger_change + check.closure_1 - check.closure_0)
pairs = pd.read_csv(PAIRS)
records = []
for role in ['rise','stall']:
    columns = ['code','year','sec_base','sec_change']
    side = pairs[[f'{role}_{v}' for v in columns]].copy()
    side.columns = columns
    side['pair_id'] = pairs.index + 1
    side['role'] = role
    records.append(side)
matched = pd.concat(records).merge(w, on=['code','year'], how='left', validate='one_to_one')
matched.to_csv(OUT / 'paired_headcounts.csv', index=False)
broad = w[w.year.isin([2000,2005,2010,2015]) & w.ger_0.between(30,70,inclusive='left') & w.usable].copy()
broad['role'] = np.select([broad.ger_change >= 10, broad.ger_change <= 2], ['rise','stall'], default='intermediate')
broad.to_csv(OUT / 'all_headcounts.csv', index=False)
for name, data in [('matched',matched[matched.usable.eq(True)]), ('broader',broad)]:
    for role, g in data.groupby('role'):
        print(name, role, len(g), g.code.nunique(), 'positive pupils', (g.pupil_growth_pct > 0).sum(),
              'medians', g[['pupil_growth_pct','population_growth_pct','pupil_points','population_points','ger_change']].median().round(2).to_dict(),
              'stable definition', g.same_definition.sum())
print(matched[['code','year','role','usable','same_definition','sec_change','ger_change','pupil_growth_pct','population_growth_pct','teacher_growth_pct']].round(2).to_string(index=False))
(OUT / 'headcount_inputs.json').write_text(json.dumps({str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (ARCHIVE,PAIRS)},indent=2) + '\n')
