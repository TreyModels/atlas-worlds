"""Bidirectional timing with the same country-year windows and controls."""
from pathlib import Path
from functools import lru_cache
import pandas as pd
import numpy as np
from scipy.stats import t

root=Path(__file__).resolve().parent
panel=pd.read_csv(root/'panel.csv.gz')
observed=pd.read_csv(root/'observed.csv.gz')
keys=['code','year']
grps={'all':None, 'LMIC':['Low income countries','Lower middle income countries','Upper middle income countries'],
      'LIC':['Low income countries'],'lower_middle':['Lower middle income countries'],
      'upper_middle':['Upper middle income countries'],'high':['High income countries']}
core=['upper_gross','tertiary_gross']


@lru_cache(None)
def windows(h=3,gap=0,source=False):
    d=panel.copy()
    cols=['youth_u','reported_u','adult_u','youth_excess','youth_unemp_pop','youth_emp','youth_out',
          'youth_lfp','youth_no_job','gdp_log','youth_log','women_u','men_u','neet','upper_gross',
          'tertiary_gross','tertiary_uis','upper_age_log','lower_age_log','tertiary_age_log','primary_age_log',
          'upper_completion','upper_net','upper_logroll','upper_logstaff','tertiary_logroll','lower_gross',
          'primary_gross']
    idx=keys.copy()
    if source:
        d=d.merge(observed,on=keys,how='inner')
        d['youth_u']=d.young
        d['adult_u']=d.adult
        d['youth_excess']=d.young-d.adult
        idx+=['source']
    histories=[]
    for name,lag in [('prev',-2*h),('base',-h),('now',0),('start',gap),('end',h+gap)]:
        q=d[idx+cols].copy()
        q.year-=lag
        histories.append(q.set_index(idx).add_suffix('_'+name))
    base=d.set_index(idx)[['region','income_group','fold']]
    x=base.join(pd.concat(histories,axis=1)).reset_index()
    if source:
        x=x.dropna(subset=['youth_u_'+k for k in ['base','now','start','end']])
        if x.duplicated(keys).any():
            x=x.drop_duplicates(keys,keep=False)
    for c in cols:
        x['d_'+c]=x[c+'_now']-x[c+'_base']
        x['f_'+c]=x[c+'_end']-x[c+'_start']
        x['p_'+c]=x[c+'_base']-x[c+'_prev']
    return x


def sample(x,school,signal,group='all',direction='forward',check='main'):
    level=school.split('_')[0]
    if group!='all':
        x=x[x.income_group.isin(grps[group])]
    if check=='pre_covid':
        x=x[x.year.le(2016)]
    elif check=='no_pandemic':
        x=x[(x.year.le(2016))|x.year.ge(2025)]
    elif check=='nonoverlap':
        x=x[x.year.mod(3).eq(0)]
    elif check=='no_china':
        x=x[x.code.ne('CHN')]
    age=level+'_age_log'
    if check=='no_age':
        age='youth_log'
    factors=[school+'_base',signal+'_base','gdp_log_base','d_gdp_log','d_'+age]
    if check=='raw':
        factors=[]
    if check=='adult':
        factors+=['adult_u_base','d_adult_u']
    if check=='lagged':
        factors+=['p_'+school,'p_'+signal]
    required=['d_'+school,'f_'+school,'d_'+signal,'f_'+signal,'code','year','region',*factors]
    if check=='common':
        required+=['p_'+school,'p_'+signal]
    if check=='reported_same':
        required+=['d_reported_u','f_reported_u','reported_u_base','d_youth_u','f_youth_u','youth_u_base']
    z=x.dropna(subset=required).copy()
    z=z[z.groupby('code').code.transform('size').ge(2)]
    predictor,outcome=(signal,school) if direction=='forward' else (school,signal)
    z['predictor']=z['d_'+predictor]/5
    z['response']=z['f_'+outcome]
    return z,factors


