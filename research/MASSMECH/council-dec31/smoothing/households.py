import sys
from pathlib import Path
import pandas as pd
import numpy as np
root=Path(sys.argv[1])
x=pd.read_csv(root/'spending-offsets/accounts/oecd_panel.csv').query('balanced and total_balanced').copy()
a=pd.read_csv(root/'did-fifteen/national.csv.gz')
a['tax']=100*np.log(a.tax_share/100)+a.gdp_pc
for k in ['start','end']:
    x=x.merge(a[['code','year','tax']].rename(columns={'year':k,'tax':'tax'+k}),on=['code',k],how='left',validate='m:1')
x['tax']=x.taxend-x.taxstart
x['group']=np.select([x.tax.lt(-5),x.tax.abs().le(2),x.tax.gt(2),x.tax.isna()],['fall','stable','growth','missing'],'mild')
rows=[]
for (stage,group),z in x.groupby(['stage','group']):
    cut=z.dg.lt(0)
    rows.append(dict(stage=stage,group=group,intervals=len(z),systems=z.code.nunique(),government_up=z.dg.gt(0).sum(),
         government_cut=cut.sum(),systems_cut=z.loc[cut,'code'].nunique(),household_up=z.dh.gt(0).sum(),
         household_up_cut=(cut & z.dh.gt(0)).sum(),replacement=(cut & z.dsub.ge(0)).sum(),
         total_up=z.totalgrowth.gt(0).sum()))
pd.DataFrame(rows).to_csv('households.csv',index=False)
x[['code','start','end','stage','group','tax','dg','dh','dsub','totalgrowth']].to_csv('household-windows.csv',index=False)
