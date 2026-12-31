"""Compare all-age secondary and graduate access, keeping ISCED 3 separate."""
from direction import *
def main():
    x=pd.read_csv(root.parent/'neural'/'panel.csv.gz')
    x=x[['code','year','region','income_group','upper_skilled','lower_skilled','jobs_skill_INT','jobs_skill_ADV','jobs_graduate_share','age25_grad','first_degree_rate','tertiary_gross','gdp_pc','adult_employment_rate','high_skill_jobs_share']]
    results=[]
    for h in [3,5]:
        y=x.copy()
        y.year-=h
        z=x.merge(y,on=['code','year'],suffixes=('', '_end'))
        z['growth']=z.gdp_pc_end-z.gdp_pc
        z['employment_growth']=z.adult_employment_rate_end-z.adult_employment_rate
        for signal in ['jobs_graduate_share','age25_grad','first_degree_rate','tertiary_gross']:
            z['predictor']=(z[signal+'_end']-z[signal])/10
            for outcome in ['upper_skilled','lower_skilled','jobs_skill_INT','jobs_skill_ADV','high_skill_jobs_share']:
                z['response']=z[outcome+'_end']-z[outcome]
                terms=[signal,outcome,'gdp_pc','growth','adult_employment_rate','employment_growth']
                for label,a in [('all',z),('stable',z[z.predictor.abs()<=1]),('LMIC',z[z.income_group.ne('High income countries')]),('pre2020',z[z.year+h<2020])]:
                    b=a.dropna(subset=['response','predictor','region']+terms)
                    b=b[b.groupby('code').code.transform('size')>=2]
                    if b.empty:continue
                    r=fit(b,terms)
                    if r:results.append(dict(h=h,scope=label,signal=signal,outcome=outcome,**r))
    out=pd.DataFrame(results)
    for _,v in out.groupby(['h','scope']):out.loc[v.index,'holm']=adjust(v.copy()).holm
    out.to_csv(root/'secondary.csv',index=False,float_format='%.8g')
    print(out.query("scope=='all' and outcome in ['upper_skilled','jobs_skill_INT']").round(2).to_string(index=False))
if __name__=='__main__':main()
