from pathlib import Path
import pandas as pd,numpy as np,json
R=Path('/Users/treymenefee/code/atlas-wt-massmech-dec30/research/MASSMECH')
raw=Path.home()/'overnight-research-local/massmech-ilo'
panel=pd.read_csv(R/'matrix-dec31/panel.csv.gz').rename(columns={'country':'code'}).set_index(['code','year']).sort_index()
ids=panel.index.get_level_values(0).unique()
keys=['code','year','source']
def ilo(name,sex='SEX_T'):
    d=pd.read_csv(raw/(name+'_A.csv.gz'),low_memory=False)
    d=d[(d.sex==sex)&d.ref_area.isin(ids)&d.time.between(1998,2024)&d.obs_value.ge(0)]
    if 'obs_status' in d:d=d[d.obs_status.isna()]
    return d.rename(columns={'time':'year','ref_area':'code'})
def series(name,classes):
    d=ilo(name)
    d=d[d.classif1.isin(classes)]
    return d.pivot(index=keys,columns='classif1',values='obs_value').rename(columns=classes)
def log(p):return 100*np.log(p.where(p>0))
sector={'ECO_SECTOR_TOTAL':'jobs','ECO_SECTOR_AGR':'farm_jobs','ECO_SECTOR_NAG':'nonfarm_jobs','ECO_SECTOR_IND':'industry_jobs','ECO_SECTOR_SER':'service_jobs','ECO_AGGREGATE_MAN':'manufacturing_jobs','ECO_ISIC4_O':'public_admin_jobs','ECO_ISIC4_P':'education_jobs'}
status={'STE_AGGREGATE_EES':'employees','STE_AGGREGATE_SLF':'self_employed','STE_ICSE93_2':'employers','STE_ICSE93_3':'own_account','STE_ICSE93_5':'family_workers'}
age={'AGE_YTHADULT_YGE15':'employment_rate','AGE_YTHADULT_Y15-24':'youth_employment_rate','AGE_YTHADULT_YGE25':'adult_employment_rate'}
skill={'OCU_SKILL_L34':'high_skill_jobs','OCU_SKILL_L1':'low_skill_jobs','OCU_SKILL_L2':'middle_skill_jobs'}
x=pd.concat([series('EMP_2EMP_SEX_ECO_NB',sector),series('EMP_2EMP_SEX_STE_NB',status),series('EMP_2EMP_SEX_OCU_NB',skill),series('EMP_2WAP_SEX_AGE_RT',age),series('UNE_2EAP_SEX_AGE_RT',{'AGE_YTHADULT_YGE15':'unemployment','AGE_YTHADULT_Y15-24':'youth_unemployment'}),series('EMP_2EMP_SEX_AGE_NB',{'AGE_YTHADULT_Y15-24':'youth_jobs','AGE_YTHADULT_YGE25':'adult_jobs'})],axis=1)
x=x.reset_index()
assert not x.duplicated(['code','year']).any()
x=x.set_index(['code','year'])
for k in list(sector.values())[1:]+list(status.values())+list(skill.values())+['youth_jobs','adult_jobs']:
    x[k+'_share']=100*x[k]/x.jobs
x['jobs_per_resident']=log(x.jobs)-panel.population
for k in list(sector.values())+list(status.values())+list(skill.values())+['youth_jobs','adult_jobs']:
    x[k+'_log']=log(x[k])
x['jobs_thousands']=x.jobs
x['employees_thousands']=x.employees
x['farm_thousands']=x.farm_jobs
x['nonfarm_thousands']=x.nonfarm_jobs
x['net_jobs_per_1000']=1000000*x.jobs/np.exp(panel.population/100)
x['wage_jobs_per_1000']=1000000*x.employees/np.exp(panel.population/100)
x['farm_jobs_per_1000']=1000000*x.farm_jobs/np.exp(panel.population/100)
x['nonfarm_jobs_per_1000']=1000000*x.nonfarm_jobs/np.exp(panel.population/100)
x['urban_population_log']=panel.population+log(panel.urban/100)
x['rural_population_log']=panel.population+log(1-panel.urban/100)
x['total_gdp_log']=panel.gdp_pc+panel.population
x['urban_jobs_proxy']=log(x.nonfarm_jobs)-x.urban_population_log
x['nonfarm_per_resident']=log(x.nonfarm_jobs)-panel.population
x['employee_per_resident']=log(x.employees)-panel.population
x['working_age_log']=log(x.jobs/(x.employment_rate/100))
x['nonfarm_per_working_age']=log(x.nonfarm_jobs)-x.working_age_log
x['wage_per_working_age']=log(x.employees)-x.working_age_log
x['farm_per_working_age']=log(x.farm_jobs)-x.working_age_log
x['labour_productivity_log']=x.total_gdp_log-log(x.jobs)
x['gdp_pc_per_worker_gap']=x.labour_productivity_log-panel.gdp_pc
x['production_tax_pc_log']=panel.gdp_pc+log(panel.tax_share/100)
x['jobs_per_1000_working_age']=10*x.employment_rate
x['wage_jobs_per_1000_working_age']=x.employees_share*x.employment_rate/10
x['farm_jobs_per_1000_working_age']=x.farm_jobs_share*x.employment_rate/10
x['nonfarm_jobs_per_1000_working_age']=x.nonfarm_jobs_share*x.employment_rate/10
x['labour_force_rate']=x.employment_rate/(1-x.unemployment/100)
x['source_model']=x.source
x=x.drop(columns=['source'])
x=panel.join(x)
x['log_urban_share']=log(x.urban)


