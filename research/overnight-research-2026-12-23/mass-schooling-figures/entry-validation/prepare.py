"""Convert the pinned WIC cells and Eurostat national entrant registers to compact inputs."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('work', type=Path, help='directory with extract.R outputs and iso.csv')
parser.add_argument('registers', type=Path, help='directory with old_entry.json and new_entry.json')
args = parser.parse_args()
iso = pd.read_csv(args.work/'iso.csv', keep_default_na=False)
iso = iso.rename(columns={'alpha-2':'iso2', 'alpha-3':'code', 'country-code':'country_code'})
# The crosswalk supplies no region for TWN. Classify it geographically for this display.
iso.loc[iso.code.eq('TWN'), ['region','sub-region']] = ['Asia','Eastern Asia']
universe = pd.read_csv(args.work/'universe.csv').merge(
    iso[['code','country_code','region','sub-region']], on='country_code', how='left', validate='one_to_one')
assert universe.code.notna().all()
previous = pd.read_csv(out.parent/'shrinking-cohorts/scorecard.csv')
assert previous.code.nunique() == 29
universe['original_29'] = universe.code.isin(previous.code)
outside = previous.loc[~previous.code.isin(universe.code), ['code','system']].rename(columns={'system':'name'})
outside['original_29'] = True
universe = pd.concat([universe, outside], ignore_index=True)
universe.sort_values('code').to_csv(out/'universe.csv', index=False)

df = pd.read_csv(args.work/'attainment.csv')
assert not df.duplicated(['country_code','year','sex','education']).any()
assert set(df.sex) == {'Male','Female'} and len(df.education.unique()) == 6
assert df.epop.dropna().ge(0).all()
df = df.merge(universe[['code','country_code']].dropna(), on='country_code', validate='many_to_one')
df[['code','year','sex','education','epop']].sort_values(['code','year','sex','education']).to_csv(
    out/'attainment_cells.csv', index=False)
codes = dict(zip(iso.iso2, iso.code))
codes.update(EL='GRC', UK='GBR')
rows = []
for vintage in ['old','new']:
    j = json.loads((args.registers/f'{vintage}_entry.json').read_text())
    axes = {}
    for axis in j['id']:
        axes[axis] = {i:k for k,i in j['dimension'][axis]['category']['index'].items()}
    for key, count in j['value'].items():
        cell = dict(zip(j['id'], np.unravel_index(int(key), j['size'])))
        geo = axes['geo'][cell['geo']]
        if geo not in codes:
            assert geo.startswith(('EU','BE_')), geo
            continue
        year = int(axes['time'][cell['time']])
        rows.append(dict(code=codes[geo], year=year, classification='ISCED97' if vintage=='old' else 'ISCED11',
                         count=count, flag=j.get('status',{}).get(key,'')))
reg = pd.DataFrame(rows).sort_values(['code','classification','year'])
assert not reg.duplicated(['code','year','classification']).any()
reg.to_csv(out/'annual_registers.csv', index=False)
