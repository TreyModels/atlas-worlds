"""Generate pattern discrepancies and carry calibration draws into a held-out split."""
from models import *
from scipy.spatial.distance import cdist
import json,sys
THRESHOLDS=[.25,.15,.40]
def groups(x,j):
    masks={'all':np.ones(len(x),bool)}
    if j=='E':
        masks.update(shrinking=x.dageLog.lt(0),high=x.E.ge(90),below50=x.E.lt(50),
            pay_fell=x.dW.lt(0),budget_fell=x.dG.lt(0),budget_cut10=x.dG.le(100*np.log(.90)),
            household_fell=x.dH.lt(0),lower_grew=x.priorStep.gt(0),higher_grew=x.nextStep.gt(0),
            lag_region=x.peer.gt(5),lead_region=x.peer.lt(-5),productivity_grew=x.dY.gt(0),
            wage_jobs_high=x.wage_emp.ge(60),household_rose=x.dH.gt(0),budget_rose=x.dG.gt(0),pay_rose=x.dW.gt(0))
    if j in ['G','W','H','Y']:masks.update(roll_ratio_grew=x.dE.gt(0),roll_ratio_fell=x.dE.lt(0))
    if j=='G':masks.update(family_increase=x.dH.gt(0),output_increase=x.dY.gt(0))
    if j=='H':masks.update(cut=x.dG.lt(0),lower_pay_gap=x.dW.lt(0))
    if j=='Y':masks.update(high_decade_ago=x.pastE.ge(70),low_decade_ago=x.pastE.lt(40))
    return masks
def compile_data(synthetic=False,complete=False):
    a=panel()
    folds=[0,1] if synthetic else [0,1,2]
    test=[2] if synthetic else [3,4]
    a=peers(a,folds)
    fit=a.fold.isin(folds)&a.year.between(2001,2013)
    assess=a.fold.isin(test)&a.year.between(2001,2013) if synthetic else a.fold.isin(test)&a.year.between(2017,2021)
    a=a[(fit|assess)&a[['E','dE','ageLog','dageLog','inc','dinc']].notna().all(axis=1)]
    rows=[];flags=[];elig=[];diagnostics=[]
    for i,s in enumerate(S):
        b=a[a.stage.eq(s)].copy()
        required=[k for k in EXTRA if not ((s=='primary' and k=='priorStep') or (s=='tertiary' and k=='nextStep'))]
        b['complete']=b[required+['urban','fertility','wage_emp']].notna().all(axis=1)
        if complete:b=b[b.complete]
        if min(b.fold.isin(folds).sum(),b.fold.isin(test).sum())<1:
            for j in TARGETS:
                for label in groups(b,j):elig.append([s,j,label,b.fold.isin(folds).sum(),b.fold.isin(test).sum(),0,0,False])
            continue
        tr=b.fold.isin(folds).to_numpy()
        x,F,checks=prepare(b,s,tr,13660+i,check=not synthetic)
        assert not set(x.code[tr])&set(x.code[~tr])
        if not synthetic: assert x.year[tr].max()+3<x.year[~tr].min()
        diagnostics.extend(checks)
        for j in TARGETS:
            observed=x['out'+j].notna().to_numpy()
            design=BASE+['urbanNA','fertilityNA','wage_empNA']
            if j!='E': design=design+[j]
            sel=tr&observed
            masks=groups(x,j)
            for label,mask in masks.items():
                inpat=observed&np.asarray(mask)
                n1,n2=[x.loc[inpat&r,'code'].nunique() for r in [tr,~tr]]
                elig.append([s,j,label,sum(inpat&tr),sum(inpat&~tr),n1,n2,min(n1,n2)>=8])
            if min(x.loc[sel,'code'].nunique(),x.loc[(~tr)&observed,'code'].nunique())<8:continue
            w=weights(x[sel]); y=x['out'+j].to_numpy()
            z=x[design].fillna(0).to_numpy()
            if j!='E':
                lag=x['d'+j]
                z=np.c_[z,lag.fillna(0).to_numpy(),lag.isna().astype(int).to_numpy()]
            base=ridge(scale(z,sel,w),y,sel,w)
            sigma=np.sqrt(w@((y[sel]-base[sel])**2))
            assert np.isfinite(sigma) and sigma>0
            frame=x[['code','region','year','dev','stage','complete','flagged','fold']].copy()
            frame['outcome']=j;frame['actual']=y;frame['base']=base;frame['sigma']=sigma
            frame['u']=(y-base)/sigma
            frame['shared']=np.clip((x.dinc-x.loc[sel,'dinc'].mean())/x.loc[sel,'dinc'].std(),-2,2)
            frame[K]=F[j]
            ix=np.where(observed)[0]
            rows.append(frame.iloc[ix])
            flags.append(pd.DataFrame(masks).iloc[ix])
    audit=pd.DataFrame(elig,columns=['stage','outcome','pattern','train_rows','test_rows','train_systems','test_systems','used'])
    if not rows:return None,None,audit,pd.DataFrame(diagnostics)
    return pd.concat(rows,ignore_index=True),pd.concat(flags,ignore_index=True).fillna(False).astype(bool),audit,pd.DataFrame(diagnostics)

