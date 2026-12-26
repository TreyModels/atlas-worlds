"""Compare population definitions on one sample and count expansions above demographic growth."""
from pathlib import Path
import numpy as np
import pandas as pd
from youth_response import regress

root = Path(__file__).resolve().parent
panel = pd.read_csv(root / 'youth_panel.csv.gz')
fits = []
counts = []
for level, stage in panel.groupby('level'):
    stage = stage.set_index(['code', 'year']).sort_index()
    stage['fixed'] = stage.children if level in ['primary', 'lower'] else stage.youth
    for col in ['fixed', 'age', 'roll', 'population']:
        stage[col] = np.log(stage[col].where(stage[col] > 0))
    def at(offset):
        a = stage.reset_index()
        a.year -= offset
        return a.set_index(['code', 'year']).add_suffix(str(offset))
    a = pd.concat([at(-5), at(0), at(5)], axis=1).reset_index()
    a = a[a.year.mod(5).eq(0)].copy()
    a['y'] = 100 * (a.roll5 - a.roll0)
    a['past_roll'] = 100 * (a.roll0 - a['roll-5'])
    for k in ['age', 'fixed']:
        a[k+'_gain'] = (a[k+'0'] - a[k+'-5']) / np.log(1.1)
    base = ['roll-5', 'age-5', 'fixed-5']
    common = a.dropna(subset=['age_gain', 'fixed_gain', 'past_roll', 'y', *base]).copy()
    for driver in ['age', 'fixed']:
        for prior in [False, True]:
            common['x'] = common[driver+'_gain']
            r = regress(common, base + (['past_roll'] if prior else []))
            fits.append(dict(level=level, population=driver, prior=prior, **r))
    # Endpoints of the stage have equal reported duration, where the series exists.
    b = stage.xs(2000,level='year').add_suffix('_start').join(stage.xs(2019,level='year').add_suffix('_end'))
    b = b.dropna(subset=['roll_start','roll_end','age_start','age_end'])
    if level != 'tertiary':
        b = b[b.duration_start.eq(b.duration_end)]
    for code, row in b.iterrows():
        p0, p1, a0, a1 = np.exp(row[['roll_start','roll_end','age_start','age_end']].astype(float))
        counts.append(dict(code=code,region=row.region_start,level=level,age_change=a1-a0,pupil_change=p1-p0,
                           pupils_above_constant_ratio=p1-p0*a1/a0,
                           gross_ratio_change_pp=100*(p1/a1-p0/a0)))
pd.DataFrame(fits).to_csv(root/'youth_age_comparison.csv',index=False,float_format='%.9g')
pd.DataFrame(counts).to_csv(root/'youth_count_changes.csv',index=False,float_format='%.10g')

hist = pd.read_csv(root.parent / 'global-history-dec26/historical_cells.csv')
records = []
for (stage,code), g in hist.dropna(subset=['enrolment']).groupby(['stage','code']):
    g = g.sort_values('year')
    reached = g[g.enrolment.ge(50)]
    if reached.empty or g.iloc[0].enrolment >= 50:
        continue
    r = reached.iloc[0]
    records.append(dict(stage=stage,code=code,last_below=g[g.year.lt(r.year)].year.max(),
                        first_at_or_above=r.year,named_at_crossing=r.named))
pd.DataFrame(records).to_csv(root/'youth_historical_crossings.csv',index=False)
