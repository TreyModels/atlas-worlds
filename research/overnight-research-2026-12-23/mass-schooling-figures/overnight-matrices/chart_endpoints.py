"""Figure 1/Table A1: same systems with a named source at both endpoints."""
from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parent
d=pd.read_csv(root.parents[1]/'global-history-dec26/historical_cells.csv')
keys=['code','region','stage']
p=d.query('year==1950').merge(d.query('year==2010'),on=keys,validate='one_to_one',suffixes=('_early','_late'))
assert len(p)==333
rows=[]
for label,g in [('full',p),('named at both dates',p[p.named_early & p.named_late])]:
    for (region,stage),f in pd.concat([g,g.assign(region='World')]).groupby(['region','stage']):
        rows.append(dict(sample=label,region=region,stage=stage,systems=len(f),early=f.enrolment_early.median(),
                         late=f.enrolment_late.median(),median_system_change=(f.enrolment_late-f.enrolment_early).median(),
                         systems_rising=(f.enrolment_late>f.enrolment_early).sum()))
out=pd.DataFrame(rows)
out.to_csv(root/'chart_endpoints.csv',index=False)
print(out.query("region=='World'").to_string(index=False))
