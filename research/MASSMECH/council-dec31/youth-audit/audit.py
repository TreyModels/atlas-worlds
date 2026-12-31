"""Independent fixed-effects audit. No calls to the original timing code."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy import linalg,stats
here=Path(__file__).resolve().parent
src=here.parent/'youth-global'
panel=pd.read_csv(src/'panel.csv.gz').set_index(['code','year']).sort_index()
surveys=pd.read_csv(src/'observed.csv.gz')
assert panel.index.is_unique and not surveys.duplicated(['code','year','source']).any()
assert 'USA' not in panel.index.get_level_values(0)
def attach(data,dates):
    out=pd.DataFrame(index=data.index)
    for name,dt in dates.items():
        block=data.copy()
        block.index=pd.MultiIndex.from_arrays([data.index.get_level_values(0),data.index.get_level_values(1)-dt,*[data.index.get_level_values(i) for i in range(2,data.index.nlevels)]],names=data.index.names)
        out=out.join(block.add_suffix(name))
    return out

main_data=panel[['upper_gross','upper_logroll','upper_age_log','youth_u','reported_u','gdp_log','youth_lfp','youth_emp','youth_unemp_pop','adult_u','upper_net','upper_completion','youth_log','youth_unemp_count','youth_employed_count','lower_gross','upper_logstaff','region','income_group']]
dates={'m6':-6,'m3':-3,'m2':-2,'m1':-1,'t':0,'p1':1,'p2':2,'p3':3,'p4':4,'p5':5,'p6':6}
d=attach(main_data,dates).reset_index()
d['start']=d.upper_grossm3
d['gain']=(d.upper_grosst-d.start)/5
d['growth']=d.gdp_logt-d.gdp_logm3
d['cohort']=d.upper_age_logt-d.upper_age_logm3
d['baseline']=d.youth_um3
d['response']=d.youth_up3-d.youth_ut
controls=['start','baseline','gdp_logm3','growth','cohort']
support=['gain','response','upper_grossp3','regiont',*controls]
rows=[]
def clean(z,columns):
    z=z.dropna(subset=columns).copy()
    return z[z.groupby('code').year.transform('size')>=2]
def estimate(label,z,resp='response',predictor='gain',factors=controls):
    z=clean(z,[resp,predictor,*factors])
    n=len(z)
    k=z.code.nunique()
    w=1/z.groupby('code').year.transform('size').to_numpy()
    assert np.isclose(w.sum(),k)
    x=np.column_stack([z[[predictor,*factors]].to_numpy(),
        pd.get_dummies(z.code,dtype=float).to_numpy(),pd.get_dummies(z.year,drop_first=True,dtype=float).to_numpy()])
    xw=x*np.sqrt(w[:,None])
    yw=z[resp].to_numpy()*np.sqrt(w)
    coef,_,rank,_=linalg.lstsq(xw,yw,lapack_driver='gelsy')
    assert rank==x.shape[1]
    error=yw-xw@coef
    e=np.zeros(rank)
    e[0]=1
    score=xw@linalg.solve(xw.T@xw,e,assume_a='pos')
    cluster=pd.Series(score*error).groupby(z.code.to_numpy()).sum()
    se=np.sqrt(np.sum(cluster**2)*k/(k-1)*(n-1)/(n-rank))
    crit=stats.t.ppf(.975,k-1)
    row=dict(test=label,n=n,countries=k,rank=rank,estimate=coef[0],se=se,low=coef[0]-crit*se,high=coef[0]+crit*se,p=2*stats.t.sf(abs(coef[0]/se),k-1))
    rows.append(row)
    print(label,k,n,np.round([coef[0],se,row['low'],row['high']],4),flush=True)
    return row
a=clean(d,support)
primary=estimate('primary',a)
base=pd.read_csv(src/'primary.csv').query("school=='upper_gross' and direction=='reverse'").iloc[0]
assert primary['n']==base.windows and primary['countries']==base.countries
for key in ['estimate','se','p','low','high']:
    assert np.isclose(primary[key],base[key],rtol=1e-7)
estimate('future_school_not_required',clean(d,[x for x in support if x!='upper_grossp3']))
estimate('no_pandemic_window',a[a.year<=2016])
estimate('no_extreme_enrolment_change',a[a.gain.abs()<=4])
estimate('gross_below_100',a[(a.start<=100)&(a.upper_grosst<=100)])
estimate('no_declining_cohort',a[a.cohort>=0])
estimate('increasing_pupils',a[a.upper_logrollt>a.upper_logrollm3])
for col in ['upper_logroll','upper_net','upper_completion','upper_logstaff','lower_gross']:
    y=a.copy()
    y['altgain']=(y[col+'t']-y[col+'m3'])/5
    y=clean(y,['altgain',col+'m3'])
    estimate(col+'_common_primary',y)
    estimate(col+'_alternative',y,predictor='altgain',factors=[col+'m3',*controls[1:]])
gap=clean(a,['youth_up1','youth_up4','upper_grossp1','upper_grossp4'])
for left,right in [('t','p3'),('p1','p4'),('t','p1'),('p1','p3'),('p3','p4'),('m3','t')]:
    gap['move']=gap['youth_u'+right]-gap['youth_u'+left]
    estimate('same_dates_'+left+'_'+right,gap,resp='move')
wide=clean(gap,['youth_um6','youth_um2','youth_um1','youth_up2','youth_up5','youth_up6'])
for left,right in [('m6','m3'),('m3','t'),('t','p3'),('p1','p4'),('p3','p6')]:
    wide['move']=wide['youth_u'+right]-wide['youth_u'+left]
    estimate('lead_lag_'+left+'_'+right,wide,resp='move',factors=['start','youth_um6',*controls[2:]])
for left,right in zip(list(dates)[1:-1],list(dates)[2:]):
    wide['move']=wide['youth_u'+right]-wide['youth_u'+left]
    estimate('individual_year_'+left+'_'+right,wide,resp='move',factors=['start','youth_um6',*controls[2:]])
for col in ['adult_u','youth_lfp','youth_emp','youth_unemp_pop','youth_log']:
    z=a.copy()
    z['move']=z[col+'p3']-z[col+'t']
    estimate('outcome_'+col,z,resp='move')
a['excess']=a.response-(a.adult_up3-a.adult_ut)
estimate('outcome_age_gap',a,resp='excess')
a['pop_component']=((a.youth_lfpp3+a.youth_lfpt)/200)*(a.youth_up3-a.youth_ut)
a['participation_component']=((a.youth_up3+a.youth_ut)/200)*(a.youth_lfpp3-a.youth_lfpt)
assert np.max(np.abs(a.pop_component+a.participation_component-a.youth_unemp_popp3+a.youth_unemp_popt))<1e-8
estimate('unemployed_population_rate_component',a,resp='pop_component')
estimate('unemployed_population_participation_component',a,resp='participation_component')
for label,source in [('survey',surveys),('reported',panel.reset_index()[['code','year','reported_u']].rename(columns={'reported_u':'young'}).assign(source='WDI'))]:
    chosen=source.set_index(['code','year','source'])
    seq=attach(chosen,{'m3':-3,'t':0,'p1':1,'p3':3,'p4':4}).reset_index()
    for mode,baseframe,required in [('main',a,['youngm3','youngt','youngp3']),('gap',gap,['youngm3','youngt','youngp1','youngp3','youngp4'])]:
        match=baseframe.merge(seq,on=['code','year'],how='inner').dropna(subset=required)
        match=match.drop_duplicates(['code','year'],keep=False)
        match=clean(match,required)
        match['obs_response']=match.youngp3-match.youngt
        match['error']=match.obs_response-match.response
        pref=label+'_'+mode+'_'
        estimate(pref+'model',match)
        estimate(pref+'observed_same_control',match,resp='obs_response')
        estimate(pref+'observed_own_base',match,resp='obs_response',factors=['start','youngm3',*controls[2:]])
        estimate(pref+'observed_minus_model',match,resp='error')
        if mode=='gap':
            match['modelgap']=match.youth_up4-match.youth_up1
            match['obsgap']=match.youngp4-match.youngp1
            estimate(pref+'model_later',match,resp='modelgap')
            estimate(pref+'observed_later',match,resp='obsgap',factors=['start','youngm3',*controls[2:]])
        if mode=='main':
            absent=a.merge(match[['code','year']].assign(matched=True),on=['code','year'],how='left')
            estimate(label+'_absent_model',absent[absent.matched.isna()])
            if label=='survey':
                match['adult_change']=match.adultp3-match.adultt
                match['obs_excess']=match.obs_response-match.adult_change
                same=clean(match,['adult_change'])
                for col in ['obs_response','adult_change','obs_excess']:
                    estimate('survey_'+col,same,resp=col,factors=['start','youngm3',*controls[2:]])
pd.DataFrame(rows).to_csv(here/'results.csv',index=False,float_format='%.9g')
