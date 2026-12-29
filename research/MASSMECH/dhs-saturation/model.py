"""Fixed, uncoupled expansion benchmarks for the 33-country WIDE comparison."""
from pathlib import Path
from itertools import product
import hashlib
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import logit, expit, ndtri, ndtr

ROOT=Path(__file__).resolve().parent
STAGES=['primary','secondary','higher']
CALIBRATED=['logit','logit_e0001','logit_e005','logit_quintiles','probit','equal_points','headroom']
MODELS=CALIBRATED+['national','q3','loo_logit','fixed','midpoint_sign','flat','majority','loo_gap']
EPS=.001

def save(data,name):
    data.to_csv(ROOT/(name+'.csv'),index=False,float_format='%.9f')

def transform(x,eps=EPS,probit=False):
    return (ndtri if probit else logit)(eps+(1-2*eps)*x)

def shift(p,s,eps=EPS,probit=False):
    raw=(ndtr if probit else expit)(transform(p,eps,probit)+s)
    return np.clip((raw-eps)/(1-2*eps),0,1)

def solve(p,target,eps=EPS,probit=False,add=False):
    def f(s):
        return np.clip(p+s,0,1) if add else shift(p,s,eps,probit)
    s=brentq(lambda s:f(s).mean()-target,-32.,32.,xtol=1e-14)
    return f(s),s

def sign(delta,cut=0):
    x=round(delta,6)
    if x==0 or abs(x)<cut:return '='
    return 'N' if x<0 else 'W'

def predictions(a):
    out=[]
    # Arrays put the poorer group first. Each calibrated solver sees only a single
    # endpoint scalar. Group-specific outcomes enter scoring after prediction.
    for r in a.itertuples():
        start=np.array([r.bottom0,r.top0])/100
        target=(r.top1+r.bottom1)/200
        delta_year=r.end-r.start
        same=a[(a.iso3!=r.iso3)&(a.stage==r.stage)]
        assert len(same)==32
        mean0=(same.bottom0+same.top0).to_numpy()/200
        mean1=(same.bottom1+same.top1).to_numpy()/200
        spans=(same.end-same.start).to_numpy()
        other_shifts=(transform(mean1)-transform(mean0))/spans
        for key in MODELS:
            d_hat=s=top=bottom=np.nan
            direction=None
            est=None
            if key in ['logit','logit_e0001','logit_e005','probit','equal_points']:
                e={'logit_e0001':.0001,'logit_e005':.005}.get(key,EPS)
                est,s=solve(start,target,e,key=='probit',key=='equal_points')
            elif key=='logit_quintiles':
                q=np.array([r.q1_0,r.q2_0,r.q4_0,r.q5_0])/100
                final,s=solve(q,target)
                est=np.array([final[:2].mean(),final[2:].mean()])
            elif key=='headroom':
                m=start.mean()
                if target>m:
                    s=(target-m)/(1-m);est=start+s*(1-start)
                elif target<m:
                    s=(target-m)/m;est=start*(1+s)
                else: s=0.;est=start.copy()
            elif key in ('national','q3','loo_logit','fixed'):
                if key=='national':s=transform(r.total1/100)-transform(r.total0/100)
                elif key=='q3':s=transform(r.q3_1/100)-transform(r.q3_0/100)
                elif key=='loo_logit':s=np.median(other_shifts)*delta_year
                else:s=.05*delta_year
                est=shift(start,s)
            elif key=='flat':d_hat=0.
            elif key=='loo_gap':
                g=r.top0-r.bottom0
                d_hat=np.clip(g+np.median(same.observed/spans)*delta_year,-100,100)-g
            elif key=='majority':
                balance=np.sign(same.observed).sum()
                direction=sign(balance)
            elif key=='midpoint_sign':
                direction=sign(.5-start.mean())
            else:raise ValueError(key)
            if est is not None:
                bottom,top=est*100
                d_hat=(top-bottom)-(r.top0-r.bottom0)
                if key in CALIBRATED:assert abs(est.mean()-target)<1e-10
            if direction is None:direction=sign(d_hat)
            obs=sign(r.observed)
            out.append(dict(iso3=r.iso3,country=r.country,stage=r.stage,start=r.start,end=r.end,model=key,
                 observed=r.observed,predicted=d_hat,error=d_hat-r.observed,top_hat=top,bottom_hat=bottom,
                 shift=s,actual_dir=obs,predicted_dir=direction,hit=int(direction==obs),
                 actual_start_gap=r.top0-r.bottom0,actual_end_gap=r.top1-r.bottom1,
                 start_mean=100*start.mean(),end_mean=100*target,mean_error=(top+bottom)/2-100*target,
                 boundary_start=int(r.bottom0==0 or r.top0==100),
                 would_narrow_from_midpoints=int(round(abs(target-.5)-abs(start.mean()-.5),9)>0)))
    return pd.DataFrame(out)

def scores(d):
    obs=d.actual_dir.eq('N')
    hat=d.predicted_dir.eq('N')
    err=d.error
    n=len(d)
    ma=err.abs().mean()
    return dict(n=n,hits=d.hit.sum(),accuracy=d.hit.mean(),observed_narrow=obs.sum(),narrow=hat.sum(),
                widen=d.predicted_dir.eq('W').sum(),ties=d.predicted_dir.eq('=').sum(),
                true_narrow=(obs&hat).sum(),false_narrow=(~obs&hat).sum(),
                sensitivity=hat[obs].mean(),specificity=(~hat[~obs]).mean(),
                balanced_accuracy=(hat[obs].mean()+(~hat[~obs]).mean())/2,
                mae=ma,rmse=np.sqrt((err**2).mean()),median_abs_error=err.abs().median() if err.notna().any() else np.nan,
                bias=err.mean(),largest_abs_error=err.abs().max(),mean_level_mae=d.mean_error.abs().mean())

