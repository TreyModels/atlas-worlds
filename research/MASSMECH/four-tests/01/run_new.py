"""Paper 01: execute PROTOCOL.md. Only aggregate rates, bases and prior DHS results."""
from pathlib import Path
from hashlib import sha256
import numpy as np
import pandas as pd
from scipy.special import logit, expit, ndtri
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'results'
OUT.mkdir(exist_ok=True)
for filename, digest in {
    'PROTOCOL.md':'62c3bb0488a7f707907c77f53fa95413c447385959db68a22c2f63963f37e35c',
    'inputs/mics.csv':'762109306083135e8e6a533ae36abea4fd3d354b8fc358a72dc51038d25ef6ff',
    'inputs/changes.csv':'d5035ea647e3f08047e83dda29fefdfae0e5335c51f96308d02874973db33785'
}.items():
    assert sha256((ROOT/filename).read_bytes()).hexdigest()==digest, filename

def save(name, rows):
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT/(name+'.csv'),index=False,float_format='%.12g')
    return frame

raw = pd.read_csv(ROOT/'inputs/mics.csv')
assert raw.survey.eq('MICS').all() and raw.category.eq('Wealth').all()
assert (raw.year%1==0).all() and raw.iso_code.notna().all()
raw['year']=raw.year.astype(int)
dhs=pd.read_csv(ROOT/'inputs/changes.csv')
assert len(dhs)==99 and dhs.iso3.nunique()==33 and not dhs.iso3.eq('PHL').any()
old=set(dhs.iso3)
codes=dict(primary='prim_1524',lower='lowsec_1524',secondary='upsec_2029',higher='higher_2yrs_2529')
Q=[1,2,4,5]

# Programme-specific wave screen. A row without an indicator estimate is not a duplicate estimate.
def screen():
    records=[]
    for (iso,year),w in raw.groupby(['iso_code','year']):
        for stage,code in codes.items():
            m,n='comp_'+code+'_m','comp_'+code+'_no'
            record=dict(iso=iso,country=w.country.iloc[0],year=year,overlap=iso in old,stage=stage)
            issues=['discovery'] if iso=='PHL' else []
            for q in Q:
                c=w[w.wealth.eq('Quintile '+str(q)) & w[m].notna()]
                if len(c)!=1:
                    issues.append(('missing' if not len(c) else 'ambiguous')+str(q))
                    continue
                p,b=c[[m,n]].iloc[0]
                assert 0<=p<=1
                record[f'q{q}'],record[f'n{q}']=p,b
                if not b>=50: issues.append('base'+str(q))
            records.append(dict(**record,screen='|'.join(issues) or 'eligible'))
    df=save('waves',records)
    ok=df[df.screen.eq('eligible')].copy()
    ok['min_base']=ok[[f'n{q}' for q in Q]].min(axis=1)
    ok['poor']=(ok.q1+ok.q2)/2
    ok['rich']=(ok.q4+ok.q5)/2
    prim,low=(ok[ok.stage.eq(s)].set_index(['iso','year']) for s in ['primary','lower'])
    joined=prim.join(low,lsuffix='_P',rsuffix='_L',how='inner')
    valid=pd.Series(True,index=joined.index)
    for q in Q:
        valid &= joined[f'n{q}_P'].eq(joined[f'n{q}_L']) & joined[f'q{q}_P'].ge(joined[f'q{q}_L'])
    joined['nested_matching_bases']=valid
    joined['positive_primary']=(joined.poor_P>0)&(joined.rich_P>0)
    save('joint_waves',joined.reset_index())
    joint=joined[valid & joined.positive_primary].reset_index()
    sets={s:ok[ok.stage.eq(s)] for s in codes}
    sets['base100']=sets['secondary'][sets['secondary'].min_base>=100]
    sets['joint']=joint
    roster=raw[['iso_code','country']].drop_duplicates('iso_code').rename(columns={'iso_code':'iso'})
    for key,a in sets.items():
        roster[key]=roster.iso.map(a.groupby('iso').size()).fillna(0).astype(int)
    roster['overlap']=roster.iso.isin(old)
    roster['timing']=roster.joint>=3
    save('coverage',roster)
    return sets

