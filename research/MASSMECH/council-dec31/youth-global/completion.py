"""Match labour-market conditions to the school years of each completion cohort."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
from timing import root,panel,adjust,fit

def exposures(stage):
    p=pd.read_csv(root.parent/'completion'/'pairs.csv.gz',low_memory=False)
    p=p[(p.stage==stage)&(p.source=='reported')&(p.program=='all')&(p.edition=='nov')&p.code.ne('USA')].copy()
    p=p[p.duration0.eq(p.duration1)&p.entry0.eq(p.entry1)&p.duration0.between(1,6)]
    p=p[p[['reported0','reported1','modelled0','modelled1']].notna().all(axis=1)]
    m=panel.set_index(['code','year'])
    signals=['youth_u','adult_u','youth_excess','youth_unemp_pop','youth_emp','reported_u','gdp_log']
    out=[]
    for r in p.itertuples():
        row={'stage':stage,'code':r.code,'year':r.year0,'year1':r.year1,'gap':r.gap,
             'duration':r.duration0,'reported':r.reported1-r.reported0,'modelled':r.modelled1-r.modelled0,
             'base':r.reported0,'model_base':r.modelled0,'same':r.same_program,
             'same_program':r.program0,'dhs':r.two_dhs,'independent':(r.gap>r.duration0+1),
             'region':m.loc[(r.code,r.year0),'region'] if (r.code,r.year0) in m.index else np.nan}
        for period in [0,1]:
            year=[r.year0,r.year1][period]
            years=[year-k-i for k in [3,4,5] for i in range(int(r.duration0))]
            data=m.reindex(pd.MultiIndex.from_product([[r.code],years],names=['code','year']))
            for signal in signals:
                row[f'{signal}_{period}']=data[signal].mean(skipna=False)
                row[f'{signal}_same_{period}']=m[signal].get((r.code,year))
                row[f'{signal}_last_{period}']=m[signal].get((r.code,year-4))
        out.append(row)
    return pd.DataFrame(out)


def test(x,source,exposure,scope,controls):
    a=x.copy()
    if scope=='same':a=a[a.same]
    if scope=='separate':a=a[a.independent]
    if scope=='LMIC':a=a[a.code.isin(panel[panel.income_group.ne('High income countries')].code)]
    if scope=='no_covid':a=a[a.year1<=2019]
    if scope=='no_china':a=a[a.code!='CHN']
    a['response']=a[source]
    a['predictor']=(a[exposure+'_1']-a[exposure+'_0'])/5
    a['gdp_delta']=a.gdp_log_1-a.gdp_log_0
    factors=['base','gap',exposure+'_0','gdp_log_0','gdp_delta']
    if controls=='both':
        a['adult_delta']=a.adult_u_1-a.adult_u_0
        factors+=['adult_u_0','adult_delta']
    if controls=='simple':factors=['base','gap',exposure+'_0']
    a=a.dropna(subset=['response','predictor','region']+factors).copy()
    if controls=='fixed':
        a=a[a.groupby('code').code.transform('size').ge(2)]
        return fit(a,factors)
    if a.code.nunique()<12:return None
    w=1/a.groupby('code').code.transform('size').to_numpy()
    x=np.column_stack([np.ones(len(a)),a[['predictor']+factors],pd.get_dummies(a.year,drop_first=True,dtype=float)])
    x=x*np.sqrt(w[:,None])
    y=a.response.to_numpy()*np.sqrt(w)
    inverse=np.linalg.pinv(x)
    coef=inverse@y
    scores=np.bincount(pd.factorize(a.code)[0],weights=inverse[1]*(y-x@coef))
    k=len(scores)
    n=len(a)
    df=n-np.linalg.matrix_rank(x)
    if df<=0:return None
    se=np.sqrt((scores@scores)*k/(k-1)*(n-1)/df)
    crit=t.ppf(.975,k-1)
    return dict(countries=k,windows=n,estimate=coef[1],low=coef[1]-crit*se,high=coef[1]+crit*se,
                p=2*t.sf(abs(coef[1]/se),k-1))


def main():
    full=pd.concat([exposures(level) for level in ['upper','lower']])
    full.to_csv(root/'completion_exposure.csv',index=False,float_format='%.9g')
    rows=[]
    for stage,x in full.groupby('stage'):
        for source in ['reported','modelled']:
            for exposure in ['youth_u','youth_u_same','youth_u_last','youth_excess','youth_unemp_pop','youth_emp','reported_u']:
                for scope in ['all','same','separate','LMIC','no_covid','no_china']:
                    for controls in ['full','simple','fixed','both']:
                        if (exposure!='youth_u' or scope!='all') and controls!='full':continue
                        r=test(x,source,exposure,scope,controls)
                        if r:rows.append(dict(stage=stage,source=source,exposure=exposure,scope=scope,
                                              controls=controls,**r))
    out=pd.DataFrame(rows)
    out['holm']=np.nan
    idx=out.query("exposure=='youth_u' and scope=='all' and controls=='full'").index
    out.loc[idx,'holm']=adjust(out.loc[idx].copy()).holm
    out.to_csv(root/'completion_results.csv',index=False,float_format='%.8g')
    print(out.query("stage=='upper' and exposure=='youth_u' and (scope=='all' or controls=='full')").round(3).to_string(index=False))
    print(out.query("stage=='upper' and scope=='all' and controls=='full' and exposure!='youth_u'").round(3).to_string(index=False))


if __name__=='__main__':
    main()
