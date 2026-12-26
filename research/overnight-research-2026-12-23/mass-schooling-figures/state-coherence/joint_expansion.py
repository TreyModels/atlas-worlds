"""Three-service co-expansion: year-specific marginal benchmark on identical windows."""
import importlib.util
from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parent
src=root.parents[1]/'infrastructure-trajectories/scan.py'
spec=importlib.util.spec_from_file_location('scan',src)
scan=importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)
archive=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data'
vaccination=Path.home()/'overnight-research-local/historical/expanded_matrix/owid/dtp.csv'
countries,data=scan.load(archive,vaccination)
rows=[]
for code in sorted(countries):
    for year in range(1990,2020,5):
        if all((code,t) in data[k] for k in scan.MEASURES for t in [year,year+5]):
            row=dict(code=code,year=year)
            for k in scan.SERVICES:
                row[k]=data[k][code,year+5]-data[k][code,year]
                row[k+'_base']=data[k][code,year]
            rows.append(row)
d=pd.DataFrame(rows)
assert len(d)==499 and d.code.nunique()==167
out=[]
for label,g in [('all',d),('each starts below 90',d[d[[k+'_base' for k in scan.SERVICES]].max(axis=1)<90])]:
    for cutoff in [0,5,10]:
        hits=g[list(scan.SERVICES)]>0 if cutoff==0 else g[list(scan.SERVICES)]>=cutoff
        expected=hits.groupby(g.year).transform('mean').prod(axis=1).sum()
        out.append(dict(sample=label,min_gain=cutoff,windows=len(g),systems=g.code.nunique(),
                        all_three=int(hits.all(axis=1).sum()),expected_if_independent=expected))
d.to_csv(root/'service_windows.csv',index=False)
r=pd.DataFrame(out);r.to_csv(root/'joint_expansion.csv',index=False);print(r.to_string(index=False))
