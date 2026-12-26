"""Post-freeze diagnostics: age-group size, and bounds on its share ever entering."""
from pathlib import Path

import pandas as pd

out = Path(__file__).resolve().parent
s = pd.read_csv(out/'systems.csv').dropna(subset=['prediction']).copy()
s['size_change'] = s.N2020 - s.N2005
s['size_direction'] = s.size_change.map(lambda v: 'rise' if v > 0 else 'fall' if v < 0 else 'flat')

def endpoint(numerator, total, n_cells, sign):
    num = (numerator + sign * .05 * n_cells).clip(lower=0)
    rest = (total - numerator - sign * .05 * (12-n_cells)).clip(lower=0)
    return 100 * num / (num + rest)

s['share_low_pp'] = endpoint(s.U2020,s.N2020,4,-1) - endpoint(s.L2005,s.N2005,6,1)
s['share_high_pp'] = endpoint(s.L2020,s.N2020,6,1) - endpoint(s.U2005,s.N2005,4,-1)
for suffix, slack in [('',0),('_stress',4)]:
    field = 'share_call'+suffix
    s[field] = 'open'
    s.loc[s.share_low_pp.gt(slack),field] = 'rise'
    s.loc[s.share_high_pp.lt(-slack),field] = 'fall'
s[['code','name','region','prediction','size_change','size_direction','share_low_pp','share_high_pp',
   'share_call','share_call_stress']].to_csv(out/'participation.csv',index=False,float_format='%.9g')