def moments(a,flag,audit,train):
    # Each system enters once per eligible moment. Preserve the system-level contributions.
    valid=audit[audit.used]
    subset=a['dev'].eq(train)
    codes=sorted(a.code[subset].unique()); ids={v:i for i,v in enumerate(codes)}
    res=[]
    for p in valid.itertuples():
        idx=subset&a.stage.eq(p.stage)&a.outcome.eq(p.outcome)&flag[p.pattern]
        x=a.loc[idx,['code','u','shared','actual','base','sigma']+K]
        s=x.groupby('code').mean()
        n=len(s); assert n>=8
        means=s.mean()
        at=np.array([ids[c] for c in s.index])
        err=np.zeros(len(codes)); codescale=np.zeros(len(codes))
        err[at]=(s.u-s.u.mean())/np.sqrt(n*(n-1))
        codescale[at]=1/n
        res.append(dict(mean=means,err=err,n=n,codescale=codescale))
    mu=pd.DataFrame([r['mean'] for r in res]).reset_index(drop=True)
    err=np.stack([r['err'] for r in res])
    return dict(x=mu[K].to_numpy(),y=mu.u.to_numpy(),se=np.linalg.norm(err,axis=1),
        raw=mu.actual.to_numpy(),base=mu.base.to_numpy(),scale=mu.sigma.to_numpy(),shared=mu.shared.to_numpy(),
        err=err,codescale=np.stack([r['codescale'] for r in res]),codes=codes)

def limit(m,floor):return np.maximum(floor,2*m['se'])
def rms(v):return np.sqrt(np.mean(v**2,axis=-1))
def evaluate(m,v,model,threshold):
    t=THETA[model]
    pred=t@m['x'].T
    test=t@v['x'].T
    delta=pred-m['y']
    take=np.max(np.abs(delta)/limit(m,threshold),axis=1)<=1
    carry=np.all(np.abs(test-v['y'])<=limit(v,threshold),axis=1)
    survivor=take&carry
    if not take.any():
        chosen=t[np.argmin(rms(delta))]
    else:chosen=t[take].mean(axis=0)
    discrepancy=v['x']@chosen-v['y']
    passed=np.abs(discrepancy)<=limit(v,threshold)
    summary=dict(model=model,floor=threshold,draws=len(t),training_pass=take.sum(),joint_pass=survivor.sum(),
        test_patterns=len(passed),test_hits=passed.sum(),training_fallback=not take.any(),training_rms=rms(m['x']@chosen-m['y']),
        test_rms=rms(discrepancy),max_standardized_miss=np.abs(discrepancy).max())
    return summary,take,carry,chosen
def one_synthetic(m,v,yy,zz,model):
    # A full Monte Carlo filter and averaging for every artificial training panel.
    t=THETA[model]; lim=limit(m,.25)
    z=t@m['x'].T
    dist=cdist(yy/lim,z/lim,'chebyshev')
    keep=dist<=1
    eligible=keep.sum(1)
    fresh=keep.astype(float)@t/np.maximum(1,eligible[:,None])
    bad=eligible==0
    if bad.any():fresh[bad]=t[cdist(yy[bad],z,'sqeuclidean').argmin(1)]
    diff=fresh@v['x'].T-zz
    return rms(diff),(np.abs(diff)<=limit(v,.25)).all(1)&(~bad)