def classify(dir_string):
    return dir_string.replace('=','W')

def summaries(frame):
    simple=[]; patterns=[]; albums=[]; sensitivities=[]; residuals=[]
    for key in MODELS:
        sub=frame[frame.model==key].copy()
        assert len(sub)==99 and sub.iso3.nunique()==33
        dirs=sub.pivot(index='iso3',columns='stage',values='predicted_dir')[STAGES]
        acts=sub.pivot(index='iso3',columns='stage',values='actual_dir')[STAGES]
        prediction=dirs.agg(''.join,axis=1)
        actual=acts.agg(''.join,axis=1)
        cells=prediction.map(classify)
        count=cells.value_counts()
        violations=cells.str.contains('WN')
        pattern=dict(model=key,countries=len(cells),exact=prediction.eq(actual).sum(),
                     same_narrow_set=cells.eq(actual).sum(),ties=prediction.str.contains('=').sum(),
                     violations=violations.sum(),observed_violations=actual.str.contains('WN').sum())
        for s in STAGES:pattern[s+'_narrow']=dirs[s].eq('N').sum()
        for t in product(['W','N'],repeat=3):
            label=''.join(t)
            pattern[label]=count.get(label,0)
        pattern['marginal_counts_match']=int((dirs.eq('N').sum()==acts.eq('N').sum()).all())
        pattern['joint_counts_match']=int(all(pattern[t]==v for t,v in {'WWW':10,'NWW':17,'NNW':4,'NNN':2}.items()))
        patterns.append(pattern)
        for iso in prediction.index:
            albums.append(dict(model=key,iso3=iso,observed=actual[iso],predicted=prediction[iso],
                          exact=int(actual[iso]==prediction[iso]),violation=int(violations[iso])))
        for stage in ['all']+STAGES:
            g=sub if stage=='all' else sub[sub.stage==stage]
            simple.append(dict(model=key,stage=stage,**scores(g)))
            for cut in [1,5]:
                ob=g.observed.map(lambda x:sign(x,cut))
                pdirection=g.predicted_dir.copy() if g.predicted.isna().all() else g.predicted.map(lambda x:sign(x,cut))
                match=ob.eq(pdirection)
                large=ob.ne('=')
                sensitivities.append(dict(model=key,stage=stage,min_pp=cut,n=len(g),observed_large=large.sum(),
                        correct_three_class=match.sum(),correct_on_large=match[large].sum(),
                        sign_correct_on_large=g.hit[large].sum(),sign_accuracy_on_large=g.hit[large].mean()))
            interior=g[g.boundary_start==0]
            residuals.append(dict(model=key,stage=stage,**scores(interior)))
    save(pd.DataFrame(simple),'score')
    save(pd.DataFrame(patterns),'patterns')
    save(pd.DataFrame(albums),'country_patterns')
    save(pd.DataFrame(sensitivities),'thresholds')
    save(pd.DataFrame(residuals),'interior')

def bootstrap(d):
    draws=20000
    rng=np.random.Generator(np.random.PCG64(29122027))
    countries=sorted(d.iso3.unique())
    boot=rng.multinomial(len(countries),[1/len(countries)]*len(countries),size=draws)
    def blocks(key):
        z=d[d.model.eq(key)].groupby('iso3').agg(hit=('hit','mean'),mae=('error',lambda x: x.abs().mean()),
                                               exact=('hit','min')).reindex(countries)
        assert z.hit.notna().all()
        return z
    flat=blocks('flat')
    majority=blocks('majority')
    table=[]
    for model in MODELS:
        b=blocks(model)
        for name,measure in [('direction_advantage_pp',100*(b.hit-majority.hit)),
                            ('accuracy_pct',100*b.hit),('all_three_pct',100*b.exact),
                            ('mae_advantage_pp',flat.mae-b.mae),('mae_pp',b.mae)]:
            if measure.isna().all():continue
            assert not measure.isna().any()
            simulation=boot@measure.to_numpy()/len(countries)
            ll,hh=np.percentile(simulation,[2.5,97.5])
            table.append(dict(model=model,metric=name,countries=len(countries),replicates=draws,
                        estimate=measure.mean(),lo=ll,hi=hh,resample_mean=simulation.mean(),
                        mcse_resample_mean=simulation.std(ddof=1)/np.sqrt(draws)))
    save(pd.DataFrame(table),'resampling')

def run():
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==(ROOT/'protocol.sha256').read_text().split()[0]
    a=pd.read_csv(ROOT/'inputs.csv')
    assert len(a)==99 and a.iso3.nunique()==33 and 'PHL' not in set(a.iso3)
    assert a[['q3_n0','q3_n1','totaln0','totaln1']].ge(50).all().all()
    d=predictions(a)
    save(d,'predictions')
    summaries(d)
    bootstrap(d)
    print(len(d),'model comparisons. All numerical calibration checks passed.')

if __name__=='__main__':run()
