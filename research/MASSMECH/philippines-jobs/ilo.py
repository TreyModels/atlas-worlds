"""Extract the national tables from the archived ILOSTAT annual files. No microdata."""
import gzip,csv,sys
from pathlib import Path
import numpy as np,pandas as pd
root=Path(sys.argv[1]) if len(sys.argv)>1 else None
tab=Path('ilo_ph.csv')
if root:
    records=[];audit=[]
    series=['EAR_EHRA_SEX_EDU_NB_A','EAR_EMTA_SEX_EDU_NB_A']
    for code in ['EMP_TEMP','EES_TEES']:
        for cl in ['','AGE_','OCU_']:series.append(code+'_SEX_'+cl+'EDU_NB_A')
    files=[root/(x+'.csv.gz') for x in series]+sorted(root.glob('*IFL*EDU*.csv.gz'))
    for file in files:
        with gzip.open(file,'rt') as f:
            head=next(f)
            sub=[line for line in f if 'PHL,' in line]
            strings=[x for x in csv.DictReader([head]+sub) if x['ref_area']=='PHL']
            audit.append([file.name,len(strings)])
            if file.name.split('.')[0] not in series:continue
            for x in strings:
                edu=x.get('classif2',x['classif1'])
                if x['sex']=='SEX_T' and x['source']=='BA:629' and edu in ['EDU_ISCED11_2','EDU_ISCED11_3']:
                    records.append([x['indicator'],x['time'],x['obs_status'],x['classif1'] if 'classif2' in x else 'all',edu[-1],x['obs_value']])
    pd.DataFrame(records,columns=['indicator','year','status','group','level','value']).to_csv(tab,index=False)
    pd.DataFrame(audit,columns=['file','Philippines_rows']).to_csv('coverage.csv',index=False)
df=pd.read_csv(tab,dtype={'level':str}).fillna({'status':''})
y=df[df.year.between(2022,2024)&df.status.eq('')].copy()
def data(var,g='all'):
    return y[(y.indicator==var)&(y.group==g)].pivot(index='year',columns='level',values='value').reindex(index=[2022,2023,2024],columns=['2','3'])
res=[]
def output(metric,p):
    for yr,z in p.iterrows():
        a,b=z['2'],z['3']
        res.append([metric,yr,a,b,b-a,100*(b/a-1)])
for var in ['EAR_EHRA','EAR_EMTA']:output(var,data(var+'_SEX_EDU_NB'))
for name,lvl,g in [('all','','all'),('15-24','AGE_','AGE_10YRBANDS_Y15-24'),('25-34','AGE_','AGE_10YRBANDS_Y25-34')]:
    k='_SEX_'+lvl+'EDU_NB'
    ees=data('EES_TEES'+k,g)
    total=data('EMP_TEMP'+k,g)
    assert not (ees>total).any().any()
    output('employees_per_100_employed_'+name,100*ees/total)
pd.DataFrame(res,columns=['series','year','lower','upper','gap','pct_relative']).to_csv('ilo_comparisons.csv',index=False,float_format='%.5f')
names=['Managers','Professionals','Technicians and associates','Clerical support','Services and sales','Skilled agricultural','Craft and trades','Plant and machine operators','Elementary']
emp=pd.concat([data('EES_TEES_SEX_OCU_EDU_NB','OCU_ISCO08_'+str(i)).assign(occupation=n) for i,n in enumerate(names,1)]).reset_index()
emp['upper_pct_of_two']=100*emp['3']/(emp['2']+emp['3'])
emp.rename(columns={'2':'lower_thousands','3':'upper_thousands'}).to_csv('occupations.csv',index=False,float_format='%.5f')
a=emp.pivot(index='occupation',columns='year',values='upper_pct_of_two').dropna()
r=emp[(emp.year==2022)&emp.occupation.isin(a.index)].set_index('occupation')
wt=(r['2']+r['3'])/(r['2']+r['3']).sum()
summary=a.copy()
summary['fixed_2022_weight']=wt
summary['delta_pp']=summary[2024]-summary[2022]
summary.loc['Weighted 2022 mix']=(summary.mul(wt,axis=0)).sum()
summary.loc['Weighted 2022 mix','fixed_2022_weight']=1
summary.to_csv('occupation_mix.csv',float_format='%.5f')
# Follow-up: How much did the employee share change within occupational groups,
# allowing for upper-secondary schooling becoming more common among workers?
# Same occupation and year; the comparison population includes the employees.
allwork=pd.concat([data('EMP_TEMP_SEX_OCU_EDU_NB','OCU_ISCO08_'+str(i)).assign(occupation=n) for i,n in enumerate(names,1)]).reset_index()
pool=emp.merge(allwork,on=['occupation','year'],suffixes=('_employee','_all'),validate='one_to_one')
pool=pool[pool.occupation.isin(a.index)].dropna().copy()
pool['upper_pct_all']=100*pool['3_all']/(pool['2_all']+pool['3_all'])
pool['upper_employee_rate']=100*pool['3_employee']/pool['3_all']
pool['lower_employee_rate']=100*pool['2_employee']/pool['2_all']
assert max(pool['upper_employee_rate'].max(),pool['lower_employee_rate'].max())<100.001
pool['employee_gap']=pool.upper_employee_rate-pool.lower_employee_rate
pool['wt']=pool.occupation.map(wt)
assert np.allclose(pool.groupby('year').wt.sum().to_numpy(),1)
pool.to_csv('matched_occupations.csv',float_format='%.7g',index=False)
columns=['upper_pct_of_two','upper_pct_all','upper_employee_rate','lower_employee_rate','employee_gap']
summary=pool[columns].mul(pool.wt,axis=0).groupby(pool.year).sum()
summary.to_csv('weighted_shares.csv',float_format='%.7g')
# Compare like-for-like denominators before and after reweighting.
z=[]
for year,block in pool.groupby('year'):
    e=block[['2_employee','3_employee']].values
    a=block[['2_all','3_all']].values
    rates=e/a
    for mix,r in [('actual_mix',e.sum(0)/a.sum(0)),('common_all_workers',np.average(rates,axis=0,weights=a.sum(1))),('fixed_2022_employees',np.average(rates,axis=0,weights=block.wt))]:
        z.append([year,mix,100*r[0],100*r[1],100*(r[1]-r[0])])
pd.DataFrame(z,columns=['year','mix','lower_pct','upper_pct','gap_pp']).to_csv('composition.csv',index=False,float_format='%.5f')
