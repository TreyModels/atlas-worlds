import sys
from pathlib import Path
import zipfile,io,hashlib
import pandas as pd
import numpy as np
root=Path(sys.argv[1]); source=Path(sys.argv[2])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='19176a7c67a441fa8b1500dbfcd6c96fce48f8da70186101cfc3bed15928e93c'
d=pd.read_csv('../smoothing/annual.csv')
w=pd.read_csv('../smoothing/windows.csv')
x=pd.read_csv(root/'did-fifteen/national.csv.gz')
g=pd.read_csv(root/'council-dec31/alignment/grade-series.csv.gz').rename(columns={'country':'code'})
g=g[['code','year','primary_grade1_loss','lower_general_grade1_loss']]
f=pd.read_csv(root/'did-economy/structure.csv')
for stage in ['primary','lower','upper']:
    y=f.loc[f.stage.eq(stage),['code','year','duration','entry']]
    x=x.merge(y.rename(columns={'duration':stage+'_duration','entry':stage+'_entry'}),on=['code','year'],how='left',validate='1:1')
a=d.merge(x.drop(columns=['population','gdp_pc','tax_share']),on=['code','year'],how='left',validate='1:1')
a=a.merge(g,on=['code','year'],how='left',validate='1:1')
keys=['b_prim_educ','b_sec_educ','b_prim_sec_educ','b_wages_prim_educ','b_wages_sec_educ','b_wages_prim_sec_educ','b_wages_tert_educ','b_tert_educ','b_goods_services_educ','b_goods_services_health']
with zipfile.ZipFile(source) as z:
    y=pd.read_stata(io.BytesIO(z.read('EFW2024_1021/efwdatabase_full.dta')),columns=['iso3','year']+keys,convert_categoricals=False)
y=y.loc[y.year.notna()].rename(columns={'iso3':'code'})
a=a.merge(y,on=['code','year'],how='left',validate='1:1')
a.to_csv('annual.csv',index=False)
idx=a.set_index(['code','year'])
def at(col,j):
    return idx[col].reindex(pd.MultiIndex.from_arrays([w.code,w.year+j])).to_numpy()
def power(z):
    return (len(z),z.code.nunique(),z.cut.sum(),z.loc[z.cut,'code'].nunique(),z.state.eq('stable').sum(),z.loc[z.state.eq('stable'),'code'].nunique())
for stage in ['primary','secondary','both','lower','upper','all']:
    keep=np.ones(len(w),dtype=bool)
    stages={'secondary':['lower','upper'],'all':['primary','lower','upper'],'both':['primary','lower','upper']}.get(stage,[stage])
    q={'primary':'prim','secondary':'sec','both':'prim_sec','all':''}.get(stage,'sec')
    q=q+'_' if q else ''
    for j in [-1,0]:
        e=at('b_'+q+'educ',j);p=at('b_wages_'+q+'educ',j)
        keep&=(p>0)&(e>p)&(e<=at('b_educ',j))&(p<=at('b_wages_educ',j))
        for group in stages:
            t=at(group+'_teachers',j);c=at(group+'_pupils',j)
            keep&=np.isfinite(t)&np.isfinite(c)&np.isfinite(at(group+'_age',j))
            keep&=np.logical_and(np.exp((c-t)/100)>=3,np.exp((c-t)/100)<=100)
            for key in ['entry','duration']:
                k=group+'_'+key
                keep&=at(k,j)==at(k,-1)
    print(stage,'baseline',power(w[keep]),'prior',power(w[keep&w.prior]),'five',power(w[keep&w.five]))
    if stage=='primary':
        for k in ['primary_grade1_loss','lower_general_grade1_loss','primary_survey']:
            print(k,power(w[keep&np.isfinite(at(k,0))&np.isfinite(at(k,-1))]))
for stock in ['b_capex_educ','b_capex_health','b_goods_services_educ','b_goods_services_health']:
    sec=stock.split('_')[-1]
    print(stock,power(w[(at(stock,0)>0)&(at(stock,-1)>0)&(at(stock,0)+at('b_wages_'+sec,0)<=at('b_'+sec,0))&(at(stock,-1)+at('b_wages_'+sec,-1)<=at('b_'+sec,-1))]))
for n in [1,2,3]:
    a1=np.ones(len(w),dtype=bool)
    for j in range(-n,1):
        for sec in ['educ','health']:
            cap=at('b_capex_'+sec,j)
            a1&=(cap>0)&((cap+at('b_wages_'+sec,j))<=at('b_'+sec,j))
        a1&=at('valid',j)==True
        if j>-n:a1&=abs(np.log(at('budget_gdp',j)/at('budget_gdp',j-1)))<np.log(2)
    print('years',n,'capex eligible',len(w[a1]),w.loc[a1,'code'].nunique(),'cuts',sum(a1&(at('budget',0)-at('budget',-n)<-5)))
    print('all valid',sum(w.five if n==3 else w.prior if n==2 else np.ones(len(w),dtype=bool)))
