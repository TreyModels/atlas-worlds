"""Joint Bayesian draws of two count series with an unrestricted innovation covariance."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import invwishart

here=Path(__file__).resolve().parent
FIELDS={'flow':('grad','entrant'),'stock':('upper_roll','tertiary_roll'),
        'direct_access':('eligible_grad','eu_entrant'),'eu_all':('eu_grad','eu_entrant')}
def structures(y,regime):
    # Work in country-major arrays. Both series anchor each fitted segment at both ends.
    nc,ny,_=y.shape
    active=np.zeros((nc,ny),bool);transition=np.zeros_like(active);operators=[]
    initial=np.zeros_like(y)
    for i in range(nc):
        for r in np.unique(regime[i]):
            ix=np.flatnonzero((regime[i]==r)&np.isfinite(y[i]).all(axis=1))
            if len(ix)<2:continue
            a,b=ix[0],ix[-1]
            active[i,a:b+1]=True;transition[i,a+1:b+1]=True
            for j in range(2):
                obs=np.flatnonzero(np.isfinite(y[i,a:b+1,j]))+a
                initial[i,a:b+1,j]=np.interp(np.arange(a,b+1),obs,y[i,obs,j])
    for j in range(2):
        cc,tt=np.where(active&~np.isfinite(y[:,:,j]))
        left=[];right=[]
        for c,t in zip(cc,tt):
            ix=np.flatnonzero(np.isfinite(y[c,:,j])&(regime[c]==regime[c,t]))
            k=np.searchsorted(ix,t);left.append(ix[k-1]);right.append(ix[k])
        left=np.array(left,int);right=np.array(right,int)
        operators.append((cc,tt,left,right,(tt-left)/(right-left)))
    return initial,transition,operators

def sample(y,regime,train,seed,chains=4,draws=25,burn=100,thin=4):
    init,mask,ops=structures(y,regime)
    trainmask=mask[:,1:]&train[:,None]
    n=trainmask.sum(); assert n>2
    out=[];pars=[]
    for ch in range(chains):
        rng=np.random.default_rng(seed+ch*1731)
        x=init.copy()
        for step in range(burn+draws*thin):
            increments=np.diff(x,axis=1)[trainmask]
            mean=increments.sum(axis=0)/(n+.01)
            centered=increments-mean
            scale=np.eye(2)*.005+centered.T@centered+.01*np.outer(mean,mean)
            sigma=invwishart.rvs(df=n+4,scale=scale,random_state=rng)
            # Common annual drift cancels on conditioning each path on its endpoints.
            for j,(c,t,l,r,w) in enumerate(ops):
                k=1-j;rho=sigma[j,k]/sigma[k,k]
                z=x[:,:,j]-rho*x[:,:,k]
                walk=rng.normal(size=x.shape[:2]).cumsum(axis=1)
                noise=walk[c,t]-(1-w)*walk[c,l]-w*walk[c,r]
                x[c,t,j]=rho*x[c,t,k]+(1-w)*z[c,l]+w*z[c,r]+np.sqrt(sigma[j,j]-rho*sigma[j,k])*noise
            if step>=burn and (step-burn)%thin==0:
                result=y.copy()
                for j,(c,t,*_) in enumerate(ops):result[c,t,j]=x[c,t,j]
                out.append(result.astype('float32'))
                pars.append([ch,sigma[0,0],sigma[1,1],sigma[0,1]/np.sqrt(sigma[0,0]*sigma[1,1])])
    return np.stack(out,axis=-1),np.array(pars)

def run():
    source=pd.read_csv(here/'source.csv.gz')
    years=np.arange(source.year.min(),source.year.max()+1)
    validations=[];diagnostics=[]
    (here/'draws').mkdir(exist_ok=True)
    for label,fields in FIELDS.items():
        cols=list(fields)
        codes=np.sort(source.dropna(subset=cols).code.unique())
        panel=source.set_index(['code','year']).reindex(pd.MultiIndex.from_product([codes,years]))
        positive=panel[cols].where(panel[cols]>0)
        y=np.log(positive.to_numpy().reshape(len(codes),len(years),2))
        seg=np.zeros(y.shape[:2],int) if label=='stock' else panel[label+'_segment'].to_numpy().reshape(y.shape[:2])
        train=np.ones(len(codes),bool)
        paths,pars=sample(y,seg,train,81227)
        np.savez_compressed(here/'draws'/(label+'.npz'),codes=codes.astype(str),years=years,reported=np.isfinite(y),log_counts=paths,segment=seg)
        for k,name in enumerate(['variance_lower','variance_higher','correlation'],1):
            a=pars[:,k].reshape(4,-1);within=a.var(axis=1,ddof=1).mean();means=a.mean(axis=1)
            rhat=np.sqrt((a.shape[1]-1)/a.shape[1]+means.var(ddof=1)/within)
            diagnostics.append(dict(model=label,parameter=name,mean=a.mean(),chain_rhat=rhat))
        rng=np.random.default_rng(21227)
        for fold,held in enumerate(np.array_split(rng.permutation(len(codes)),5)):
            yy=y.copy();targets=[]
            for i in held:
                for z in np.unique(seg[i]):
                    common=np.flatnonzero(np.isfinite(y[i]).all(axis=1)&(seg[i]==z))
                    if len(common)<3:continue
                    center=rng.choice(common[1:-1]);width=rng.choice([1,3,5])
                    mask=(np.arange(len(years))>=center-width//2)&(np.arange(len(years))<=center+width//2)
                    mask &= (np.arange(len(years))>common[0])&(np.arange(len(years))<common[-1])
                    which=[0,1] if rng.random()<.5 else [rng.integers(2)]
                    for j in which:
                        removed=np.flatnonzero(mask&np.isfinite(y[i,:,j]))
                        yy[i,removed,j]=np.nan
                        for t in removed:targets.append((i,t,j))
            if not targets:continue
            use=train.copy();use[held]=False
            draws,_=sample(yy,seg,use,16521+fold,chains=2,draws=50,burn=65,thin=2)
            for i,t,j in targets:
                a=draws[i,t,j,:].astype(float);lo,hi=np.quantile(a,[.05,.95])
                observed=np.flatnonzero(np.isfinite(yy[i,:,j])&(seg[i]==seg[i,t]))
                l=observed[observed<t].max();r=observed[observed>t].min()
                linear=np.interp(t,[l,r],np.exp(yy[i,[l,r],j]))
                truth=np.exp(y[i,t,j]);prediction=np.mean(np.exp(a))
                validations.append(dict(model=label,series=fields[j],code=codes[i],year=years[t],span=r-l,
                    truth=truth,prediction=prediction,low90=np.exp(lo),high90=np.exp(hi),linear=linear,fold=fold))
        print(label,flush=True)
    pd.DataFrame(diagnostics).to_csv(here/'chain_diagnostics.csv',index=False)
    v=pd.DataFrame(validations);v.to_csv(here/'validation.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    v=v[v.span<=10].copy()
    v['covered']=v.truth.between(v.low90,v.high90);v['error']=(v.prediction/v.truth-1).abs();v['linear_error']=(v.linear/v.truth-1).abs()
    v.groupby(['model','series']).agg(held=('truth','size'),systems=('code','nunique'),coverage=('covered','mean'),
        median_relative_error=('error','median'),linear_median_relative_error=('linear_error','median')).to_csv(here/'validation_summary.csv')
if __name__=='__main__':run()
