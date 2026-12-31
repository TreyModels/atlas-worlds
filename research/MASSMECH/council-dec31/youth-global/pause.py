"""Explore renewal after a school pause; compare dates, exposures and prior trends."""
import numpy as np
import pandas as pd
from scipy.stats import t
from timing import windows, sample, root, adjust, fit, within, core


def regression(x,controls,mode):
    fields=['response','predictor']+controls
    if mode in ['year','simple']:
        z=x[fields].to_numpy(float)
        w=1/x.groupby('code').code.transform('size').to_numpy()
        blocks=np.ones((len(x),1)) if mode=='simple' else pd.get_dummies(x.year,dtype=float).to_numpy()
        X=np.column_stack((z[:,1:],blocks))
        y=z[:,0]
        idx=pd.factorize(x.code)[0]
        dof=len(x)-np.linalg.matrix_rank(X)
    else:
        a,w,keys=within(x,x[fields].to_numpy(float),'main')
        X,y=a[:,1:],a[:,0]
        idx=keys[0]
        dof=len(x)-len(np.unique(idx))-len(np.unique(keys[1]))+1-np.linalg.matrix_rank(X)
    if dof<=0:return None
    X=X*np.sqrt(w[:,None])
    y=y*np.sqrt(w)
    inv=np.linalg.pinv(X)
    if not np.isclose((inv@X)[0,0],1):return None
    coef=inv@y
    scores=np.bincount(idx,weights=inv[0]*(y-X@coef))
    k=len(scores)
    se=np.sqrt(np.sum(scores**2)*k/(k-1)*(len(x)-1)/dof)
    if se<=1e-8:return None
    b=coef[0]
    quant=t.ppf(.975,k-1)
    return dict(countries=k,windows=len(x),estimate=b,low=b-quant*se,high=b+quant*se,p=2*t.sf(abs(b/se),k-1))


def series(school,source,gap,threshold,which='main',group='all',signal='youth_u'):
    x,controls=sample(windows(3,gap,source),school,signal,group)
    x=x[x['d_'+school].abs().le(threshold)].copy()
    if which=='same_dates':
        other,_=sample(windows(3,1-gap,source),school,signal,group)
        x=x.merge(other[['code','year']],on=['code','year'],how='inner')
    if which=='pre_covid':x=x[x.year.le(2016)]
    if which=='nonoverlap':x=x[x.year.mod(3).eq(0)]
    if which=='pretrend':
        x=x.dropna(subset=['p_'+school,'p_'+signal])
        controls+=['p_'+school,'p_'+signal]
    if which=='both_signs':
        v=x.groupby('code')['d_'+signal]
        x=x[v.transform('min').le(0)&v.transform('max').gt(0)]
    if which=='age_control':
        controls+=['d_youth_log']
    if which=='income_control':
        controls+=['d_adult_u','adult_u_base']
        x=x.dropna(subset=controls)
    x=x.copy()
    x['predictor']=x['d_'+signal].gt(0).astype(float)
    x['prior']=x['p_'+school]
    return x,controls


def rows(school,source,gap,threshold=1,which='main',group='all',signal='youth_u'):
    z,controls=series(school,source,gap,threshold,which,group,signal)
    result=[]
    for outcome in ['growth','up','earlier_growth','earlier_up']:
        x=z.copy()
        if outcome.startswith('earlier'):
            x=x.dropna(subset=['prior'])
            x['response']=x.prior
        if outcome.endswith('up'):
            x['response']=100*x.response.gt(0).astype(float)
        if len(x)<40 or x.code.nunique()<12:continue
        for mode in ['simple','year','country_year','full']:
            r=regression(x,controls if mode=='full' else [],mode)
            if r is None:continue
            result.append(dict(school=school,source='survey' if source else 'WDI',group=group,
                               gap=gap,threshold=threshold,check=which,signal=signal,outcome=outcome,mode=mode,**r))
    return result


def main():
    results=[]
    for school in core+['lower_gross']:
        for gap in [0,1]:
            results+=rows(school,False,gap)
            results+=rows(school,True,gap)
            for check in ['same_dates','both_signs','pre_covid','pretrend','nonoverlap','age_control','income_control']:
                results+=rows(school,False,gap,which=check)
            for threshold in [.5,2]:
                results+=rows(school,False,gap,threshold=threshold)
            results+=rows(school,False,gap,group='LMIC')
            for signal in ['reported_u','youth_excess','youth_unemp_pop','youth_no_job']:
                results+=rows(school,False,gap,signal=signal)
    out=pd.DataFrame(results)
    out['holm']=np.nan
    for level in core+['lower_gross']:
        idx=out.query("school==@level and signal=='youth_u' and source=='WDI' and group=='all' and threshold==1 and check=='main' and mode=='full' and outcome in ['growth','up']").index
        if len(idx)==4:out.loc[idx,'holm']=adjust(out.loc[idx].copy()).holm
    out.to_csv(root/'pause.csv',index=False,float_format='%.8g')
    print(out.query("school=='upper_gross' and threshold==1 and group=='all' and signal=='youth_u' and outcome=='growth' and mode=='full'")[['source','gap','check','countries','windows','estimate','low','high','p']].round(3).to_string(index=False))
    print(out.query("school=='upper_gross' and threshold==1 and group=='all' and signal=='youth_u' and check=='main' and mode=='full'")[['source','gap','outcome','countries','windows','estimate','low','high','holm']].round(3).to_string(index=False))


if __name__=='__main__':
    main()
