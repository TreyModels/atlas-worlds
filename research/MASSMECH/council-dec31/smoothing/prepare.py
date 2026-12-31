from pathlib import Path
import hashlib
import io
import sys
import zipfile
import pandas as pd
import numpy as np

root=Path(sys.argv[1])
source=Path(sys.argv[2])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='19176a7c67a441fa8b1500dbfcd6c96fce48f8da70186101cfc3bed15928e93c'
cols=['iso3','year','b_total_expend','b_educ','b_health','b_wages_educ','b_wages_health','b_basic_wages_educ','b_basic_wages_health','b_capex_educ','b_capex_health','b_educ_foreign','b_total_expend_foreign','b_health_foreign','b_subnat_spend_educ','b_subnat_spend_health','GGX_NGDP','NGDP_D','totpop','deflator_wdi','gdp_current_lcu_wdi','gdp_constant_lcu_wdi']
with zipfile.ZipFile(source) as f:
    d=pd.read_stata(io.BytesIO(f.read('EFW2024_1021/efwdatabase_full.dta')),columns=cols,convert_categoricals=False).rename(columns={'iso3':'code'})
d=d.loc[d.year.notna()].copy()
d.year=d.year.astype(int)
d=d.loc[(d.code!='STP') & d.b_total_expend.gt(0)].copy()
a=pd.read_csv(root/'did-fifteen/national.csv.gz')[['code','year','population','tax_share','gdp_pc']]
d=d.merge(a,on=['code','year'],how='left',validate='1:1').sort_values(['code','year'])
n=pd.read_csv(root/'council-dec30/growth/input.csv')[['code','year']]
d=d.merge(n.assign(strict=1),on=['code','year'],how='left',validate='1:1')
d['strict']=d.strict.fillna(0)
d['budget_gdp']=d.b_total_expend/d.gdp_current_lcu_wdi
d['budget']=100*np.log(d.b_total_expend)-100*np.log(d.deflator_wdi)-d.population
d['tax']=100*np.log(d.tax_share.where(d.tax_share>0)/100)+d.gdp_pc
d['general']=100*np.log(d.GGX_NGDP.where(d.GGX_NGDP>0)/100)+d.gdp_pc
d['valid']=d.b_educ.gt(0)&d.b_health.gt(0)&((d.b_educ+d.b_health)<d.b_total_expend)&d.b_wages_educ.gt(0)&d.b_wages_health.gt(0)&(d.b_wages_educ<d.b_educ)&(d.b_wages_health<d.b_health)&d.budget.notna()&d.budget_gdp.gt(0)
d['valid_e']=d.b_educ.gt(0)&(d.b_educ<d.b_total_expend)&d.b_wages_educ.gt(0)&(d.b_wages_educ<d.b_educ)&d.budget.notna()&d.budget_gdp.gt(0)
print('Total annual records and systems',len(d),d.code.nunique())
d.to_csv('annual.csv',index=False)
x=d.set_index(['code','year'])
def shift(k,j):
    return x[k].reindex(pd.MultiIndex.from_arrays([d.code,d.year+j])).to_numpy()
for k in ['budget','tax','general']:
    d[k+'_change']=d[k]-shift(k,-1)
d['screen']=abs(np.log(d.budget_gdp/shift('budget_gdp',-1)))<np.log(2)
for scope in ['valid','valid_e']:
    for years in [2,3,4,5]:
        ok=np.ones(len(d),dtype=bool)
        for j in range(1-years,1):
            ok&=shift(scope,j)==True
        z=d.loc[ok&d.screen]
        tax=z.tax_change.lt(-5)
        spending=z.budget_change.lt(-5)
        stable=z.budget_change.abs().le(2)
        print(scope,years,'all, tax, budget, both, tax+stable, tax+growth, general+tax:',len(z),tax.sum(),spending.sum(),(tax&spending).sum(),(tax&stable).sum(),(tax&z.budget_change.gt(2)).sum(),(tax&z.general_change.lt(-5)).sum())
        if years==2:
            print('both systems',z.loc[tax&spending,'code'].nunique(),'budget only with missing tax',(spending&z.tax_change.isna()).sum())
            print('strict overlap both',(tax&spending&z.strict.eq(1)).sum())
            print('both countries',z.loc[tax&spending,'code'].value_counts().to_dict())
            print('unmatched tax declines',(tax&~z.budget_change.notna()).sum())
