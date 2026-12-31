"""Country holdouts for the school-year unemployment signal and alternative dates."""
import numpy as np
import pandas as pd
from scipy.stats import t
from cohort_timing import prepare, root, panel, assess


def estimates(x,training,fields):
    a=training.dropna(subset=fields)
    y=a.reported.to_numpy()
    w=np.sqrt(1/a.groupby('code').code.transform('size').to_numpy())
    X=np.column_stack([np.ones(len(a)),a[fields]])
    coef=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0]
    return np.column_stack([np.ones(len(x)),x[fields]])@coef


def predict(data,held):
    out=[]
    controls=['base','gap','gdp_log_0','gdp_change','youth_u_0','time']
    extras=['signal','before','late']
    for scope,x in [('all',data),('same',data[data.same]),('LMIC',data[data.income_group.ne('High income countries')]),
                    ('school_coverage',data.dropna(subset=['upper_gross_initial','upper_gross_change']))]:
        required=controls+extras+['reported','fold']
        x=x.dropna(subset=required).copy()
        base=controls+(['upper_gross_initial','upper_gross_change'] if scope=='school_coverage' else [])
        rows=[]
        for value in x[held].unique():
            a=x[x[held].eq(value)].copy()
            b=x[x[held].ne(value)]
            if b.empty:continue
            for name,variables in [('base',[]),('school_years',['signal']),('before',['before']),('after',['late']),
                                    ('combined',['signal','before','late'])]:
                a[name+'_loss']=(a.reported-estimates(a,b,base+variables))**2
            rows.append(a)
        d=pd.concat(rows)
        z=d.groupby('code')[[c for c in d if c.endswith('_loss')]].mean()
        for field in ['school_years','before','after','combined']:
            loss=z[field+'_loss']-z.base_loss
            n=len(z)
            margin=loss.std()/np.sqrt(n)*t.ppf(.975,n-1)
            out.append(dict(scope=scope,blocked=held,signal=field,countries=n,windows=len(d),
                            baseline_rmse=np.sqrt(z.base_loss.mean()),new_rmse=np.sqrt(z[field+'_loss'].mean()),
                            mse_change=loss.mean(),low=loss.mean()-margin,high=loss.mean()+margin,
                            improved=int((loss<0).sum())))
    return out


def main():
    x=prepare()
    meta=panel[['code','fold','income_group']].drop_duplicates('code').set_index('code')
    x=x.join(meta,on='code')
    x['time']=x.year-2010
    x['region_holdout']=x.region
    rows=predict(x,'fold')+predict(x,'region_holdout')
    res=pd.DataFrame(rows)
    res.to_csv(root/'cohort_forecasts.csv',index=False,float_format='%.8g')
    print(res.query("signal=='school_years' or (scope=='all' and blocked=='fold')").round(3).to_string(index=False))
    comp=[]
    for name,q in [('earlier',x[x.year1<=2019]),('recent',x[x.year1>2019]),('same',x[x.same]),
                   ('DHS_MICS',x[x.same&x.same_program.isin(['DHS','MICS'])]),
                   ('LFS',x[x.same&x.same_program.isin(['EU-LFS','LFS'])]),
                   ('other',x[x.same&~x.same_program.isin(['EU-LFS','LFS','DHS','MICS'])])]:
        comp+=assess(q,name,['signal'])
    print(pd.DataFrame(comp).round(3).to_string(index=False))
    pd.DataFrame(comp).to_csv(root/'cohort_programmes.csv',index=False,float_format='%.8g')


if __name__=='__main__':
    main()