def H(p): return logit(.001+.998*p)
def shift(p,s): return np.clip((expit(H(p)+s)-.001)/.998,0,1)
def gap(a): return 100*(a[...,1]-a[...,0])
def annual(iso,stage):
    t=dhs[dhs.iso3.ne(iso)&dhs.stage.eq(stage)]
    assert len(t)==33-int(iso in old)
    return np.median(t.absolute_pp/(t.end-t.start))

def compare(p,r,u,v):
    if min(p,r,u,v)<=0 or max(p,r,u,v)>=1: return dict(interior=False)
    success=np.log((v/u)/(r/p))
    failure=np.log(((1-u)/(1-v))/((1-p)/(1-r)))
    odds=logit(v)-logit(u)-logit(r)+logit(p)
    assert abs(odds-success-failure)<1e-10
    return dict(interior=True,d_logOR=odds,d_log_completion=success,d_log_noncompletion=failure,
                d_probit=ndtri(v)-ndtri(u)-ndtri(r)+ndtri(p))

def score(sets):
    rows=[]
    for variant in [*codes,'base100','outer']:
        stage=variant if variant in codes else 'secondary'
        for iso,w in sets['secondary' if variant=='outer' else variant].groupby('iso'):
            if len(w)<2: continue
            a,b=w.iloc[0],w.iloc[-1]
            cols=['q1','q5'] if variant=='outer' else ['poor','rich']
            x,y=(i[cols].to_numpy(dtype=float) for i in [a,b])
            span=b.year-a.year
            assert span>0
            delta=gap(y)-gap(x)
            forecasts={'fixed':gap(shift(x,.05*span))-gap(x),'persist':0.0}
            if stage!='lower':
                forecasts['drift']=np.clip(gap(x)+span*annual(iso,stage),-100,100)-gap(x)
            # Accounting uses the observed mean and never enters forecast construction.
            s=brentq(lambda s:shift(x,s).mean()-y.mean(),-32,32,xtol=1e-14)
            fitted=shift(x,s)
            assert abs(fitted.mean()-y.mean())<1e-10
            row=dict(variant=variant,iso=iso,country=a.country,overlap=iso in old,start=a.year,end=b.year,
                     base=min(a.min_base,b.min_base),p0=x[0],r0=x[1],p1=y[0],r1=y[1],low=x[0]<.05,
                     gap0=gap(x),gap1=gap(y),actual=delta,**compare(*x,*y),
                     shift=s,implied=gap(fitted)-gap(x),departure=gap(y)-gap(fitted))
            for key,f in forecasts.items():
                row[key]=f
                row[key+'_error']=f-delta
                row[key+'_abs']=abs(f-delta)
                row[key+'_hit']=np.sign(round(f,6))==np.sign(round(delta,6))
                if key!='fixed': row['win_vs_'+key]=int(np.sign(round(abs(f-delta)-row['fixed_abs'],9)))
            rows.append(row)
    data=save('predictions',rows)
    main=data[data.variant.eq('secondary')].copy()
    samples={k:w for k,w in data.groupby('variant')}
    samples.update(low=main[main.low],other=main[~main.low],outside=main[~main.overlap])
    score_rows=[]
    for key,w in samples.items():
        rec=dict(sample=key,n=len(w),overlap=w.overlap.sum(),wider=(w.actual>0).sum(),
                 below_model=(w.departure<0).sum(),mean_departure=w.departure.mean(),
                 median_departure=w.departure.median(),mean_abs_departure=w.departure.abs().mean())
        for method in ['fixed','persist','drift']:
            if not w[method].notna().any(): continue
            rec[method+'_MAE']=w[method+'_abs'].mean()
            rec[method+'_bias']=w[method+'_error'].mean()
            rec[method+'_hits']=int(w[method+'_hit'].astype(bool).sum())
            if method!='fixed':
                rec[method+'_wins_for_fixed']=(w['win_vs_'+method]>0).sum()
                rec[method+'_ties']=(w['win_vs_'+method]==0).sum()
        score_rows.append(rec)
    print(save('scores',score_rows).round(3).to_string(index=False))
    assert len(main)>0
    rng=np.random.Generator(np.random.PCG64(290101))
    ids=rng.integers(0,len(main),size=(20000,len(main)))
    intervals=[]
    for method in ['persist','drift']:
        loss=(main.fixed_abs-main[method+'_abs']).to_numpy()
        draws=loss[ids].mean(axis=1)
        limits=np.percentile(draws,[1.25,98.75])
        mcse=np.std(np.percentile(draws.reshape(20,-1),[1.25,98.75],axis=1),axis=1,ddof=1)/np.sqrt(20)
        intervals.append(dict(comparator=method,n=len(loss),difference=loss.mean(),lo=limits[0],hi=limits[1],
                              batch_mcse_lo=mcse[0],batch_mcse_hi=mcse[1]))
    paired=pd.DataFrame(intervals)
    paired['joint_gain']=(len(main)>=10 and (paired.hi<0).all())
    print(save('paired',paired))
    return main,samples

