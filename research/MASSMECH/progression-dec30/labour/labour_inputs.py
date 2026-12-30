from pathlib import Path
import pandas as pd
import numpy as np
import json,hashlib
home=Path.home()
cache=home/'overnight-research-local/massmech-ilo'
wide=home/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv'
assert hashlib.sha256(wide.read_bytes()).hexdigest()=='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
income=pd.read_csv(wide,encoding='latin1',usecols=['iso_code','income_group']).drop_duplicates().dropna()
assert not income.iso_code.duplicated().any()
income=income[income.income_group.isin(['Low income countries','Lower middle income countries','Upper middle income countries'])]
print('income',income.income_group.value_counts())
cpi=json.loads((cache/'cpi.json').read_text())[1]
cpi=pd.DataFrame([(r['countryiso3code'],int(r['date']),r['value']) for r in cpi if r['value'] and r['value']>0],columns=['iso','year','cpi'])
inputs={'pop':'POP_XWAP_SEX_EDU_NB','emp':'EMP_DWAP_SEX_EDU_RT','pay':'EAR_EMTA_SEX_EDU_NB','employee':'EES_TEES_SEX_EDU_NB','hourly':'EAR_EHRA_SEX_EDU_NB'}
keys=['iso','source','year']
def read(k,f):
    path=cache/(f+'_A.csv.gz')
    d=pd.read_csv(path,low_memory=False).rename(columns={'ref_area':'iso','time':'year'})
    d=d[(d.sex=='SEX_T')&d.iso.isin(income.iso_code)&d.classif1.str.startswith('EDU_ISCED11_')].copy()
    d['level']=d.classif1.str.split('_').str[-1]
    d=d[d.obs_value.notna()&~d.obs_status.isin(['U','B','M','I','P'])]
    d['notes']=d[['note_source','note_indicator','note_classif']].fillna('').agg('|'.join,axis=1)
    assert not d.duplicated(keys+['level']).any()
    values=d.pivot(index=keys,columns='level',values='obs_value').add_prefix(k+'_')
    notes=d.pivot(index=keys,columns='level',values='notes').add_prefix(k+'note_')
    print(k,len(values),values.index.get_level_values('iso').nunique(),values.columns.tolist())
    return values.join(notes)
p=read('pop',inputs['pop'])
for k,f in list(inputs.items())[1:]:p=p.join(read(k,f))
p=p.reset_index().merge(income.rename(columns={'iso_code':'iso'}),on='iso').merge(cpi,on=['iso','year'],how='left')
p=p[p.pop_TOTAL>0].copy()
for l in ['1','2','3','4','5','6','7','8']:
    p['real_'+l]=np.log(p['pay_'+l].where(p['pay_'+l]>0)/p.cpi)
    p['realhour_'+l]=np.log(p['hourly_'+l].where(p['hourly_'+l]>0)/p.cpi)
    p['paid_'+l]=100*p['employee_'+l]/p['pop_'+l]
p['known']=p.pop_TOTAL-p.pop_9.fillna(0)
p['unknown']=p.pop_9.fillna(0)/p.pop_TOTAL
for l in [1,2,3]:
    p['spread'+str(l)]=100*(1-p[[f'pop_{i}' for i in range(1,l+1)]+['pop_X','pop_0']].fillna({'pop_X':0,'pop_0':0}).sum(axis=1,min_count=l+2)/p.known)
    p['spread'+str(l)]=p['spread'+str(l)].where(p['spread'+str(l)].between(0,100)&((p.unknown<.1)&p[[f'pop_{i}' for i in range(1,l+1)]].notna().all(axis=1)))
print(p.groupby('income_group').iso.nunique())
for l in [1,2,3]:
    print(l,p[['spread'+str(l),'emp_'+str(l),'real_'+str(l),'paid_'+str(l)]].count())
print(p.groupby('iso').size().sort_values(ascending=False).head(12))
p['coverage_error']=(p.filter(regex=r'^pop_(?:[0-9]|X)$').sum(axis=1)-p.pop_TOTAL).abs()/p.pop_TOTAL
for l in [1,2,3]:
    p['spread'+str(l)]=p['spread'+str(l)].where(p.coverage_error<.005)
print(p.groupby('income_group').agg(n=('iso','nunique'),a=('spread1','count'),b=('spread2','count'),c=('spread3','count')))
p.to_csv('labour_panel.csv',index=False)
