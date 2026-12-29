"""Independent reconstruction of the accounting components, starting with all EFW observations."""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from statistics import mean,median
from collections import defaultdict
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parents[1]
with ZipFile(root/'first-round/aid_sources/sources/efw.zip') as z:
    d=pd.read_stata(BytesIO(z.read('EFW2024_1021/efwdatabase_full.dta')),convert_categoricals=False)
codes=set(pd.read_csv(root/'first-round/accounts/national.csv').code)-{'STP'}
fields='iso3 year b_total_expend b_total_expend_foreign b_educ b_educ_foreign deflator_wdi gdp_current_lcu_wdi'.split()
a=defaultdict(dict)
for c,y,b,f,e,g,p,i in d[fields].itertuples(index=False,name=None):
    if c in codes and e>0 and b>0 and 0<=g<=e and 0<=f<=b and 0<p and i>0 and e<=b*1.000001 and g<=f*1.000001 and e-g<=(b-f)*1.000001:
        a[c][int(y)]=b/i,e/p,g/p,b/p,f/p
for typ,j in [('education',1),('government',3)]:
    changes=defaultdict(list)
    for c,history in a.items():
        for t in range(2009,2020):
            if not set(range(t,t+4)).issubset(history):continue
            if any(not .5<=history[y][0]/history[y-1][0]<=2 for y in range(t+1,t+4)):continue
            total=(history[t+3][j]/history[t][j]-1)*100
            foreign=(history[t+3][j+1]-history[t][j+1])/history[t][j]*100
            changes[c].append((total,foreign))
    comp=[mean(mean(z[l] for z in m) for m in changes.values()) for l in (0,1)]
    row=pd.read_csv(root/'growth/results/components.csv').query("sector==@typ and price=='wdi' and sample=='primary' and group=='complete'").iloc[0]
    np.testing.assert_allclose(comp,[row.total,row.foreign])
    print(typ,'all',len(changes),sum(map(len,changes.values())),comp)
    for threshold in (1,5,10):
        y=[[100*f/t for t,f in seq if t>=threshold] for seq in changes.values()]
        med=[median(x) for x in y if x]
        row=pd.read_csv(root/'growth/results/growth_shares.csv').query("sector==@typ and price=='wdi' and sample=='primary' and threshold==@threshold and minimum==1").iloc[0]
        vals=[len(med),sum(map(len,y)),median(med),sum(r<0 for g in y for r in g),sum(r>100 for g in y for r in g)]
        np.testing.assert_allclose(vals,[row.systems,row.windows,row.median_pct,row.negative,row.over100])
        print(typ,threshold,vals)
