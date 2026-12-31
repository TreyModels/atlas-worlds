"""A diagnostic over consecutive ages of the upper-secondary cohorts."""
from timing import root,panel,adjust
import pandas as pd
import numpy as np
from scipy.stats import t

pairs=pd.read_csv(root/'completion_exposure.csv')
pairs=pairs[pairs.stage.eq('upper')].copy()
pairs['gap']=pairs.year1-pairs.year
loc=panel.set_index(['code','year'])
signals=['youth_u','adult_u','youth_emp','gdp_log','upper_gross','upper_net','youth_log','upper_age_log']


def shifted(x,signal,offset,period):
    y=x['year' if period==0 else 'year1']-offset
    return loc[signal].reindex(pd.MultiIndex.from_arrays([x.code,y])).to_numpy()


def aligned(x,signal,period):
    # Each age represents a different graduation cohort at a given survey date.
    arr=np.zeros(len(x))
    for k in [3,4,5]:
        for age in range(6):
            value=shifted(x,signal,k+age,period)
            arr+=np.where(x.duration>age,value,0)
    return arr/(x.duration*3)


def fit(a,predictors,controls,source='reported',fixed=False):
    w=1/a.groupby('code').code.transform('size').to_numpy()
    y=a[source].to_numpy()*np.sqrt(w)
    yr=pd.get_dummies(a.year,drop_first=True,dtype=float).to_numpy()
    c=pd.get_dummies(a.code,drop_first=True,dtype=float).to_numpy() if fixed else np.zeros((len(a),0))
    x=np.column_stack([np.ones(len(a)),a[predictors+controls],yr,c])*np.sqrt(w)[:,None]
    p=np.linalg.pinv(x)
    coef=p@y
    residual=y-x@coef
    k=a.code.nunique()
    df=len(a)-np.linalg.matrix_rank(x)
    cluster=pd.factorize(a.code)[0]
    out=[]
    for i,field in enumerate(predictors,1):
        scores=np.bincount(cluster,weights=p[i]*residual)
        se=np.sqrt((scores@scores)*k/(k-1)*(len(a)-1)/df)
        critical=t.ppf(.975,k-1)
        out.append(dict(term=field,countries=k,windows=len(a),estimate=coef[i],low=coef[i]-critical*se,
                        high=coef[i]+critical*se,p=2*t.sf(abs(coef[i]/se),k-1)))
    return out


def assess(x,spec,terms,control=None,fixed=False,source='reported',common=None):
    controls=['base','gap','gdp_log_0','gdp_change','youth_u_0']
    if control:controls+=control
    core=terms+controls+['code','year',source]
    if common:core+=common
    a=x.dropna(subset=core).copy()
    if len(a)<60 or a.code.nunique()<20:return []
    results=fit(a,terms,controls,source,fixed)
    return [dict(spec=spec,source=source,**r) for r in results]


def prepare():
    z=pairs.copy()
    z['signal']=(z.youth_u_1-z.youth_u_0)/5
    z['gdp_change']=z.gdp_log_1-z.gdp_log_0
    for key in ['upper_gross','upper_net','youth_log','upper_age_log']:
        z[key+'_initial']=aligned(z,key,0)
        z[key+'_change']=aligned(z,key,1)-z[key+'_initial']
    for key in ['youth_u','adult_u']:
        for offset in range(-1,12):
            z[f'{key}_lag_{offset}']=(shifted(z,key,offset,1)-shifted(z,key,offset,0))/5
    for offset in ['before','late','during','first','last']:
        if offset=='before':w=[8,9,10]
        if offset=='late':w=[0,1,2]
        if offset=='during':w=[3,4,5,6,7]
        if offset=='first':w=[5,6,7]
        if offset=='last':w=[3,4,5]
        z[offset]=z[[f'youth_u_lag_{i}' for i in w]].mean(axis=1,skipna=False)
    return z


def main():
    x=prepare()
    results=[]
    for outcome in ['reported','modelled']:
        for spec,subset in [('all',x),('same_program',x[x.same]),('3_year_courses',x[x.duration.eq(3)]),
                            ('not_eu_lfs',x[x.same_program.ne('EU-LFS')]),
                            ('nonoverlapping',x[x.independent]),('pre_covid',x[x.year1.lt(2020)]),
                            ('no_extreme',x[x.reported.abs().le(15)]),('small_changes',x[x.reported.abs().le(10)]),
                            ('no_census',x[x.same_program.isin(['DHS','MICS','LFS','ECLAC','EU-LFS'])])]:
            results+=assess(subset,spec,['signal'],source=outcome)
        for key in ['upper_net','upper_gross','youth_log','upper_age_log']:
            controls=[key+'_initial',key+'_change']
            results+=assess(x,'adjust_'+key,['signal'],controls,source=outcome)
            results+=assess(x,'matched_'+key,['signal'],common=controls,source=outcome)
        for name in ['before','late','first','last']:
            results+=assess(x,name,[name],source=outcome)
        for spec,terms in [('during_and_late',['signal','late']),('all_periods',['before','signal','late']),
                           ('age_first_last',['first','last'])]:
            results+=assess(x,spec,terms,source=outcome)
        for i in range(-1,12):
            v=f'youth_u_lag_{i}'
            results+=assess(x,'profile',[v],source=outcome)
            results+=assess(x,'profile_common',[v],source=outcome,common=[f'youth_u_lag_{j}' for j in range(0,11)])
    data=pd.DataFrame(results)
    data['holm']=np.nan
    ids=data.query("spec=='profile_common' and source=='reported'").index
    data.loc[ids,'holm']=adjust(data.loc[ids].copy()).holm
    data.to_csv(root/'cohort_timing.csv',index=False,float_format='%.8g')
    print(data.query("source=='reported' and spec not in ['profile','profile_common']").round(3).to_string(index=False))
    print(data.query("source=='reported' and spec=='profile_common'").round(3).to_string(index=False))
    return data


if __name__=='__main__':
    main()
