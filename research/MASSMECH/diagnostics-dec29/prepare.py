"""Optional refresh from the local vintages used by Table A3."""
from pathlib import Path
import os, sys
import numpy as np
import pandas as pd
fig = Path(os.environ.get('FIG', '../../overnight-research-2026-12-23/mass-schooling-figures'))
sys.path.insert(0,str(fig.resolve()))
from textbook_audit import STAGES, extract, wdi, TAX, WAGE
raw = Path.home()/'overnight-research-local'
school=extract(raw/'comparative-transitions-dec26/sdg202611.zip','SDG_DATA_NATIONAL.csv',STAGES)
g=pd.read_csv(next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))).dropna(subset=['Code'])
g=g.pivot(index='Code',columns='Year',values='GDP per capita')
g=np.log(g.where(g>0))
e=pd.read_csv(Path.home()/'massification_package/massification-2026-11-20/09_relations/raw/eci_growth_proj_rankings.csv').query('in_rankings==True')
w=wdi(raw,WAGE)
a=pd.read_csv(fig.parent/'cross-level-dec26/annual_panel.csv.gz').set_index(['code','year'])
staff=(a.lower_staff/a.lower_age).unstack()
def get(panel,dates,prefix):
    return panel.reindex(columns=dates).set_axis([prefix+str(i) for i in range(3)],axis=1)
def add(d,t):
    for k,p in [('income',g),('wages',w),('staff',staff)]:
        d[k]=p.reindex(columns=[t]).iloc[:,0]
    return d.rename_axis('code').reset_index()
rows=[]
for name,p in dict(GDP=g,ECI=e.pivot(index='country_iso3_code',columns='year',values='eci_sitc'),tax=wdi(raw,TAX),wage=w).items():
    for stage in STAGES:
        for t in range(2000,2015):
            years=[t-5,t,t+10]
            d=get(school[stage],years,'s').join(get(p,years,'e'),how='inner').dropna()
            rows.append(add(d,t-5).assign(year=t,key=name+'_'+stage,school=d.s0.to_numpy()))
for t in sorted(a.index.get_level_values(1).unique()):
    d=pd.DataFrame()
    for col,k in [('primary_final','s'),('lower_roll','e'),('primary_age','pa'),('lower_age','la')]:
        v=a[col].unstack()
        z=100*np.log(get(v.where(v>0),[t-3,t,t+3],k))
        if k in ['s','e']: d=pd.concat([d,z],axis=1)
        else:
            d[k+'pre']=z.iloc[:,1]-z.iloc[:,0]
            d[k+'post']=z.iloc[:,2]-z.iloc[:,1]
    d=d.dropna()
    d['school']=a.primary_completion.unstack().reindex(columns=[t-3]).iloc[:,0]
    rows.append(add(d,t-3).assign(year=t,key='pipeline'))
pd.concat(rows,ignore_index=True).dropna(subset=["s0"]).replace([np.inf,-np.inf],np.nan).to_csv('windows.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
