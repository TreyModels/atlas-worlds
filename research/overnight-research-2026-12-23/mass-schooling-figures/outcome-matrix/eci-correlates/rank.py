"""Compare ECI with the substantive covariates in the project's economic panel."""
from pathlib import Path
import numpy as np
import pandas as pd
root=Path.home()/'massification_package/massification-2026-11-20/09_relations/data'
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
eci_path=root.parent/'raw/eci_growth_proj_rankings.csv'
d=pd.read_csv(eci_path).query('in_rankings == True').rename(columns={'country_iso3_code':'iso3'})
set_codes=set(d.iso3)
indicators=dict(gdppc_kd2015='NY.GDP.PCAP.KD',wage_salaried_share='SL.EMP.WORK.ZS',vulnerable_share='SL.EMP.VULN.ZS',literacy_youth='SE.ADT.1524.LT.ZS',urban_share='SP.URB.TOTL.IN.ZS',population='SP.POP.TOTL',fertility='SP.DYN.TFRT.IN',ger_tertiary='SE.TER.ENRR',ger_secondary='SE.SEC.ENRR',completion_lower_secondary='SE.SEC.CMPT.LO.ZS',spend_gdp='SE.XPD.TOTL.GD.ZS',manufacturing='NV.IND.MANF.ZS',resource_rents='NY.GDP.TOTL.RT.ZS',high_tech_export_share='TX.VAL.TECH.MF.ZS')
cache=Path.home()/'overnight-research-local/eci-correlates'
cache.mkdir(exist_ok=True)
def load(pair):
    col,code=pair
    path=cache/(code+'.json')
    if not path.exists():
        url=f'https://api.worldbank.org/v2/country/all/indicator/{code}?date=1995:2024&format=json&per_page=20000'
        subprocess.run(['curl','-fsSL','--retry','2','--max-time','50',url,'-o',str(path)],check=True)
    meta,records=json.loads(path.read_bytes())
    assert meta['pages']==1
    return pd.DataFrame([(r['countryiso3code'],int(r['date']),r['value']) for r in records if r['value'] is not None and r['countryiso3code'] in set_codes],columns=['iso3','year',col])
with ThreadPoolExecutor(max_workers=6) as pool:
    for table in pool.map(load,indicators.items()):d=d.merge(table,on=['iso3','year'],how='left',validate='one_to_one')
d['log_gdp_per_person']=np.log(d.gdppc_kd2015.where(d.gdppc_kd2015>0))
d['log_population']=np.log(d.population.where(d.population>0))
keys=['log_gdp_per_person','wage_salaried_share','vulnerable_share','literacy_youth','urban_share','log_population','fertility','ger_tertiary','ger_secondary','completion_lower_secondary','spend_gdp','manufacturing','resource_rents','high_tech_export_share']
rows=[]
def calc(label,key,x,y,n):
    if len(x)>=10 and np.std(x)>0 and np.std(y)>0:
        rows.append(dict(comparison=label,variable=key,systems=n,observations=len(x),r=np.corrcoef(x,y)[0,1]))
for key in keys:
    a=d[['iso3','year','eci_sitc',key]].dropna()
    for year in [2010,2015,2019]:
        b=a[a.year==year]
        calc(str(year),key,b.eci_sitc,b[key],len(b))
    b=a[a.year%5==0].merge(a.assign(year=a.year+5),on=['iso3','year'],suffixes=('','_past'))
    for col in [key,'eci_sitc']:b[col]-=b[col+'_past']
    # Remove common shocks at each endpoint; equal weight per eligible country-period.
    for col in [key,'eci_sitc']:b[col]-=b.groupby('year')[col].transform('mean')
    calc('five-year changes',key,b.eci_sitc,b[key],b.iso3.nunique())
pd.DataFrame(rows).to_csv('ranks.csv',index=False)
