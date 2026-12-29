"""Recalculate performance from saved held-out predictions. Does not generate histories."""
from pathlib import Path
import os
for v in ('OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS',
          'NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[v]='1'
import numpy as np
import pandas as pd
import io,sys

HOME=Path(__file__).resolve().parent
N=3136
K=49
LABEL=['family','state','employer','credential','diffusion','development','motor']
PAIR=np.stack(np.unravel_index(np.arange(K),(7,7)),axis=1)
TRUTH=np.tile(PAIR,(64,1))

def estimate(values,eligible=None):
    # Each column contains 64 independent draws from a single ordered pair.
    x=np.asarray(values,float).reshape(64,K)
    if eligible is not None:
        x=x[:,eligible]
    return x.mean(),np.sqrt(x.var(0,ddof=1).sum()/len(x))/x.shape[1]

def precision_se(won,actual):
    # Delta-method ratio variance using paired within-stratum residuals.
    if not won.any():
        return np.nan,np.nan
    correct=won&actual
    p=correct.sum()/won.sum()
    se=estimate(correct-p*won)[1]/won.mean()
    return p,se

def perm_se(guess,k):
    # Exact permutation SD of accuracy, under a uniform permutation of balanced truths.
    frequencies=np.bincount(guess,minlength=k)/N
    return np.sqrt((1-(frequencies**2).sum())/k/(N-1))

def calculate():
    pred=pd.read_csv(HOME/'predictions.csv.gz')
    effects=pd.read_csv(HOME/'effects.csv.gz')
    assert len(pred)==N*36 and len(effects)==N*6
    assert pred.notna().all().all() and effects.notna().all().all()
    assert np.isfinite(pred.family_minus_state).all()
    performance=[]; matrix=[]; rates=[]; pairs=[]; influences=[]; tests=[]; results={}
    shuffled=[]
    for (stage,method,stress),df in pred.groupby(['stage','method','stress']):
        base=dict(stage=stage,method=method,stress=stress)
        good=[]; arbitrary=[]; guesses=[]
        for j,period in enumerate(('initial','later')):
            rows=df[df.period==period].sort_values('world')
            assert rows.world.tolist()==list(range(N))
            def codes(s):
                return np.asarray([LABEL.index(z) for z in s],int)
            guess=codes(rows.predicted)
            truth=codes(rows.true)
            shuffled_truth=codes(rows.shuffled)
            assert np.array_equal(TRUTH[:,j],truth)
            assert (np.bincount(shuffled_truth)==448).all()
            shuffled.append(shuffled_truth)
            data=dict(**base,period=period)
            correct=guess==truth
            good.append(correct)
            arbitrary.append(guess==shuffled_truth)
            guesses.append(guess)
            cm=np.bincount(7*truth+guess,minlength=49).reshape(7,7)
            assert (cm.sum(1)==448).all() and cm.trace()==correct.sum()
            for a,name in enumerate(LABEL):
                matrix.append(dict(**data,true=name,**dict(zip(LABEL,cm[a]))))
                recall,rse=estimate(correct,PAIR[:,j]==a)
                ppv,pse=precision_se(guess==a,truth==a)
                rates.append(dict(**data,true=name,n_true=448,n_predicted=int(cm[:,a].sum()),
                                  recall=recall,recall_se=rse,precision=ppv,precision_se=pse))
            a,se=estimate(correct)
            tests.append(dict(**data,accuracy=a,minimum_recall=(cm.diagonal()/448).min(),
                       meets_rule=int(a>=.7 and (cm.diagonal()/448>=.5).all())))
        good.append(good[0]&good[1])
        arbitrary.append(arbitrary[0]&arbitrary[1])
        guesses.append(7*guesses[0]+guesses[1])
        for j,period in enumerate(('initial','later','both')):
            a,se=estimate(good[j])
            k=49 if j==2 else 7
            performance.append(dict(**base,period=period,n=N,correct=int(good[j].sum()),
                 accuracy=a,mcse=se,chance=1/k,permuted=np.mean(arbitrary[j]),
                 permutation_sd=perm_se(guesses[j],k)))
            results[stage,method,stress,period]=np.asarray(good[j],float)
        for i,(a,b) in enumerate(PAIR):
            cells=[v.reshape(64,K)[:,i].sum() for v in good]
            pairs.append(dict(**base,initial=LABEL[a],later=LABEL[b],n=64,
                     correct_initial=cells[0],correct_later=cells[1],correct_both=cells[2]))
    assert len(results)==54
    for i,z in enumerate(shuffled):
        assert np.array_equal(z,shuffled[i%2])
    assert (np.bincount(7*shuffled[0]+shuffled[1])==64).all()
    contrasts=[]
    for stage in sorted(pred.stage.unique()):
        for period in ['initial','later','both']:
            for desc,left,right in (
                 ('historical_minus_enrolment',('historical',0),('enrolment',0)),
                 ('complete_minus_historical',('complete',0),('historical',0)),
                 ('blend_minus_original',('historical',1),('historical',0))):
                diff=results[(stage,*left,period)]-results[(stage,*right,period)]
                change,se=estimate(diff)
                contrasts.append(dict(stage=stage,period=period,comparison=desc,
                                  difference=change,paired_mcse=se))
    for (stage,period),df in effects.groupby(['stage','period']):
        j=['initial','later'].index(period)
        df=df.sort_values('world')
        assert df.world.tolist()==list(range(N))
        x=df.effect_pp.to_numpy()
        for i,name in enumerate(LABEL):
            use=PAIR[:,j]==i
            change,se=estimate(x,use)
            values=x.reshape(64,K)[:,use]
            influences.append(dict(stage=stage,period=period,impulse=name,n=values.size,
                     mean_effect_pp=change,mcse_pp=se,p05_pp=np.quantile(values,.05),
                     p95_pp=np.quantile(values,.95),positive=(values>0).mean()))
    return dict(performance=performance,confusion=matrix,class_rates=rates,ordered_pairs=pairs,
        differences=contrasts,interventions=influences,thresholds=tests)

def run(verify=False):
    tables=calculate()
    for name,rows in tables.items():
        csv=pd.DataFrame(rows).to_csv(float_format='%.10g',index=False)
        target=HOME/(name+'.csv')
        if verify:
            if target.read_text()!=csv:
                old=pd.read_csv(target)
                new=pd.read_csv(io.StringIO(csv))
                pd.testing.assert_frame_equal(old,new,check_exact=False,rtol=1e-8,atol=1e-10)
        else:
            target.write_text(csv)
    p=pd.DataFrame(tables['performance'])
    print(p[p.method.eq('historical')].round(4).to_string(index=False))
    print('Verified all seven summary tables.' if verify else 'Wrote all seven summary tables.')
if __name__=='__main__':
    run(verify='--verify' in sys.argv)