def within(z,X,check):
    factor=z.region.astype(str)+z.year.astype(str) if check=='region_year' else z.year
    keys=[pd.factorize(z.code)[0],pd.factorize(factor)[0]]
    w=1/z.groupby('code').code.transform('size').to_numpy()
    a=X.copy()
    for _ in range(150):
        old=a.copy()
        for idx in keys:
            means=np.zeros((idx.max()+1,a.shape[1]))
            np.add.at(means,idx,a*w[:,None])
            means/=np.bincount(idx,weights=w)[:,None]
            a-=means[idx]
        if np.max(np.abs(old-a))<1e-9:
            break
    return a,w,keys


def fit(z,factors,check='main',response='response'):
    n=len(z)
    if n<45 or z.code.nunique()<12:
        return None
    cols=[response,'predictor']+factors
    arr,w,keys=within(z,z[cols].to_numpy(float),check)
    y=arr[:,0]
    X=arr[:,1:]
    if np.linalg.matrix_rank(X)<X.shape[1]:
        return None
    y0=y*np.sqrt(w)
    X0=X*np.sqrt(w[:,None])
    inv=np.linalg.pinv(X0)
    coef=inv@y0
    resid=y0-X0@coef
    scores=np.bincount(keys[0],weights=inv[0]*resid)
    k=len(scores)
    df=n-k-len(np.unique(keys[1]))+1-X.shape[1]
    if df<1:
        return None
    se=np.sqrt(np.sum(scores**2)*k/(k-1)*(n-1)/df)
    slope=coef[0]
    crit=t.ppf(.975,k-1)
    return dict(countries=k,windows=n,estimate=slope,low=slope-crit*se,high=slope+crit*se,
                se=se,p=2*t.sf(abs(slope/se),k-1),
                mean_change=np.average(z[response],weights=w),
                sd_signal=np.sqrt(np.average((5*z.predictor-np.average(5*z.predictor,weights=w))**2,weights=w)))


def run(school,signal='youth_u',direction='forward',group='all',h=3,gap=0,source=False,check='main'):
    z,f=sample(windows(h,gap,source),school,signal,group,direction,check)
    r=fit(z,f,check)
    if r is not None:
        return dict(school=school,signal=signal,direction=direction,group=group,h=h,gap=gap,
                    source='survey' if source else 'WDI',check=check,**r)


def adjust(df):
    p=df.p.to_numpy()
    order=np.argsort(p)
    q=np.empty(len(p))
    q[order]=np.minimum(1,np.maximum.accumulate(p[order]*(len(p)-np.arange(len(p)))))
    df['holm']=q
    return df


def main():
    rows=[]
    for school in core:
        for direction in ['forward','reverse']:
            rows.append(run(school,direction=direction))
    first=adjust(pd.DataFrame(rows))
    print(first.round(3).to_string(index=False))
    first.to_csv(root/'primary.csv',index=False,float_format='%.8g')
    detail=[]
    for school in core:
        for direction in ['forward','reverse']:
            for group in list(grps)[1:]:
                detail.append(run(school,direction=direction,group=group))
            for check in ['raw','no_age','pre_covid','nonoverlap','no_china','adult','lagged','common','region_year','reported_same']:
                detail.append(run(school,direction=direction,check=check))
            for h,gap in [(1,0),(1,1),(3,1),(5,0),(5,1)]:
                detail.append(run(school,direction=direction,h=h,gap=gap))
            for signal in ['youth_excess','youth_no_job','youth_unemp_pop','youth_out','women_u','men_u','neet','reported_u']:
                detail.append(run(school,signal,direction))
            detail.append(run(school,direction=direction,source=True))
            detail.append(run(school,direction=direction,source=True,gap=1))
            detail.append(run(school,'reported_u',direction,check='reported_same'))
    for school in ['primary_gross','lower_gross','upper_net','upper_completion','upper_logroll','upper_logstaff','tertiary_uis','tertiary_logroll']:
        for direction in ['forward','reverse']:
            detail.append(run(school,direction=direction))
            detail.append(run(school,direction=direction,gap=1))
    d=pd.DataFrame([r for r in detail if r is not None])
    d.to_csv(root/'sensitivity.csv',index=False,float_format='%.8g')
    print(len(d),'sensitivity estimates')


if __name__=='__main__':
    main()
