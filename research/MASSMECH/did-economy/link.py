from econ import *
from pair import compare,pair
from scipy.stats import t as student
from functools import lru_cache
# Two different comparisons: economic change at fixed schooling change, and schooling change at fixed economic change.
def from_jobs():
    out=[]
    for h in [3,5]:
        for st in stages:
            y=st+'_completion' if st!='tertiary' else st+'_gross'
            ys=[y,st+'_pupils',st+'_teachers',st+'_gross',st+'_private']
            for x in ['employment_growth','wage_growth','nonfarm_growth','wage_share','urban_share','farm_share','farm_growth','productivity','total_gdp_log','net_job_rate','wage_rate','nonfarm_rate','labour_force_rate','service_jobs_log','industry_jobs_log','high_skill_jobs_log','youth_jobs_log']:
                base,at=windows(h)
                e=at(x,1)-at(x,0)
                g=at('gdp_pc',1)-at('gdp_pc',0)
                if x in ['farm_share','farm_growth']:e=-e
                base['arm']=np.where(np.isfinite(e)&np.isfinite(g),2*(g>0)+(e>0),np.nan)
                base['income']=at('gdp_pc',0)
                base['economic_trend']=at('gdp_pc',0)-at('gdp_pc',-1)
                base['school_trend']=at(x,0)-at(x,-1)
                base['school0']=at(x,0)
                for measure in dict.fromkeys(ys):
                    z=base.copy()
                    z['initial']=at(measure,0)
                    z['prior']=at(measure,0)-at(measure,-1)
                    z['during']=at(measure,1)-at(measure,0)
                    z['after']=at(measure,2)-at(measure,1)
                    z['early']=at(measure,-1)-at(measure,-2)
                    z=z[support(at,measure)].dropna(subset=['prior','during','after','arm'])
                    meta=dict(horizon=h,economy='gdp_pc',school=x,outcome=measure,unit=unit(measure),sample='all',rule='job_change',lead_sample=False)
                    if len(z):
                        out.extend(fit(z.drop(columns=['early']),meta))
                        if measure==y:
                            meta2=dict(meta,lead_sample=True)
                            out.extend(fit(z.dropna(subset=['early']),meta2))
                            for mode in ['year','region']:
                                v=compare(z.dropna(subset=['early']),meta2,mode,3,2,'jobs_when_growing')
                                if v is not None:out.append(v)
    return out
def historical():
    h=pd.read_csv(R/'council-dec30/sector_dates/levels.csv')
    h=h.sort_values(['code','year'])
    h['region']=h.code.map(p.drop_duplicates('code').set_index('code').region)
    s=h.groupby('code')
    out=[]
    for length in [5,10]:
        step=length//5
        def v(k,j):return s[k].shift(-step*j)
        for school in ['school']:
            for economy in ['e','q','v']:
                a=h[['code','year','region']].copy()
                x=v(economy,1)-v(economy,0)
                y=v(school,1)-v(school,0)
                a['arm']=np.where(x.notna()&y.notna(),2*(x>0)+(y>=1 if step==2 else y>=.5),np.nan)
                for k in ['e','q','v','school']:
                    if k==economy:continue
                    z=a.copy()
                    z['prior']=v(k,0)-v(k,-1)
                    z['during']=v(k,1)-v(k,0)
                    z['after']=v(k,2)-v(k,1)
                    m=dict(horizon=length,economy=economy,school=school,outcome=k,unit='years' if k=='school' else 'pp',rule='historical',sample='all',lead_sample=False)
                    out+=fit(z,m)
                    r=compare(z.dropna(subset=['prior','during','after']),m,'year',3,2,'school_when_growing')
                    if r:out.append(r)
    return out
if __name__=='__main__':
    v=pd.DataFrame(from_jobs())
    corrected(v).to_csv('jobs_to_school.csv.gz',index=False)
    print('job links',len(v),v.change_p.count(),sum(v.change_holm<.05),flush=True)
    z=pd.DataFrame(historical())
    if len(z):corrected(z).to_csv('historical.csv',index=False)
    print('historical',len(z))