def distributions(samples):
    original=[]
    for t in dhs[dhs.stage.eq('secondary')].itertuples():
        info=compare(t.bottom0/100,t.top0/100,t.bottom1/100,t.top1/100)
        if info['interior']: assert abs(info['d_logOR']-t.d)<1e-9
        original.append(dict(iso=t.iso3,actual=t.absolute_pp,low=t.bottom0<5,departure=t.actual_minus_model_pp,**info))
    rows=[]
    for sample,w in {'DHS':save('dhs_upper',original),**{s:samples[s] for s in ['secondary','outside','base100','outer']}}.items():
        for band,a in [('all',w),('below5',w[w.low]),('atleast5',w[~w.low])]:
            b=a[a.interior]
            rev=b[(b.actual>0)&(b.d_logOR<0)]
            rows.append(dict(sample=sample,band=band,n=len(a),finite=len(b),wider_all=(a.actual>0).sum(),
                             wider_finite=(b.actual>0).sum(),odds_down=(b.d_logOR<0).sum(),reversals=len(rev),
                             completion_down=(b.d_log_completion<0).sum(),noncompletion_up=(b.d_log_noncompletion>0).sum(),
                             probit_down=(b.d_probit<0).sum(),rev_completion_down=(rev.d_log_completion<0).sum(),
                             rev_noncompletion_up=(rev.d_log_noncompletion>0).sum(),rev_probit_down=(rev.d_probit<0).sum(),
                             median_departure=a.departure.median(),negative_departures=(a.departure<0).sum()))
    print(save('distribution',rows).round(2).to_string(index=False))

def sensitivity(main,upper):
    rng=np.random.Generator(np.random.PCG64(290102))
    waves=upper.set_index(['iso','year'])
    pairs=waves.loc[[(t.iso,y) for t in main.itertuples() for y in (t.start,t.end)]]
    def vals(s): return pairs[[s+str(q) for q in Q]].to_numpy().reshape(len(main),2,4)
    p,n=vals('q'),vals('n')
    span=(main.end-main.start).to_numpy()
    trend=np.array([annual(i,'secondary') for i in main.iso])*span
    records=[]
    case=[]
    for k in (1,2,4):
        z=rng.beta(p*n/k+.5,(1-p)*n/k+.5,size=(5000,*p.shape))
        groups=z.reshape(5000,len(main),2,2,2).mean(axis=-1)
        a,b=groups[:,:,0],groups[:,:,1]
        delta=gap(b)-gap(a)
        rev=(delta>0)&(gap(logit(b))<gap(logit(a)))
        low=a[:,:,0]<.05
        fixed=gap(shift(a,.05*span[:,None]))-gap(a)
        drift=np.clip(gap(a)+trend,-100,100)-gap(a)
        loss=abs(fixed-delta)
        for iso,r in zip(main.iso,rev.mean(axis=0)):
            case.append(dict(divisor=k,iso=iso,share_reversal=r))
        for stat,v in dict(reversals=rev.sum(1),low_reversals=(rev&low).sum(1),
                           fixed_less_persist=(loss-abs(delta)).mean(1),
                           fixed_less_drift=(loss-abs(drift-delta)).mean(1)).items():
            lo,med,hi=np.percentile(v,[2.5,50,97.5])
            records.append(dict(divisor=k,stat=stat,mean=v.mean(),lo=lo,median=med,hi=hi,
                                mcse_mean=v.std(ddof=1)/np.sqrt(len(v))))
    save('sensitivity_by_country',case)
    print(save('sensitivity',records).round(3))

