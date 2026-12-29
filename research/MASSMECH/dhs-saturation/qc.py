"""Independent aggregate replay plus an endpoint swap challenge to the production model."""
from pathlib import Path
from math import sqrt, isclose, log, exp
from statistics import mean, median, NormalDist
from collections import Counter, defaultdict
import csv, hashlib, sys

ROOT=Path(__file__).resolve().parent
KEYS=['primary','secondary','higher']
HASH='df6a56115f2353f224ac163d85d8045d361deff62318a5cb882009b6cfb487d8'
def rows(path):
    with path.open(newline='',encoding='utf8') as stream:
        yield from csv.DictReader(stream)
def check(x,y,atol=2e-7):
    if not isclose(x,y,abs_tol=atol,rel_tol=0):
        raise AssertionError((x,y))
def sign(x,tol=1e-9):
    return 'N' if x< -tol else ('W' if x>tol else '=')
def select(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=HASH:
        raise ValueError('Expected the published DHS/WIDE cells.csv')
    countries=defaultdict(lambda:defaultdict(dict))
    for r in rows(path):
        iso=r['iso3']; y=int(r['year']); k=r['metric']
        if k not in KEYS or iso=='PHL' or not r['minimum_count'] or float(r['minimum_count'])<50: continue
        assert k not in countries[iso][y]
        a=(float(r['q1'])+float(r['q2']))/200
        b=(float(r['q4'])+float(r['q5']))/200
        check(100*a,float(r['bottom'])); check(100*b,float(r['top'])); check(100*(b-a),float(r['gap']))
        countries[iso][y][k]=a,b
    out={}
    for iso,years in countries.items():
        valid=sorted(t for t,r in years.items() if len(r)==3)
        if len(valid)<2:continue
        s,e=valid[0],valid[-1]
        for k in KEYS:
            a,b=years[s][k]; c,d=years[e][k]
            assert 0<=a<b<=1
            out[iso,k]=(s,e,a,b,c,d)
    assert len(out)==99
    return out

def common_log_odds(a,b,m):
    # Starting poorer/richer rates a,b and final midpoint m. No final
    # wealth contrast appears in this expression. Stable even when a=0.
    z=(b-a)/(a+b-2*a*b)
    h=4*m*(1-m)
    gap=z*h/(1+sqrt(max(0,1-z*z*h)))
    return m-gap/2,m+gap/2

def probit(a,b,m):
    # Invert for the gap at fixed m, preserving the probit distance.
    N=NormalDist(); target=N.inv_cdf(b)-N.inv_cdf(a)
    lo,hi=0.,2*min(m,1-m)
    for _ in range(65):
        gap=(lo+hi)/2
        if m+gap/2>=1 or m-gap/2<=0 or N.inv_cdf(m+gap/2)-N.inv_cdf(m-gap/2)>target:
            hi=gap
        else:
            lo=gap
    return m-gap/2,m+gap/2

def clip(p,eps): return min(max(eps,p),1-eps)
def logit(p): return log(p/(1-p))
def sigmoid(x):return 1/(1+exp(-x))

def f(p,e=.001): return e+(1-2*e)*p
def F(p,e=.001): return logit(f(p,e))
def G(z,e=.001): return clip((sigmoid(z)-e)/(1-2*e),0.)
def analytic(a,b,m,e=.001,curve=common_log_odds):
    lo,hi=curve(f(a,e),f(b,e),f(m,e))
    # If one inverse-transformed endpoint exceeds [0,1], the other
    # is determined by the midpoint. Both cases truncate the gap.
    radius=min((hi-lo)/(2*(1-2*e)),m,1-m)
    return m-radius,m+radius

def project(cases,side):
    results={}
    for (iso,k),(s,t,a,b,c,d) in cases.items():
        duration=t-s
        initial=(a+b)/2
        m=(c+d)/2
        obs=100*((d-c)-(b-a))
        def store(model,X,Y):
            if X is None: return
            assert min(X,Y)>=-1e-12 and max(X,Y)<=1+1e-12
            results[model,iso,k]=(obs,100*((Y-X)-(b-a)),X*100,Y*100)
        for e,model in [(.001,'logit'),(.0001,'logit_e0001'),(.005,'logit_e005')]:
            x,y=analytic(a,b,m,e=e)
            check((x+y)/2,m)
            if x>1e-10 and y<1-1e-10: check(F(x,e)-F(a,e),F(y,e)-F(b,e))
            store(model,x,y)
        store('probit',*analytic(a,b,m,curve=probit))
        radius=min((b-a)/2, m,1-m)
        store('equal_points',m-radius,m+radius)
        # In expansion scale the unserved proportion. In contraction scale participation.
        prop=(1-m)/(1-initial) if m>=initial else m/initial
        radius=(b-a)*prop/2
        store('headroom',m-radius,m+radius)
        others=[v for (country,stage),v in cases.items() if k==stage and country!=iso]
        assert len(others)==32
        shifts=[(F((c0+d0)/2)-F((a0+b0)/2))/(t0-s0) for s0,t0,a0,b0,c0,d0 in others]
        slopes=[((d0-c0)-(b0-a0))/(t0-s0) for s0,t0,a0,b0,c0,d0 in others]
        for model,shift in [('loo_logit',median(shifts)*duration),('fixed',.05*duration)]:
            store(model,G(F(a)+shift),G(F(b)+shift))
        store('flat',a,b)
        def delta(model,val):
            results[model,iso,k]=(obs,val,None,None)
        delta('loo_gap',100*(max(-1,min(1,(b-a)+median(slopes)*duration))-(b-a)))
        delta('majority',1 if median(slopes)>0 else -1)
        delta('midpoint_sign',1 if initial<.5 else -1 if initial>.5 else 0)
        if not side:continue
        row=side[iso,k]
        for m0,prefix in [('national','total'),('q3','q3_')]:
            v0,v1=row[prefix+'0'],row[prefix+'1']
            if v0 and v1:
                h=F(float(v1)/100)-F(float(v0)/100)
                store(m0,G(F(a)+h),G(F(b)+h))
        # Common shift on the four distinct quintiles. Fixed-point only
        # for this check, using safeguarded Newton iteration.
        z=[F(float(row['q'+q+'_0'])/100) for q in '1245']
        shift=0.; left,right=-60.,60.
        for _ in range(100):
            ps=[G(v+shift) for v in z]; residual=mean(ps)-m
            if abs(residual)<1e-13: break
            if residual>0:right=shift
            else:left=shift
            slope=sum(sigmoid(v+shift)*(1-sigmoid(v+shift)) for v,q in zip(z,ps) if 0<q<1)/3.992
            new=shift-residual/slope if slope else float("inf")
            shift=new if left<new<right else (left+right)/2
        check(mean(ps),m)
        store('logit_quintiles',mean(ps[:2]),mean(ps[2:]))
    return results

def published(path, side):
    """Optional independent check of 198 endpoint rows, each with six published rates."""
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
    fields=['comp_prim_1524','comp_upsec_2029','comp_higher_2yrs_2529']
    need={(iso,int(side[iso,'primary'][name])):i for iso,k in side for i,name in enumerate(['start','end'])}
    seen=set()
    with path.open(encoding='latin1',newline='') as inp:
        for r in csv.DictReader(inp):
            if r['survey']!='DHS' or r['category'] not in ('Wealth','Total'):continue
            iso=r['iso_code']; year=int(float(r['year']))
            if (iso,year) not in need: continue
            i=need[iso,year]
            col='total' if r['category']=='Total' else 'q'+r['wealth'][-1]+'_'
            for k,field in zip(KEYS,fields):
                name=(iso,year,col,k)
                assert name not in seen
                seen.add(name)
                check(float(r[field+'_m'])*100,float(side[iso,k][col+str(i)]))
                assert float(r[field+'_no'])>=50
    assert len(seen)==33*3*2*6
    print('Confirmed',len(seen),'published rates and cell count thresholds.')

def inputs(cases):
    side={(r['iso3'],r['stage']):r for r in rows(ROOT/'inputs.csv')}
    assert set(side)==set(cases)
    for key,(s,t,a,b,c,d) in cases.items():
        r=side[key]; assert (s,t)==(int(r['start']),int(r['end']))
        for name,value in zip(['bottom0','top0','bottom1','top1','observed'],[a,b,c,d,(d-c)-(b-a)]):
            check(float(r[name]),100*value)
    return side

def check_property(cases,results,side):
    # Counterfactual input swap fixes the endpoint midpoint while reversing
    # the contrast. Calibrated group predictions must not change.
    swapped={key:(s,t,a,b,d,c) for key,(s,t,a,b,c,d) in cases.items()}
    other=project(swapped,side)
    for model,iso,k in results:
        if model.startswith('loo') or model=='majority':continue
        check(results[model,iso,k][1],other[model,iso,k][1])
    for (iso,k),(s,t,a,b,c,d) in cases.items():
        _,pred,lo,hi=results['logit',iso,k]
        assert 0<lo<hi<100
        contrast=abs(a+b-1)-abs(c+d-1)
        assert sign(contrast)==sign(round(pred,6))
        check((lo+hi)/2,50*(c+d))
    print('Verified common logit sign identity for all strict interior solutions.')

def summarize(results):
    cases=sorted(set(c for m,c,k in results))
    out={}
    for model in sorted(set(m for m,c,k in results)):
        patterns=Counter(); exact=0
        for iso in cases:
            obs=''.join(sign(round(results[model,iso,k][0],6))for k in KEYS)
            pred=''.join(sign(round(results[model,iso,k][1],6))for k in KEYS)
            exact+=int(obs==pred)
            patterns[pred.replace('=','W')]+=1
        for stage in KEYS+['all']:
            vals=[(round(o,6),p) for (m,c,k),(o,p,*_) in results.items() if model==m and stage in [k,'all']]
            hits=sum(sign(o)==sign(round(p,6)) for o,p in vals)
            out[model,stage]=dict(n=len(vals),hits=hits,narrow=sum(round(p,6)<0 for _,p in vals),
                mae=mean(abs(o-p)for o,p in vals), rmse=sqrt(mean((o-p)**2 for o,p in vals)),
                exact=exact,patterns=patterns,violations=sum(n for code,n in patterns.items() if 'WN' in code))
    return out
DIRECTION_ONLY={'midpoint_sign','majority'}
def verify_frames(cases,results):
    from itertools import product
    seen=set()
    for r in rows(ROOT/'predictions.csv'):
        key=r['model'],r['iso3'],r['stage']; model,c,k=key
        assert key not in seen
        seen.add(key)
        o,p,x,y=results[key]
        s,t,a,b,g,h=cases[c,k]
        assert (int(r['start']),int(r['end']))==(s,t)
        check(o,float(r['observed']))
        assert r['actual_dir']==sign(round(o,6)) and r['predicted_dir']==sign(round(p,6))
        assert int(r['hit'])==(sign(round(o,6))==sign(round(p,6)))
        if model not in DIRECTION_ONLY:
            check(p,float(r['predicted']));check(p-o,float(r['error']))
        else: assert r['predicted']==r['error']==''
        if model not in DIRECTION_ONLY|{'flat','loo_gap'}:
            check(x,float(r['bottom_hat']));check(y,float(r['top_hat']))
    assert set(results)==seen
    summaries=summarize(results)
    for r in rows(ROOT/'patterns.csv'):
        m=r['model']; p=summaries[m,'all']
        assert int(r['exact'])==p['exact'] and int(r['violations'])==p['violations']
        for tag in product('NW',repeat=3):
            name=''.join(tag)
            assert p['patterns'][name]==int(r[name])
    for filename in ['score','interior']:
        for r in rows(ROOT/(filename+'.csv')):
            m=r['model']; k=r['stage']
            active=[(o,p) for (model,country,stage),(o,p,_,_) in results.items() if model==m
                    and k in ('all',stage) and (filename=='score' or cases[country,stage][2]>0)]
            errors=[p-o for o,p in active]
            assert len(active)==int(r['n'])
            assert int(r['hits'])==sum(sign(round(x,6))==sign(round(y,6)) for x,y in active)
            assert int(r['narrow'])==sum(round(y,6)<0 for x,y in active)
            assert int(r['true_narrow'])==sum(round(y,6)<0 and round(x,6)<0 for x,y in active)
            if m not in DIRECTION_ONLY:
                for name,num in [('mae',mean(abs(x)for x in errors)),('rmse',sqrt(mean(x*x for x in errors))),
                        ('median_abs_error',median(abs(x)for x in errors)),('bias',mean(errors)),
                        ('largest_abs_error',max(abs(x)for x in errors))]:
                    check(float(r[name]),num)
    for r in rows(ROOT/'thresholds.csv'):
        m=r['model']; k=r['stage']; cut=float(r['min_pp'])
        active=[(round(o,6),round(p,6)) for (model,country,stage),(o,p,_,_) in results.items() if model==m and k in ('all',stage)]
        large=[(o,p) for o,p in active if abs(o)>=cut]
        assert int(r['observed_large'])==len(large)
        assert int(r['sign_correct_on_large'])==sum(sign(o)==sign(p) for o,p in large)
        assert int(r['correct_on_large'])==sum(sign(o)==sign(p) and (m in DIRECTION_ONLY or abs(p)>=cut) for o,p in large)
    print('Verified',len(seen),'direction and country predictions, scores and thresholds.')

def verify_sampling(results):
    import numpy as np
    codes=sorted(set(c for _,c,_ in results))
    B=20000
    rng=np.random.Generator(np.random.PCG64(29122027))
    boot=rng.multinomial(len(codes),np.ones(len(codes))/len(codes),size=B)
    assert np.all(boot.sum(axis=1)==33)
    # Recover each country's score independently before applying the
    # prescribed count weights to all three stages as one block.
    metrics={}
    for m in set(key[0] for key in results):
        hits=[]; errors=[]
        for c in codes:
            v=[results[m,c,k] for k in KEYS]
            hits.append([int(sign(round(x,6))==sign(round(y,6))) for x,y,_,_ in v])
            errors.append([abs(y-x)for x,y,_,_ in v])
        metrics[m,'accuracy_pct']=100*np.mean(hits,axis=1)
        metrics[m,'all_three_pct']=100*np.min(hits,axis=1)
        metrics[m,'mae_pp']=np.mean(errors,axis=1)
    count=0
    for r in rows(ROOT/'resampling.csv'):
        model,metric=r['model'],r['metric']
        assert int(r['replicates'])==B and int(r['countries'])==33
        if metric=='mae_advantage_pp':
            values=metrics['flat','mae_pp']-metrics[model,'mae_pp']
        elif metric=='direction_advantage_pp':
            values=metrics[model,'accuracy_pct']-metrics['majority','accuracy_pct']
        else:
            values=metrics[model,metric]
        sim=(values*boot).sum(axis=1)/33
        lo,hi=np.quantile(sim,[.025,.975])
        for col,num in [('estimate',values.mean()),('lo',lo),('hi',hi),('resample_mean',sim.mean()),
                        ('mcse_resample_mean',sim.std(ddof=1)/sqrt(B))]:
            check(float(r[col]),num)
        count+=1
    assert count==71
    print('Verified',count,'paired resampling summaries using',B,'whole-country draws.')

def challenge():
    # Import only after the independent calculations have finished.
    # Reverse the final wealth assignments at all stages in every country.
    import numpy as np
    import pandas as pd
    from model import predictions
    original=pd.read_csv(ROOT/'inputs.csv')
    swapped=original.copy()
    for x,y in [('top1','bottom1'),('q1_1','q5_1'),('q2_1','q4_1')]:
        swapped[x],swapped[y]=original[y],original[x]
    swapped['observed']=swapped.top1-swapped.bottom1-swapped.top0+swapped.bottom0
    assert (abs(swapped.observed-original.observed)>1e-7).any()
    keys=['model','iso3','stage']
    def product(frame):
        out=predictions(frame)
        # The majority and LOO gap rules use other countries' observed
        # contrasts, so swapping all countries must be allowed to change them.
        return out[~out.model.isin(['majority','loo_gap'])].set_index(keys).sort_index()
    a,b=product(original),product(swapped)
    assert a.index.equals(b.index) and a.predicted_dir.equals(b.predicted_dir)
    np.testing.assert_allclose(a.predicted,b.predicted,rtol=0,atol=1e-7,equal_nan=True)
    print('Passed production-model endpoint swap challenge.')

def run():
    path=Path(sys.argv[1]).expanduser() if len(sys.argv)>1 else ROOT.parent/'dhs-wealth-transitions/wide/cells.csv'
    cases=select(path)
    side=inputs(cases)
    if len(sys.argv)>2:published(Path(sys.argv[2]).expanduser(),side)
    results=project(cases,side)
    check_property(cases,results,side)
    verify_frames(cases,results)
    verify_sampling(results)
    challenge()
    print('All checks passed.')

if __name__=='__main__':run()
