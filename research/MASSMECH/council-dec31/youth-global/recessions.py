"""Compare the 2008–09 labour shock with pre- and post-exposure completion cohorts."""
import numpy as np
import pandas as pd
from scipy.stats import t
from timing import root,panel,observed,adjust

def sample():
    x=pd.read_csv(root/'completion_exposure.csv')
    x=x[x.stage.eq('upper')&x.same&x.gap.eq(3)].copy()
    a=x[x.year.eq(2010)].set_index('code')
    b=x[x.year.eq(2013)].set_index('code')
    z=a[['base','reported','same_program','duration']].rename(columns={'reported':'middle','base':'start'})
    z=z.join(b[['base','reported','same_program','duration']].add_suffix('_b'),how='inner')
    z=z[z.same_program.eq(z.same_program_b)&z.duration.eq(z.duration_b)].copy()
    assert np.allclose(z.start+z.middle,z.base_b)
    z['later']=z.reported_b
    previous=x[x.year.eq(2007)].set_index('code')
    next_=x[x.year.eq(2016)].set_index('code')
    z['prior']=previous.reported.where(previous.same_program.eq(z.same_program)&previous.duration.eq(z.duration))
    z['post']=next_.reported.where(next_.same_program.eq(z.same_program)&next_.duration.eq(z.duration))
    m=panel.set_index(['year','code'])
    z['income_group']=m.loc[2007].income_group
    z['start_income']=m.loc[2007].gdp_log
    z['start_unemployment']=m.loc[2007].youth_u
    z['growth']=m.loc[2009].gdp_log-m.loc[2007].gdp_log
    z['shock']=m.loc[2009].youth_u-m.loc[2007].youth_u
    z['adult_shock']=m.loc[2009].adult_u-m.loc[2007].adult_u
    z['excess']=z.shock-z.adult_shock
    z['nonwork']=m.loc[2009].youth_no_job-m.loc[2007].youth_no_job
    z['pre_shock']=m.loc[2007].youth_u-m.loc[2005].youth_u
    z['late_shock']=m.loc[2011].youth_u-m.loc[2009].youth_u
    z['first_minus_prior']=z.middle-z.prior
    z['first_minus_later']=z.middle-z.later
    z['total']=z.middle+z.later
    z['before_start']=z.start-z.prior
    obs=observed[observed.year.isin([2007,2008,2009])]
    obs=obs.pivot(index=['code','source'],columns='year',values='young').dropna().reset_index()
    obs=obs.drop_duplicates('code',keep=False).set_index('code')
    z['survey_shock']=obs[2009]-obs[2007]
    return z


def fit(z,signal,outcome,controls):
    x=z.dropna(subset=[signal,outcome]+controls).copy()
    if len(x)<12:return None
    def predict(sample):
        a=np.column_stack([np.ones(len(sample)),sample[signal].to_numpy()/5,sample[controls]])
        b=sample[outcome].to_numpy()
        p=np.linalg.pinv(a)
        coef=p@b
        leverage=np.sum(a*p.T,axis=1)
        se=np.sqrt(np.sum((p[1]*(b-a@coef)/(1-leverage))**2))
        crit=t.ppf(.975,len(b)-a.shape[1])
        return coef[1],se,crit
    b,se,crit=predict(x)
    leave=[predict(x.drop(k))[0] for k in x.index]
    return dict(n=len(x),estimate=b,low=b-crit*se,high=b+crit*se,p=2*t.sf(abs(b/se),len(x)-2-len(controls)),
                leave_min=min(leave),leave_max=max(leave))


def run():
    d=sample()
    d.to_csv(root/'recession_sample.csv',float_format='%.8g')
    keep=['start','start_income','start_unemployment']
    rows=[]
    for name,z in [('all',d),('three_year',d[d.duration.eq(3)]),('full',d.dropna(subset=['prior','post'])),
                   ('non_eu',d[d.same_program.ne('EU-LFS')]),('observed',d.dropna(subset=['survey_shock']))]:
        for signal in ['shock','adult_shock','excess','nonwork','survey_shock','pre_shock','late_shock']:
            for outcome in ['middle','prior','later','post','first_minus_prior','first_minus_later','total']:
                for spec,controls in [('base',keep),('macro',keep+['growth']),('raw',[])]:
                    c=controls.copy()
                    if outcome in ['prior','first_minus_prior']:c=['before_start' if k=='start' else k for k in c]
                    a=fit(z,signal,outcome,c)
                    if a:rows.append(dict(sample=name,signal=signal,outcome=outcome,spec=spec,**a))
    out=pd.DataFrame(rows)
    out['holm']=np.nan
    idx=out.query("sample=='all' and signal=='shock' and spec=='base'").index
    out.loc[idx,'holm']=adjust(out.loc[idx].copy()).holm
    out.to_csv(root/'recessions.csv',index=False,float_format='%.8g')
    print(out.query("sample=='all' and signal=='shock' and spec=='base'").round(3).to_string(index=False))
    print(out.query("signal=='shock' and outcome=='middle' and spec=='macro'").round(3).to_string(index=False))
    z=d.dropna(subset=['shock','middle','later','prior'])
    print(z.groupby(z.shock.gt(z.shock.median()))[['shock','prior','middle','later','first_minus_prior']].agg(['mean','size']).round(2).to_string())


if __name__=='__main__':
    run()
