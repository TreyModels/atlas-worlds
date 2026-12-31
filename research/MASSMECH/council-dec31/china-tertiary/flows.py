"""Intake and completion by Chinese province; no student-level linkage."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, pearsonr, t

root=Path(__file__).resolve().parent
table=pd.read_csv(root/'tertiary.csv')
national=table[table.province.eq('总计')].set_index(['year','program'])
local=table[table.province.ne('总计')].groupby(['year','program']).sum(numeric_only=True)
assert national[local.columns].sort_index().equals(local.sort_index())


def load(program):
    x=table[table.program.eq(program)].set_index(['province','year']).sort_index()
    return x[['entrants','graduates','roll']].unstack('year')


def differences(x,year,lag):
    entrant=x.entrants[year-lag]-x.entrants[year-lag-1]
    graduates=x.graduates[year]-x.graduates[year-1]
    initial=x.entrants[year-lag-1]
    baseline=x.graduates[year-1]
    return pd.DataFrame(dict(entrants=entrant,graduates=graduates,initial=initial,baseline=baseline,
                    entrant_growth=100*entrant/initial,graduate_growth=100*graduates/baseline))


def summarize(a):
    x=a.entrants
    y=a.graduates
    z=x.to_numpy(float)
    q=y.to_numpy(float)
    design=np.column_stack([np.ones(len(z)),z])
    fit=np.linalg.pinv(design)
    c=fit@q
    e=q-design@c
    leverage=np.sum(design*fit.T,axis=1)
    se=np.sqrt(np.sum((fit[1]*e/(1-leverage))**2))
    crit=t.ppf(.975,len(z)-2)
    loo=[a.drop(idx).entrants.corr(a.drop(idx).graduates) for idx in a.index]
    return dict(n=len(a),correlation=x.corr(y),rank=spearmanr(x,y).statistic,
                growth_corr=a.entrant_growth.corr(a.graduate_growth),same_sign=(x*y>0).sum(),
                slope=c[1],low=c[1]-crit*se,high=c[1]+crit*se,
                loo_min=min(loo),loo_max=max(loo),within_year_permutation_p=permutation(x,y))


def permutation(x,y):
    # Conditional reference distribution, retaining the observed size of each graduating class.
    rng=np.random.default_rng(20261231)
    a=x.to_numpy(float)-x.mean()
    b=y.to_numpy(float)-y.mean()
    alt=rng.permuted(np.broadcast_to(b,(4999,len(b))),axis=1)@a
    return (1+np.sum(np.abs(alt)>=abs(a@b)))/5000


def analyze():
    rows=[]
    for program in ['short','academic']:
        x=load(program)
        for year in range(2020,2025):
            for lag in [1,2,3,4,5]:
                if year-lag-1<2015:continue
                if program=='short' and year-lag==2021:continue
                case=differences(x,year,lag)
                local=case.drop('总计')
                rows.append(dict(program=program,year=year,lag=lag,entrant_change=case.loc['总计','entrants'],
                                 graduate_change=case.loc['总计','graduates'],**summarize(local)))
                if (program,year,lag)==('short',2022,3):
                    case.to_csv(root/'pulse.csv',float_format='%.8g')
    out=pd.DataFrame(rows)
    out.to_csv(root/'lag_checks.csv',index=False,float_format='%.8g')
    print(out.query("program=='short' and (year==2022 or lag==3)").round(3).to_string(index=False))
    x=load('short')
    local=x.drop('总计')
    baseline=local.graduates[2021]/local.entrants[2018]
    record=[]
    for year in [2022,2023]:
        new=local.entrants[year-3]
        prev=local.entrants[year-4]
        observed=local.graduates[year]
        lagged=local.graduates[year-1]
        forecast=local.graduates[2021]+baseline*(new-local.entrants[2018])
        predicted_change=baseline*(new-prev)
        record.append(dict(year=year,entering_gain=(new-prev).sum(),graduating_gain=(observed-lagged).sum(),
                     projected_gain=predicted_change.sum(),actual=observed.sum(),projected=forecast.sum(),
                     abs_error=np.abs(forecast-observed).sum(),baseline_error=np.abs(observed-local.graduates[2021]).sum(),
                     actual_since_2021=(observed-local.graduates[2021]).sum(),
                     projected_since_2021=(forecast-local.graduates[2021]).sum(),
                     observed_on_projected_corr=forecast.corr(observed),
                     percent_error=100*(forecast.sum()/observed.sum()-1)))
    out=pd.DataFrame(record)
    out.to_csv(root/'forecast.csv',index=False,float_format='%.8g')
    print(out.round(2).to_string(index=False))
    # The 2021 national entry total includes five-year transfers. There is no
    # comparable provincial split, so the 2024 check is national only.
    v=x.loc['总计']
    entries=v.entrants[2021]-452000
    adjusted=entries-v.entrants[2020]
    delta=v.graduates[2024]-v.graduates[2023]
    forecast=v.graduates[2021]*entries/v.entrants[2018]
    check=pd.DataFrame([dict(year=2024,raw_2021_entrants=v.entrants[2021],
                         transfers_2021=452000,adjusted_2021=entries,adjusted_change=adjusted,
                         actual_change=delta,actual=v.graduates[2024],predicted=forecast,
                         prediction_error_pct=100*(forecast/v.graduates[2024]-1))])
    check.to_csv(root/'national_check.csv',index=False,float_format='%.8g')
    print(check.round(2).to_string(index=False))


if __name__=='__main__':
    analyze()
