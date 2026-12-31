from econ import *
from pair import compare
# Compare like with like on the common set of four groups. A positive job count alone
# can follow working-age population growth, so also report jobs per working-age adult.
rows=[]
def steady(h,school,rule,scope):
    z,at=windows(h)
    z['arm']=group(at,'gdp_pc',school,rule)
    z['start']=at(school,0)
    z['gdp']=at('gdp_pc',0)
    z['school_gain']=at(school,1)-at(school,0)
    z['gdp_gain']=at('gdp_pc',1)-at('gdp_pc',0)
    z['school_before']=at(school,0)-at(school,-1)
    z['gdp_before']=at('gdp_pc',0)-at('gdp_pc',-1)
    z['school_after']=at(school,2)-at(school,1)
    z['gdp_after']=at('gdp_pc',2)-at('gdp_pc',1)
    z['working_age']=at('working_age_log',0)
    z['jobs0']=at('jobs_log',0)
    z['wage0']=at('wage_share',0)
    z['farm0']=at('farm_share',0)
    z['urban0']=at('urban_share',0)
    z['pop0']=at('population',0)
    ys=['employment_growth','wage_growth','nonfarm_growth','farm_growth','urban_share','farm_share','wage_share','employment_rate','working_age_log','wage_rate','nonfarm_rate','farm_rate','net_job_rate','productivity','gdp_pc','population','total_gdp_log']
    for k in ys:
        for idx,key in enumerate(['prior','during','after']):
            z[k+'_'+key]=at(k,idx)-at(k,idx-1)
    z=z[support(at,school)].dropna(subset=['arm','school_before','gdp_before','school_after','gdp_after']+[k+'_'+name for k in ys for name in ['prior','during','after']])
    if scope=='LMIC':z=z[z.lmic]
    if scope=='low':z=z[z.low]
    if scope=='middle':z=z[z['class'].str.contains('middle',na=False)]
    z=z[z.groupby('year').arm.transform('nunique')==4].copy()
    if z.empty:return None
    z['arm']=z.arm.astype(int)
    z['n']=z.groupby(['year','arm']).code.transform('size')
    z['m']=z.groupby('year').n.transform('min')
    z['weight']=z.m/z.n
    z['weight']/=z.groupby('arm').weight.transform('sum')
    z['stage']=school
    z['horizon']=h
    z['scope']=scope
    z['rule']=rule
    z['group']=z.arm.map(dict(enumerate(names)))
    z['working_age_gain']=z.working_age_log_after
    z['job_gain']=z.employment_growth_after
    z['job_rate_gain']=z.employment_rate_after
    z['workforce_absorption']=z.job_gain-z.working_age_gain
    z['both_continue']=((z.school_after>0)&(z.gdp_after>0)).astype(int)*100
    z['jobs_continue']=(z.job_gain>0).astype(int)*100
    z['wage_continue']=(z.wage_growth_after>0).astype(int)*100
    z['nonfarm_continue']=(z.nonfarm_growth_after>0).astype(int)*100
    z['school_continue']=(z.school_after>0).astype(int)*100
    z['farm_share_down']=(z.farm_share_after<0).astype(int)*100
    z['farm_jobs_down']=(z.farm_growth_after<0).astype(int)*100
    z['farm_share_down_count_up']=((z.farm_share_after<0)&(z.farm_growth_after>0)).astype(int)*100
    z['employment_rate_up']=(z.employment_rate_after>0).astype(int)*100
    z['urban_continue']=(z.urban_share_after>0).astype(int)*100
    z['wage_share_up']=(z.wage_share_after>0).astype(int)*100
    z['wage_jobs_up_share_flat']=((z.wage_growth_after>0)&(z.wage_share_after<=0)).astype(int)*100
    z['real_job_net_per_1000']=1000*(np.exp(z.job_gain/100)-1)
    z['net_job_growth_pp']=100*(np.exp(z.job_gain/100)-1)
    z['net_wage_growth_pp']=100*(np.exp(z.wage_growth_after/100)-1)
    z['income_start_ppp']=np.exp(z.gdp/100)
    z['population_start']=np.exp(z.pop0/100)
    z['net_jobs_in_thousands']=np.exp(z.jobs0/100)*(np.exp((z.employment_growth_during+z.employment_growth_after)/100)-np.exp(z.employment_growth_during/100))
    assert np.allclose(z.workforce_absorption,100*np.log((at('employment_rate',2)/at('employment_rate',1))[z.index]))
    return z
frames=[]
for h in [3,5]:
    for school in ['primary_completion','lower_completion','upper_completion','tertiary_gross','primary_gross','lower_gross','upper_gross','all_completion','secondary_completion']:
        for scope in ['all','LMIC','low','middle']:
            for rule in ['base','strict','any']:
                z=steady(h,school,rule,scope)
                if z is not None:frames.append(z)
x=pd.concat(frames,ignore_index=True)
cols=['start','income_start_ppp','wage0','farm0','urban0','school_gain','gdp_gain','school_before','gdp_before','school_after','gdp_after','job_gain','working_age_gain','workforce_absorption','job_rate_gain','both_continue','jobs_continue','school_continue','nonfarm_continue','wage_continue','farm_share_down','farm_jobs_down','farm_share_down_count_up','wage_share_up','wage_jobs_up_share_flat','employment_rate_up','urban_continue','net_job_growth_pp','net_wage_growth_pp']+[k+'_'+name for k in ['employment_growth','wage_growth','nonfarm_growth','farm_growth','urban_share','farm_share','wage_share','employment_rate','working_age_log','wage_rate','nonfarm_rate','farm_rate','net_job_rate','productivity','gdp_pc','population','total_gdp_log'] for name in ['prior','during','after']]
group=['horizon','stage','scope','rule','group']
y=x[cols].multiply(x.weight,axis=0).groupby([x[k] for k in group]).sum()
y['countries']=x.groupby(group).code.nunique()
y['periods']=x.groupby(group).size()
y['weight_sum']=x.groupby(group).weight.sum()
assert np.allclose(y.weight_sum,1)
y.to_csv('groups.csv')
x[x.scope.eq('all')&x.rule.eq('base')].to_csv('histories.csv.gz',index=False)
# Interactions in growth, translating the four-group table into a single set of exposure comparisons.
recs=[]
for key,v in x.groupby(group[:-1]):
    if v.groupby('group').code.nunique().min()<5:continue
    for k in ['employment_growth','wage_growth','nonfarm_growth','farm_growth','urban_share','farm_share','wage_share','employment_rate','working_age_log','wage_rate','nonfarm_rate','farm_rate','net_job_rate','productivity']:
        z=v[['code','year','region','arm']].copy()
        for t in ['prior','during','after']:z[t]=v[k+'_'+t]
        meta=dict(horizon=key[0],school=key[1],sample=key[2],rule=key[3],outcome=k,unit=unit(k),economy='gdp_pc',lead_sample=False)
        recs+=fit(z,meta)
df=corrected(pd.DataFrame(recs))
df.to_csv('common.csv.gz',index=False)
print('common',len(df),df.change_p.count(),sum(df.change_holm<.05))
print(y.reset_index().query("stage=='upper_completion' and horizon==3 and scope=='all' and rule=='base'")[['group','periods','countries','start','income_start_ppp','wage0','farm0','urban0','job_gain','working_age_gain','job_rate_gain','jobs_continue','school_continue','farm_share_down_count_up']].round(2).to_string(index=False))
