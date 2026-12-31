"""Tertiary workers in jobs classified by occupational skill, all ages."""
from exposure import *
raw=Path.home()/'overnight-research-local'/'massmech-ilo'
def read():
    data=pd.read_csv(raw/'EMP_TEMP_SEX_OCU_EDU_NB_A.csv.gz',low_memory=False)
    a=data[data.sex.eq('SEX_T')&data.ref_area.ne('USA')&data.classif1.isin(['OCU_SKILL_L34','OCU_SKILL_L1','OCU_SKILL_L2','OCU_SKILL_TOTAL','OCU_SKILL_X'])&data.classif2.isin(['EDU_AGGREGATE_TOTAL','EDU_AGGREGATE_ADV','EDU_AGGREGATE_INT'])&data.obs_status.isna()].copy()
    a['key']=a.classif1.str.split('_').str[-1]+'_'+a.classif2.str.split('_').str[-1]
    a=a.rename(columns={'ref_area':'code','time':'year'})
    a=a.pivot(index=keys,columns='key',values='obs_value').reset_index()
    a.to_csv(root/'occupation_counts.csv.gz',index=False,compression={'method':'gzip','mtime':0})
def sample():
    a=pd.read_csv(root/'occupation_counts.csv.gz').set_index(keys)
    a=a[(a.TOTAL_ADV>0)&(a.TOTAL_INT>0)&(a.TOTAL_TOTAL>0)]
    for k in ['ADV','INT','TOTAL']:
        a=a[a['L34_'+k].between(0,a['TOTAL_'+k])]
        a=a[a['X_'+k].fillna(0).le(.05*a['TOTAL_'+k])]
        a['high_'+k]=100*a['L34_'+k]/a['TOTAL_'+k]
        a['low_'+k]=100*a['L1_'+k]/a['TOTAL_'+k]
    a['graduate_share']=100*a.TOTAL_ADV/a.TOTAL_TOTAL
    a['high_gap']=a.high_ADV-a.high_INT
    a['high_count']=100*np.log(a.L34_ADV.where(a.L34_ADV>0))
    a['graduate_count']=100*np.log(a.TOTAL_ADV)
    a['high_all_count']=100*np.log(a.L34_TOTAL.where(a.L34_TOTAL>0))
    a['jobs']=100*np.log(a.TOTAL_TOTAL)
    a['high_non_grad']=100*(a.L34_TOTAL-a.L34_ADV)/(a.TOTAL_TOTAL-a.TOTAL_ADV).where(a.TOTAL_TOTAL>a.TOTAL_ADV)
    p=panel.set_index(['code','year'])[['region','income_group','gdp_log','tertiary_gross','upper_completion','adult_count']]
    a=a.join(p,on=['code','year'])
    a=a.join(pd.read_csv(root.parent/'youth-graduates'/'degree.csv').set_index(['code','year'])[['degree_rate']],on=['code','year'])
    a=a.join(inputs().set_index(keys)[['u_a_20','u_i_20','u_t_20','u_t_25']])
    a['age_gap']=a.u_t_20-a.u_t_25
    a['degree_gap']=a.u_a_20-a.u_i_20
    a['high_per_adult']=a.high_count-100*np.log(a.adult_count)
    return a.reset_index()

def main():
    if '--rebuild' in sys.argv:read()
    a=sample()
    rows=[]
    for h in [3,5]:
        d=windows(a,h)
        for signal in ['graduate_share','graduate_count','degree_rate','tertiary_gross']:
            for outcome in ['high_ADV','high_INT','high_gap','high_count','high_all_count','high_non_grad','high_per_adult','low_ADV','degree_gap','age_gap']:
                for when in ['same','later']:
                    x=d.copy()
                    x['predictor']=(x['m_'+signal]-x[signal])/10
                    x['response']=x['m_'+outcome]-x[outcome] if when=='same' else x['f_'+outcome]-x['m_'+outcome]
                    x['growth']=x.m_gdp_log-x.gdp_log
                    x['job_growth']=x.m_jobs-x.jobs
                    controls=[signal,outcome,'gdp_log','growth','jobs','job_growth']
                    for scope,z in [('all',x),('LMIC',x[x.income_group.ne('High income countries')]),('prior',x),('pre2020',x[x.year+(h if when=='same' else 2*h)<2020])]:
                        if scope!='all' and outcome not in ['high_ADV','high_gap','high_count','high_all_count']:continue
                        terms=controls.copy()
                        if scope=='prior':
                            z=z.copy()
                            z['prior']=z[outcome]-z['p_'+outcome]
                            terms+=['prior']
                        z=z.dropna(subset=['predictor','response','region']+terms)
                        z=z.groupby(['code','year'],as_index=False).first()
                        z=z[z.groupby('code').code.transform('size')>=2]
                        if z.empty:continue
                        r=fit(z,terms)
                        if r:rows.append(dict(h=h,scope=scope,signal=signal,outcome=outcome,when=when,**r))
    r=pd.DataFrame(rows)
    for _,v in r.groupby(['h','scope']):
        r.loc[v.index,'holm']=adjust(v.copy()).holm
    r.to_csv(root/'occupation.csv',index=False,float_format='%.8g')
    print(r.query("scope=='all' and h==3 and when=='same' and outcome in ['high_ADV','high_INT','high_gap','high_count','high_all_count']").round(3).to_string(index=False))
    print(a[a.code.eq('CHN')][['year','graduate_share','high_ADV']].tail())
if __name__=='__main__':main()