def recovery():
    a,f,q,_=compile_data(True)
    save(q,'recovery_support')
    m= moments(a,f,q,True); v=moments(a,f,q,False)
    assert not set(m['codes'])&set(v['codes'])
    rng=np.random.default_rng(290613)
    n=500
    results=[];details=[]
    for condition in ['quiet','weak','strong','common']:
        # The calibration and test labels are shared; all noise draws are separate across the disjoint systems.
        # For exact models use no noise. Two strength ranges with clustered noise and one misspecified shock.
        lo,hi=(.04,.20) if condition=='weak' else (.32,.60)
        amplitudes=rng.uniform(lo,hi,size=(n,len(K)))
        obs=[]
        for b in [m,v]:
            wild=rng.choice([-1.,1.],size=(n,len(b['codes'])))@b['err'].T
            measurement=rng.normal(0,.25,(n,len(b['codes'])))@b['codescale'].T
            shock=.32*b['shared'] if condition=='common' else 0.
            obs.append(np.zeros_like(wild) if condition=='quiet' else wild+measurement+shock)
        for truth in MAIN:
            value=amplitudes*np.isin(K,MODELS[truth])[None,:]
            ys,yt=[value@b['x'].T+noise for b,noise in zip([m,v],obs)]
            fits=[one_synthetic(m,v,ys,yt,name) for name in MAIN]
            loss=np.stack([r[0] for r in fits],axis=1)
            ok=np.stack([r[1] for r in fits],axis=1)
            unique=ok.sum(1)==1
            pred=np.where(unique,np.array(MAIN)[ok.argmax(1)],'abstain')
            winner=np.array(MAIN)[loss.argmin(1)]
            for k in MAIN+['abstain']:
                r=np.mean(pred==k)
                results.append(dict(condition=condition,truth=truth,choice=k,histories=n,identified=int((pred==k).sum()),
                    rate=r,mcse=np.sqrt(r*(1-r)/n),closest=int((winner==k).sum()),compatible=int(ok[:,MAIN.index(k)].sum()) if k in MAIN else 0))
            details.append(dict(condition=condition,truth=truth,no_fit=(ok.sum(1)==0).sum(),multiple=(ok.sum(1)>1).sum(),single=unique.sum()))
    save(pd.DataFrame(results),'confusion');save(pd.DataFrame(details),'abstentions')
    dat=pd.DataFrame(results);checks=[]
    for model in MAIN:
        h=dat[dat.choice.eq(model)]
        for c in ['weak','strong','common','quiet']:
            d=h[h.condition==c]
            detect=d[d.truth==model].rate.iloc[0]
            worst=d[d.truth!=model].rate.max()
            checks.append(dict(model=model,condition=c,detection=detect,worst_false_positive=worst,
                nearest_recovery=d[d.truth==model].closest.iloc[0]/n,adequate=detect>=.70 and worst<=.10))
    save(pd.DataFrame(checks),'recovery')
    print('Synthetic patterns',len(m['y']),len(m['codes']),len(v['codes']))
    print(pd.DataFrame(checks).query("model=='motor'").to_string(index=False))

