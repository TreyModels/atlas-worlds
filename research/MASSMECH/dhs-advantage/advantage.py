"""Country changes in the schooling advantage by assets. Published aggregates only."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binomtest
from scipy.special import logit, ndtri

HERE=Path(__file__).resolve().parent
STAGES=['primary','secondary','higher']
EPS=1e-9
B=20000
SEED=29122028

def save(d, name):
    pd.DataFrame(d).to_csv(HERE/(name+'.csv'),index=False,float_format='%.12g')

def sign(v):
    return np.sign(np.where(abs(v)<EPS,0,v))

def calculate():
    a=pd.read_csv(HERE/'inputs.csv').merge(pd.read_csv(HERE/'prior_predictions.csv'),
        on=['iso3','stage','start','end'],validate='one_to_one')
    assert len(a)==99 and a.iso3.nunique()==33 and 'PHL' not in set(a.iso3)
    assert (a.groupby('iso3')[['start','end']].nunique()==1).all().all()
    assert (a.groupby('iso3').stage.nunique()==3).all()
    x=a[['iso3','country','stage','start','end','top0','bottom0','top1','bottom1']].copy()
    years=x.end-x.start
    assert years.min()>0
    rates=x[['top0','bottom0','top1','bottom1']]/100
    assert (rates.ge(0)&rates.le(1)).all().all()
    t,b,u,c=rates.to_numpy().T
    x['gap0']=x.top0-x.bottom0
    x['gap1']=x.top1-x.bottom1
    x['absolute_pp']=x.gap1-x.gap0
    assert np.allclose(x.absolute_pp,a.observed,atol=1e-8)
    x['interior']=((rates>0)&(rates<1)).all(axis=1)
    x['baseline_margin']=100*np.minimum(rates.iloc[:,:2],1-rates.iloc[:,:2]).min(axis=1)
    x['both_margin']=100*np.minimum(rates,1-rates).min(axis=1)
    # Do not impute a log odds at zero. The sign at a displayed boundary
    # follows by cross multiplication when only one ratio is infinite.
    left=u*(1-c)*b*(1-t)
    right=c*(1-u)*t*(1-b)
    x['boundary_sign']=np.where((left+right>0)&(~x.interior),np.sign(left-right),np.nan)
    with np.errstate(divide='ignore',invalid='ignore'):
        d0=logit(t)-logit(b)
        d1=logit(u)-logit(c)
        x['log_or0']=np.where(np.isfinite(d0),d0,np.nan)
        x['log_or1']=np.where(np.isfinite(d1),d1,np.nan)
        x['d']=x.log_or1-x.log_or0
        x['d_log_attainment']=np.where(x.interior,np.log(u/t)-np.log(c/b),np.nan)
        x['d_log_nonattainment_inverse']=np.where(x.interior,
            np.log((1-c)/(1-b))-np.log((1-u)/(1-t)),np.nan)
        assert np.allclose(x.d,x.d_log_attainment+x.d_log_nonattainment_inverse,equal_nan=True)
        x['probit']=np.where(x.interior,(ndtri(u)-ndtri(c))-(ndtri(t)-ndtri(b)),np.nan)
        q=logit(a[['q5_1','q1_1','q5_0','q1_0']].to_numpy()/100)
        x['q5_q1']=np.where(np.isfinite(q).all(axis=1),q[:,0]-q[:,1]-q[:,2]+q[:,3],np.nan)
    x['annual']=x.d/years
    x['decade']=np.exp(10*x.annual)
    x['factor']=np.exp(x.d)
    x['sign']=sign(x.d)
    x['within_factor_125']=np.where(x.interior,abs(x.d)<=np.log(1.25),np.nan)
    L=logit(.001+.998*rates.to_numpy())
    x['prior_transform']=L[:,2]-L[:,3]-L[:,0]+L[:,1]
    x['prior_predicted_pp']=a.predicted
    x['actual_minus_model_pp']=x.absolute_pp-a.predicted
    assert (sign(x.actual_minus_model_pp)==sign(x.prior_transform)).all()
    return x

def summaries(x):
    rows=[]
    for stage in STAGES:
        z=x[x.stage==stage]
        w=z[z.interior]
        f=int((w.sign==-1).sum())
        r=int((w.sign==1).sum())
        h=z.boundary_sign.dropna()
        med=w.d.median()
        rows.append(dict(stage=stage,n=len(w),fall=f,rise=r,tied=len(w)-f-r,
            boundary=len(z)-len(w),boundary_fall=sum(h<0),boundary_rise=sum(h>0),
            fall_bound_min=f,fall_bound_max=f+len(z)-len(w),
            median_d=med,median_factor=np.exp(med),median_annual=w.annual.median(),
            median_decade=np.exp(10*w.annual.median()),within_factor_125=int(w.within_factor_125.sum()),
            pp_wider=sum(w.absolute_pp>EPS),wider_fall=sum((w.absolute_pp>EPS)&(w.sign<0)),
            pp_narrower=sum(w.absolute_pp<-EPS),narrower_rise=sum((w.absolute_pp<-EPS)&(w.sign>0)),
            p=binomtest(f,f+r).pvalue))
    a=pd.DataFrame(rows)
    idx=a.p.argsort().to_numpy()
    a.loc[idx,'holm']=np.minimum(1,np.maximum.accumulate(a.p.to_numpy()[idx]*np.arange(len(idx),0,-1)))
    save(a,'summary')
    counts=[]
    for (key,g) in x.groupby('stage'):
        a=sign(g.absolute_pp)
        b=g.sign.fillna(9).to_numpy()
        for i,label in zip([-1,0,1],['narrow','tie','widen']):
            for j,outcome in zip([-1,0,1,9],['fall','tie','rise','boundary']):
                counts.append(dict(stage=key,gap_change=label,odds_change=outcome,n=((a==i)&(b==j)).sum()))
    save(counts,'joint')
    diagnostics=[]
    for key in STAGES:
        z=x[x.stage==key]
        for metric in ['d','prior_transform','probit','q5_q1','d_log_attainment','d_log_nonattainment_inverse']:
            for restriction in ['all','interior','baseline_1','baseline_5','both_1','both_5']:
                if restriction not in ['all','interior']:
                    if metric not in ['d','prior_transform']:continue
                    field,cut=restriction.split('_')
                    sample=z[z[field+'_margin']>=int(cut)-EPS]
                else:
                    sample=z if restriction=='all' else z[z.interior]
                sample=sample.dropna(subset=[metric])
                s=sample[metric]
                med=s.median() if len(s) else np.nan
                diagnostics.append(dict(stage=key,metric=metric,restriction=restriction,n=len(s),
                    fall=sum(s<-EPS),rise=sum(s>EPS),median_change=med,
                    exp_median=np.exp(med) if metric!='probit' else np.nan,
                    median_annual=(s/(sample.end-sample.start)).median() if len(s) else np.nan,
                    wider=sum(sample.absolute_pp>EPS),wider_fall=sum((s<-EPS)&(sample.absolute_pp>EPS))))
    save(diagnostics,'sensitivity')

def baseline(x):
    waves=pd.read_csv(HERE/'waves.csv')
    late=[]
    for row in x.itertuples():
        g=waves[(waves.iso3==row.iso3)&(waves.stage==row.stage)].sort_values('year')
        assert g.year.min()==row.start and g.year.max()==row.end
        assert np.allclose(g.iloc[[0,-1]][['top','bottom']].values,[[row.top0,row.bottom0],[row.top1,row.bottom1]])
        if len(g)<3:continue
        y=g.iloc[1]
        ok=(0<y.top<100 and 0<y.bottom<100 and row.interior)
        d=row.log_or1-(logit(y.top/100)-logit(y.bottom/100)) if ok else np.nan
        late.append(dict(iso3=row.iso3,stage=row.stage,start=row.start,second=y.year,end=row.end,
            comparable=ok,first_d=row.d,later_d=d,first_annual=row.annual,later_annual=d/(row.end-y.year)))
    b=pd.DataFrame(late)
    save(b,'later_start')
    out=[]
    for key in STAGES:
        g=b[b.stage==key]
        a=g[g.comparable]
        z=x[(x.stage==key)&x.interior]
        out.append(dict(stage=key,second_wave_n=len(g),common_n=len(a),first_fall=sum(a.first_d<-EPS),
            later_fall=sum(a.later_d<-EPS),first_median_d=a.first_d.median(),later_median_d=a.later_d.median(),
            first_median_annual=a.first_annual.median(),later_median_annual=a.later_annual.median(),
            all_interior_n=len(z),cor_change_start=z.d.corr(z.log_or0),
            cor_change_midpoint=z.d.corr((z.log_or0+z.log_or1)/2)))
    save(out,'baseline')

def bootstrap(x):
    # The same sample of country codes is used for every outcome and contrast.
    rng=np.random.default_rng(SEED)
    codes=sorted(x.iso3.unique())
    draw=rng.integers(len(codes),size=(B,len(codes)))
    out=[]
    def report(label,metric,vec,kind='identity'):
        def back(v):
            if kind=='exp':return np.exp(v)
            if kind=='decade':return np.exp(10*v)
            return v
        point=back(np.nanmedian(vec))
        med=back(np.nanmedian(vec[draw],axis=1))
        assert np.isfinite(med).all()
        ci=np.percentile(med,[2.5,97.5])
        batch=np.percentile(med.reshape(20,-1),[2.5,97.5],axis=1)
        mcse=batch.std(axis=1,ddof=1)/np.sqrt(batch.shape[1])
        out.append(dict(stage_or_pair=label,metric=metric,n=np.isfinite(vec).sum(),point=point,
            lo=ci[0],hi=ci[1],batch_mcse_lo=mcse[0],batch_mcse_hi=mcse[1],replicates=B,seed=SEED))
    rates={}
    for key in STAGES:
        z=x[x.stage==key].set_index('iso3').reindex(codes)
        rates[key]=z.annual.to_numpy()
        report(key,'d',z.d.to_numpy())
        report(key,'factor',z.d.to_numpy(),'exp')
        report(key,'annual',rates[key])
        report(key,'decade',rates[key],'decade')
    for a,b in zip(STAGES,STAGES[1:]):
        report(b+'_minus_'+a,'annual',rates[b]-rates[a])
    save(out,'bootstrap')

if __name__=='__main__':
    changes=calculate()
    save(changes,'changes')
    summaries(changes)
    baseline(changes)
    bootstrap(changes)
    print('Verified 99 endpoints, log-ratio decomposition, all model error signs and wave inputs.')