def progression(joint):
    splits=[]
    timing=[]
    for iso,w in joint.groupby('iso'):
        if len(w)<2: continue
        a,c=w.iloc[0],w.iloc[-1]
        row=dict(iso=iso,start=a.year,end=c.year,overlap=iso in old)
        for g in ['poor','rich']:
            u,v=(t[g+'_P'] for t in [a,c])
            l,m=(t[g+'_L'] for t in [a,c])
            row[g+'_primary']=100*(v-u)*(m/v+l/u)/2
            row[g+'_conditional']=100*(m/v-l/u)*(v+u)/2
            row[g+'_total']=100*(m-l)
        for term in ['primary','conditional','total']:
            row[term]=row['rich_'+term]-row['poor_'+term]
        for g in ['poor_','rich_','']:
            assert abs(row[g+'total']-row[g+'primary']-row[g+'conditional'])<1e-10
        splits.append(row)
        if len(w)<3: continue
        b=min((t for _,t in w.iloc[1:-1].iterrows()),key=lambda t:(abs(t.year-(a.year+c.year)/2),t.year))
        rec=dict(iso=iso,A=a.year,B=b.year,C=c.year,overlap=iso in old)
        for key,t in [('A',a),('B',b),('C',c)]:
            for g in ['rich','poor']:
                rec['l'+g[0]+key]=100*t[g+'_P']
                rec['y'+g[0]+key]=100*t[g+'_L']/t[g+'_P']
        K=max(0,min(rec['lrA']-rec['lpA'],rec['lpB']-rec['lpA'],rec['lrA']-rec['lpA']-rec['lrB']+rec['lpB']))
        rec.update(K=K,x=K/(b.year-a.year))
        timing.append(rec)
    d=save('progression',splits)
    print('decomposition',len(d),d.mean(numeric_only=True))
    t=save('timing_cases',timing)
    print('timing',len(t),t.to_string(index=False))
    if len(t)>=10:
        output=fit(t)
        save('timing_responses',output)
        save('timing_slopes',slopes(output))

def fit(t):
    out=t.copy()
    for group in ['rich','poor']:
        k=group[0]
        x=np.column_stack([np.ones(len(t)),t['l'+k+'B']/100,(t.yrB-t.ypB)/100])
        span=(t.C-t.B).to_numpy()
        start,end=(t['y'+k+s].to_numpy()/100 for s in ['B','C'])
        dy=(H(end)-H(start))/span
        predicted=[]
        outside=[]
        for i in range(len(t)):
            keep=np.arange(len(t))!=i
            beta,_,rank,_=np.linalg.lstsq(x[keep],dy[keep],rcond=None)
            assert rank==3
            predicted.append(shift(start[i],(x[i]@beta)*span[i]))
            outside.append(((x[i]<x[keep].min(0))|(x[i]>x[keep].max(0))).any())
        out[group+'_predicted']=100*np.array(predicted)
        out[group+'_outside']=outside
        out[group]=1000*(end-predicted)/span
    out['difference']=out.rich-out.poor
    return out

def slopes(t):
    return [dict(contrast=g,n=len(t),positive=(t.x>0).sum(),slope=np.polyfit(t.x,t[g],1)[0])
            for g in ['rich','poor','difference']]

if __name__=='__main__':
    prior=pd.read_csv(ROOT/'inputs/cases.csv').query("route=='conditional' and arm=='main'")
    replay=fit(prior)
    for col in ['rich','poor','difference']:
        assert np.allclose(prior[col],replay[col],atol=1e-8)
    sets=screen()
    main,samples=score(sets)
    distributions(samples)
    sensitivity(main,sets['secondary'])
    progression(sets['joint'])