def assess(complete=False):
    import warnings
    warnings.filterwarnings('ignore',category=FutureWarning)
    prefix='complete_' if complete else ''
    a,f,readiness,checks=compile_data(False,complete)
    save(readiness,prefix+'support')
    if a is None or not readiness.used.any():
        print('Abstain for lack of support',prefix)
        return
    if not complete:save(checks,'donor_check')
    m=moments(a,f,readiness,True)
    v=moments(a,f,readiness,False)
    patterns=readiness[readiness.used].reset_index(drop=True)
    summaries=[]; details=[]; parameters=[]; designs=[]
    test=a[~a.dev].copy()
    design_matrix=test[K].to_numpy().copy()
    test=test.rename(columns={j:'input_'+j for j in K})
    for name,t in THETA.items():
        for floor in THRESHOLDS:
            row,ok,carry,val=evaluate(m,v,name,floor);summaries.append(row)
            if floor==.25:
                test[name]=test.base+test.sigma*(design_matrix@val)
                tab=patterns.copy()
                tab['model']=name
                for l,d in [('train',m),('test',v)]:
                    tab[l+'_actual']=d['raw'];tab[l+'_predicted']=d['base']+d['scale']*(d['x']@val)
                    tab[l+'_tolerance']=d['scale']*limit(d,floor)
                    tab[l+'_hit']=abs(tab[l+'_actual']-tab[l+'_predicted'])<=tab[l+'_tolerance']
                    tab[l+'_residual_sd_units']=d['x']@val-d['y']
                details.append(tab)
                table=pd.DataFrame(t,columns=K)
                table['model']=name;table['draw']=np.arange(len(table))
                table['train_ok']=ok;table['test_ok']=carry
                table['train_rms']=rms(t@m['x'].T-m['y']); table['test_rms']=rms(t@v['x'].T-v['y'])
                table['train_hits']=(np.abs(t@m['x'].T-m['y'])<=limit(m,floor)).sum(1)
                table['test_hits']=(np.abs(t@v['x'].T-v['y'])<=limit(v,floor)).sum(1)
                designs.append(table)
                for k in MODELS[name]:
                    j=K.index(k)
                    for scope,idx in [('train',ok),('both',ok&carry),('failed_training',~ok)]:
                        r=t[idx,j]
                        rec=dict(model=name,term=k,scope=scope,n=len(r),used=val[j])
                        if len(r)>0:rec.update(zip(['min','q10','median','q90','max'],np.quantile(r,[0,.1,.5,.9,1.])))
                        parameters.append(rec)
    save(pd.DataFrame(summaries),prefix+'scores')
    save(pd.concat(details),prefix+'patterns')
    save(pd.DataFrame(parameters),prefix+'strengths')
    import gzip
    (R/(prefix+'draws.csv.gz')).write_bytes(gzip.compress(pd.concat(designs).to_csv(index=False,float_format='%.8g').encode(),mtime=0))
    save(test,prefix+'predictions')
    pooled=[]; paired=[];rng=np.random.default_rng(309612)
    for (s,j),group in test.groupby(['stage','outcome']):
        choices=list(MODELS)
        g=group.copy();g['period']=np.where(g.year<=2019,'2017-19','2020-21')
        g['zero']=0.
        for sub in ['all','period','region']:
            for label,b in ([('all',g)] if sub=='all' else g.groupby(sub)):
                err=b[choices+['zero']].sub(b.actual,axis=0).abs().groupby(b.code).mean()
                d=dict(stage=s,outcome=j,group=sub,part=label,systems=len(err),rows=len(b))
                if len(err)>=8:d.update(err.mean().to_dict())
                pooled.append(d)
                if sub=='all' and j=='E' and len(err)>=8:
                    # Positive gain indicates smaller error with the motor than comparator.
                    sim=rng.integers(0,len(err),(10000,len(err)))
                    for k in MAIN[:-1]:
                        gain=(err[k]-err.motor).to_numpy()
                        l,h=np.quantile(gain[sim].mean(1),[.025/12,1-.025/12])
                        paired.append(dict(stage=s,reference=k,systems=len(err),rows=len(b),gain=gain.mean(),
                            wins=(gain>0).sum(),losses=(gain<0).sum(),lower=l,upper=h))
    save(pd.DataFrame(pooled),prefix+'mae')
    if paired: save(pd.DataFrame(paired),prefix+'paired')
    print(prefix,'patterns',len(patterns))
    print(pd.DataFrame(summaries).query('floor==.25')[['model','training_pass','joint_pass','test_hits','test_rms']].to_string(index=False))
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='recover':recovery()
    elif mode=='evaluate':
        if not (R/'recovery.csv').exists():raise SystemExit('Run recovery before the historical evaluation')
        assess()
        assess(True)
    else: raise ValueError(mode)
