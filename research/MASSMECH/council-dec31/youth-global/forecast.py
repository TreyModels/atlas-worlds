"""Hold out countries. A country trend must come from past observations, never future outcomes."""
from timing import windows, sample, core, root
import numpy as np
import pandas as pd
from scipy.stats import t

def fit_predict(train,test,cols):
    x=np.column_stack([np.ones(len(train)),train[cols].to_numpy(float)])
    y=train.response.to_numpy(float)
    w=np.sqrt(1/train.groupby('code').code.transform('size').to_numpy())
    coef=np.linalg.lstsq(x*w[:,None],y*w,rcond=None)[0]
    return np.column_stack([np.ones(len(test)),test[cols]])@coef


def run(school,direction,gap,signal,source=False):
    d,f=sample(windows(3,gap,source),school,signal,direction=direction)
    target=school if direction=='forward' else signal
    predictor=signal if direction=='forward' else school
    # Include the last change in the target in both specifications.
    baseline=[target+'_base','d_'+target,'gdp_log_base','d_gdp_log','d_'+school.split('_')[0]+'_age_log']
    d=d.dropna(subset=['fold']+baseline).copy()
    d['time']=d.year-2010
    baseline+=['time']
    enhanced=baseline+[predictor+'_base','predictor']
    pure=baseline+['predictor']
    rows=[]
    for fold,validation in d.groupby('fold'):
        train=d[d.fold.ne(fold)]
        if train.empty:continue
        test=validation.copy()
        for label,cols in [('past',baseline),('change',pure),('level_and_change',enhanced)]:
            test[label]=fit_predict(train,test,cols)
        rows.append(test[['code','year','response','past','change','level_and_change','d_upper_gross','d_upper_logroll']])
    d=pd.concat(rows)
    d['group']='all'
    runs=[d]
    if school=='upper_gross':
        for name,cond in [('growing',d.d_upper_logroll.gt(0)&d.d_upper_gross.gt(0)),
                          ('lost_pupils',d.d_upper_logroll.lt(0)),
                          ('paused',d.d_upper_gross.abs().le(1))]:
            runs.append(d[cond].assign(group=name))
    results=[]
    for case in runs:
        a=case.copy()
        for label in ['past','change','level_and_change']:
            a[label+'_se']=(a.response-a[label])**2
        z=a.groupby('code')[['past_se','change_se','level_and_change_se']].mean()
        for label in ['change','level_and_change']:
            loss=z[label+'_se']-z.past_se
            n=len(z)
            delta=loss.mean()
            ci=loss.std()/np.sqrt(n)*t.ppf(.975,n-1)
            results.append(dict(school=school,direction=direction,gap=gap,signal=signal,
                            source='observed' if source else 'modelled',group=case.group.iloc[0],
                            model=label,n=n,windows=len(case),rmse_past=np.sqrt(z.past_se.mean()),
                            rmse_new=np.sqrt(z[label+'_se'].mean()),mse_change=delta,low=delta-ci,high=delta+ci,
                            countries_improved=(loss<0).sum(),baseline_rmse_zeros=np.sqrt(
                                a.groupby('code').response.apply(lambda s:(s**2).mean()).mean())))
    return results


def main():
    rows=[]
    for school in core:
        for direction in ['forward','reverse']:
            for gap in [0,1]:
                for signal in ['youth_u','youth_excess','youth_unemp_pop','youth_no_job']:
                    rows+=run(school,direction,gap,signal)
                rows+=run(school,direction,gap,'youth_u',True)
    results=pd.DataFrame(rows)
    results.to_csv(root/'forecast.csv',index=False,float_format='%.8g')
    print(results.query("group=='all' and signal=='youth_u' and model=='change' and source=='modelled'")[['school','direction','gap','n','rmse_past','rmse_new','mse_change','low','high','countries_improved']].round(4).to_string(index=False))
    print(results.query("group!='all' and signal=='youth_u' and model=='change' and source=='modelled' and school=='upper_gross' and gap==0")[['direction','group','n','rmse_past','rmse_new','mse_change','low','high']].round(4).to_string(index=False))


if __name__=='__main__':
    main()