x['wage_jobs_est_log']=log(x.jobs*x.wage_emp/100)
x['wage_jobs_est_per_1000']=x.net_jobs_per_1000*x.wage_emp/100
x['wage_jobs_est_per_working_age']=x.employment_rate*x.wage_emp/10


x['nonfarm_share']=100-x.farm_jobs_share











x['primary_age_share']=x.primary_age-x.population







x['log_farm_share']=log(x.farm_jobs_share)
# Direct formal worker counts come from the same survey as the denominator.
def direct(k):
    return ilo(k).set_index(keys).obs_value
obs=series('EMP_TEMP_SEX_ECO_NB',{'ECO_SECTOR_TOTAL':'observed_jobs','ECO_SECTOR_AGR':'observed_farm','ECO_SECTOR_NAG':'observed_nonfarm'})
obs=obs.join(series('EMP_TEMP_SEX_STE_NB',{'STE_AGGREGATE_EES':'observed_employees'}),how='outer')
obs=obs.join(series('EMP_TEMP_SEX_AGE_NB',{'AGE_YTHADULT_YGE15':'observed_adult'}),how='outer')
obs['informal']=direct('EMP_NIFL_SEX_NB')
obs['informal_rate']=direct('EMP_NIFL_SEX_RT')
obs['formal_jobs']=obs.observed_adult-obs.informal
valid=(obs.formal_jobs>0)&np.isclose(100*obs.informal/obs.observed_adult,obs.informal_rate,atol=.1)
obs['formal_jobs']=obs.formal_jobs.where(valid)
obs['formal_share']=(100-obs.informal_rate).where(valid)
obs['formal_jobs_log']=log(obs.formal_jobs)
obs['observed_jobs_log']=log(obs.observed_jobs)
obs['observed_farm_log']=log(obs.observed_farm)
obs['observed_employees_log']=log(obs.observed_employees)
obs['observed_nonfarm_log']=log(obs.observed_nonfarm)
obs['observed_farm_share']=100*obs.observed_farm/obs.observed_jobs
obs['observed_employees_share']=100*obs.observed_employees/obs.observed_jobs
cpi=json.loads((raw/'cpi.json').read_text())[1]
cpi=pd.Series({(i['countryiso3code'],int(i['date'])):i['value'] for i in cpi if i['value'] and i['value']>0})
for k,ind in [('real_monthly_pay','EAR_EMTA_SEX_NB'),('real_hourly_pay','EAR_EHRA_SEX_NB')]:
    pay=direct(ind)
    obs[k]=log(pay)-log(cpi.reindex(pay.index.droplevel('source'))).values
obs=obs.reset_index()
obs=obs[obs.source.str.startswith(('BA:','BB:','BX:'))]
obs.to_csv('observed.csv.gz',index=False)
x.reset_index().to_csv('econ.csv.gz',index=False)
pd.read_csv(R/'matrix-dec31/income.csv').to_csv('income.csv',index=False)
pd.read_csv(R/'matrix-dec31/structure.csv').to_csv('structure.csv',index=False)
print(x[['jobs','employees','farm_jobs','gdp_pc','upper_completion','upper_gross','workforce' if 'workforce' in x else 'working_age_log']].count())
print(obs[['formal_jobs','real_monthly_pay','real_hourly_pay','observed_jobs','observed_employees']].count())
print('jobs coverage',x.jobs.notna().groupby(level=0).sum().value_counts().to_dict())
