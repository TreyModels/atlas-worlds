from pathlib import Path
import pandas as pd,zipfile,io,hashlib
import numpy as np
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('..')
path=Path(sys.argv[2]) if len(sys.argv)>2 else root/'council-dec30/first-round/aid_sources/sources/efw.zip'
assert hashlib.sha256(path.read_bytes()).hexdigest()=='19176a7c67a441fa8b1500dbfcd6c96fce48f8da70186101cfc3bed15928e93c'
cols=['iso3','year','b_total_expend','b_educ','b_wages_educ','b_basic_wages_educ','b_capex_educ','b_wages_prim_educ','b_wages_sec_educ','b_wages_prim_sec_educ','b_wages_tert_educ','b_prim_educ','b_sec_educ','b_health','b_wages_health','b_capex_health','deflator_wdi','gdp_current_lcu_wdi','gdp_constant_lcu_wdi','b_subnat_spend_educ']
with zipfile.ZipFile(path) as z:
 d=pd.read_stata(io.BytesIO(z.read('EFW2024_1021/efwdatabase_full.dta')),columns=cols,convert_categoricals=False).rename(columns={'iso3':'code'})
d=d[d.year.between(2009,2022)].copy()
d.year=d.year.astype(int)
assert not d.duplicated(['code','year']).any()
p=pd.read_csv(root/'council-dec30/growth/input.csv')
x=d.merge(p[['code','year']],on=['code','year'],validate='1:1')
a=pd.read_csv(root/'did-fifteen/national.csv.gz')
a=a[['code','year','gdp_pc','population','tax_share','primary_teachers','lower_teachers','upper_teachers','primary_pupils','lower_pupils','upper_pupils','primary_age','lower_age','upper_age']]
x=x.merge(a,on=['code','year'],how='left',validate='1:1').sort_values(['code','year'])
assert len(x)==524
print(x.groupby('year').size())
print(x.count().to_string())
print(x.groupby('code').b_wages_educ.count().gt(0).sum())
for k in ['b_wages_educ','b_basic_wages_educ','b_capex_educ','b_wages_prim_educ','b_wages_sec_educ','b_wages_health']:
 print(k,'positive',x[k].gt(0).sum(),'zero',x[k].eq(0).sum(),'systems',x[x[k].gt(0)].code.nunique())
print('valid nested wages',(x.b_wages_educ.between(0,x.b_educ)).sum(),'health wages',x.b_wages_health.between(0,x.b_health).sum())
print('year availability',x.groupby('year')[['b_wages_educ','b_wages_health','tax_share']].count())
x.to_csv('annual.csv',index=False)
