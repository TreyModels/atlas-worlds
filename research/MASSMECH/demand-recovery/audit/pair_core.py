"""Compute conditional, stratified Monte Carlo errors and world-paired contrasts."""
from pathlib import Path
import numpy as np
import pandas as pd

AUDIT = Path(__file__).resolve().parent


def summary(v):
    # One row per selected pair of labels. One column per independent test world in that stratum.
    assert v.shape in ((14,64),(7,64),(49,64)) and np.isfinite(v).all()
    n, m = v.shape
    # Equal stratum weights. Dependence across reporting methods is handled before this step.
    err = np.sqrt(np.sum(np.var(v,axis=1,ddof=1)/m))/n
    return len(v.ravel()),v.mean(),err


def paired_check(df):
    """Time, stage, world, start and later processes, signal, reporting and signed scores."""
    fields=['stage','period','signal','report','initial','later','world']
    assert not df.duplicated(fields).any()
    group=['stage','period','signal','report']
    assert (df.groupby(group+['initial','later']).size()==64).all()
    assert (df.groupby(group).size()==3136).all()
    assert df.groupby(['stage','world'])[['initial','later']].nunique().max().max()==1
    assert df.period.isin(['initial','later']).all()
    assert df.report.isin(['enrolment','observed','complete']).all()
    assert df.signal.isin(['distinct','blend']).all()
    assert np.isfinite(df.margin).all()
    z=df.assign(actual=np.where(df.period.eq('initial'),df.initial,df.later))
    z=z[z.actual.isin(['households','state'])].copy()
    # A tied discriminant receives half a correct answer.
    z['hit']=.5+.5*np.sign(z.margin)*np.where(z.actual=='households',1,-1)
    records, contrasts=[], []
    for (stage,period),test in z.groupby(['stage','period']):
        vals=test.pivot(index=['initial','later','world'],columns=['signal','report'],values='hit').sort_index()
        assert vals.shape==(896,6) and not vals.isna().any().any()
        def add(tray,detail,arr,who='both'):
            n,mean,mcse=summary(arr.reshape(-1,64))
            tray.append(dict(stage=stage,period=period,**detail,actor=who,n=n,estimate=mean,mcse=mcse))
        for sig,rep in vals:
            obs=vals[(sig,rep)]
            base=dict(signal=sig,report=rep)
            add(records,base,obs.values)
            for who in ['households','state']:
                add(records,base,obs[obs.index.get_level_values(period)==who].values,who)
        def contrast(left,right):
            a,b=vals[left],vals[right]
            ab=(a-b).values
            tag=dict(first='/'.join(left),second='/'.join(right))
            add(contrasts,tag,ab)
            # The covariance need not be positive. Report the corresponding
            # independent-sample approximation to show the effect of pairing.
            unpaired=np.hypot(summary(a.values.reshape(14,64))[2],summary(b.values.reshape(14,64))[2])
            contrasts[-1]['mcse_if_independent']=unpaired
        for sig in ['distinct','blend']:
            for first,second in [('complete','observed'),('observed','enrolment'),('complete','enrolment')]:
                contrast((sig,first),(sig,second))
        for rep in ['enrolment','observed','complete']:
            contrast(('distinct',rep),('blend',rep))
    results=pd.DataFrame(records)
    assert len(results)==108 and len(contrasts)==54
    results.to_csv(AUDIT/'two_actor_scores.csv',index=False,float_format='%.10g')
    pd.DataFrame(contrasts).to_csv(AUDIT/'paired_contrasts.csv',index=False,float_format='%.10g')
    print(results.query('actor == "both" and report == "observed"').round(4).to_string(index=False))
