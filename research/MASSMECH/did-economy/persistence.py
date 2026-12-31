from econ import *
from pair import compare
from scipy.stats import t as student
m=[]
cases=[]
jobs=['employment_growth','wage_growth','nonfarm_growth','farm_growth','wage_share','employment_rate','urban_share','farm_share','productivity','gdp_pc']
for h in [3,5]:
    a,at=windows(h)
    for s in ['primary_completion','lower_completion','upper_completion','tertiary_gross','primary_gross','lower_gross','upper_gross']:
        z=a.copy()
        z['arm']=group(at,'gdp_pc',s,'base')
        z['school_gain']=at(s,1)-at(s,0)
        z['school_prior']=at(s,0)-at(s,-1)
        z['school_after']=at(s,2)-at(s,1)
        z['income0']=at('gdp_pc',0)
        z['school0']=at(s,0)
        z['gdp_gain']=at('gdp_pc',1)-at('gdp_pc',0)
        z['gdp_after']=at('gdp_pc',2)-at('gdp_pc',1)
        for k in jobs:
            for j,period in enumerate(['prior','during','after']):
                z[k+'_'+period]=at(k,j)-at(k,j-1)
        z=z[support(at,s)].dropna(subset=['school_gain','school_prior','school_after','income0','gdp_gain','gdp_after','wage_growth_during','nonfarm_growth_during','employment_growth_during','wage_share_during','employment_rate_during'])
        z['stage']=s
        z['horizon']=h
        z['school_expansion']=z.arm.isin([1,3])
        z['school_growth']=z.school_after>0
        z['job_growth']=z.employment_growth_during>0
        z['wage_growth']=z.wage_growth_during>0
        z['nonfarm_growth']=z.nonfarm_growth_during>0
        z['income_growth']=z.gdp_gain>0
        z['no_new_jobs']=(~z.job_growth)&(~z.wage_growth)&(~z.nonfarm_growth)
        z['all_weak']=z.no_new_jobs&(~z.income_growth)
        z['weak_wage_and_nonfarm']=(~z.wage_growth)&(~z.nonfarm_growth)&(~z.income_growth)
        z['no_income_no_wages']=(~z.income_growth)&(~z.wage_growth)
        z['no_income_no_jobs']=(~z.income_growth)&(~z.job_growth)
        z['no_income_no_job_rate']=(~z.income_growth)&(z.employment_rate_during<=0)
        z['persistent_slump']=(~z.income_growth)&(z.gdp_after<=0)&(~z.wage_growth)&(z.wage_growth_after<=0)
        z['real_income_loss']=z.gdp_gain<0
        z['schools_growing_without_jobs']=z.school_expansion&z.no_new_jobs
        z['school_continues_without_jobs']=z.school_growth&z.school_expansion&z.no_new_jobs
        z['jobs_and_school']=z.job_growth&z.school_expansion
        z['wages_and_school']=z.wage_growth&z.school_expansion
        cases.append(z)
        for sample in ['all','LMIC']:
            f=z[z.lmic].copy() if sample=='LMIC' else z
            for cond in ['all','all_weak','no_new_jobs','no_income_no_wages','no_income_no_jobs','no_income_no_job_rate','weak_wage_and_nonfarm','persistent_slump','real_income_loss','income_growth']:
                a0=f if cond=='all' else f[f[cond]]
                for subs in ['all','expanding','initial below 80']:
                    b=a0 if subs=='all' else a0[a0.school_expansion] if subs=='expanding' else a0[a0.school0<80]
                    if not len(b):continue
                    g=b.groupby('code')
                    av=g[['school_prior','school_gain','school_after','gdp_gain','gdp_after','school_growth','school_expansion','income_growth','job_growth','wage_growth','nonfarm_growth']].mean().mean()
                    rec=dict(stage=s,horizon=h,sample=sample,condition=cond,subset=subs,periods=len(b),countries=b.code.nunique(),continued=int(b.school_growth.sum()),expanded=int(b.school_expansion.sum()),**av.to_dict())
                    m.append(rec)
out=pd.DataFrame(m)
out.to_csv('persistence.csv',index=False)
pd.concat(cases).to_csv('persistence_cases.csv.gz',index=False)
print(out.query("stage=='upper_completion' and horizon==3 and sample=='all' and subset=='expanding'")[['condition','periods','countries','continued','school_prior','school_gain','school_after','school_growth']].round(2).to_string(index=False))
print(out.query("stage=='upper_completion' and horizon==3 and sample=='LMIC' and subset=='expanding'")[['condition','periods','countries','continued','school_prior','school_gain','school_after','school_growth']].round(2).to_string(index=False))
