"""Bayesian conditional trajectory draws for bounded gaps in reported completion surveys."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.linalg import solve_triangular
from scipy.special import expit,logit,logsumexp

out=Path(__file__).resolve().parent
M=100
YEARS=np.arange(1990,2025)
def design(econ,code):
    X=[(YEARS-2005)/10]
    if econ is not None:
        mu,sd=econ.attrs['mean'],econ.attrs['sd']
        for lag in [-15,-10,-5,0,5,10,15]:
            a=econ.reindex(index=[code],columns=YEARS+lag).to_numpy()[0]
            X.extend([np.nan_to_num((a-mu)/sd),np.isnan(a).astype(float)])
    return np.stack(X,axis=1)
def observations(school,econ):
    result={}
    for code,row in school.reindex(columns=YEARS).iterrows():
        y=row.to_numpy(float); idx=np.flatnonzero(np.isfinite(y)&(y>=0)&(y<=100))
        if len(idx)>=2:
            z=logit((np.clip(y,0,100)+.1)/100.2)
            result[code]=(idx,z,design(econ,code),y)
    return result
def posterior(data):
    # Differences remove the arbitrary country intercept. Observation error on adjacent
    # differences has negative covariance. A normal-inverse-gamma prior is conjugate.
    posterior=[];logs=[]
    for ratio in [.03,.1,.3,1.,3.,10.,30.]:
        k=next(iter(data.values()))[2].shape[1]
        prec=np.eye(k)*.05;cross=np.zeros(k);ss=0.;n=0;logdet=0.
        for idx,z,X,_ in data.values():
            delta=np.diff(idx)
            H=np.diag(delta+2*ratio)
            H+=np.diag(np.full(len(delta)-1,-ratio),1)+np.diag(np.full(len(delta)-1,-ratio),-1)
            L=np.linalg.cholesky(H)
            block=solve_triangular(L,np.column_stack([np.diff(z[idx]),np.diff(X[idx],axis=0)]),lower=True)
            y=block[:,0];v=block[:,1:]
            prec+=v.T@v;cross+=v.T@y;ss+=y@y;n+=len(y);logdet+=2*np.log(L.diagonal()).sum()
        mean=np.linalg.solve(prec,cross);shape=1+n/2;rate=.04+.5*(ss-cross@mean)
        logs.append(-.5*(logdet+np.linalg.slogdet(prec)[1])-shape*np.log(rate))
        posterior.append((ratio,mean,np.linalg.cholesky(np.linalg.inv(prec)),shape,rate))
    weights=np.exp(logs-logsumexp(logs))
    return posterior,weights
def inverse_completion(latent):
    return np.clip(100.2*expit(latent)-.1,0,100)

def draw_paths(fit,data,rng,inverse=inverse_completion):
    params,weights=fit
    ind=rng.choice(len(params),size=M,p=weights)
    output={c:np.full((M,len(YEARS)),np.nan) for c in data}
    for j,(noise,mu,L,shape,rate) in enumerate(params):
        take=np.flatnonzero(ind==j);n=len(take)
        if not n:continue
        sigma=np.sqrt(rate/rng.gamma(shape,size=n))
        beta=mu+(rng.normal(size=(n,len(mu)))@L.T)*sigma[:,None]
        for code,(idx,z,X,y) in data.items():
            span=np.arange(idx.min(),idx.max()+1)
            miss=np.setdiff1d(span,idx)
            output[code][np.ix_(take,idx)]=y[idx]
            if not len(miss):continue
            # Condition differences from the first observation. They share its
            # measurement error. The diffuse initial level cancels exactly.
            times=np.r_[idx[1:],miss]-idx[0]
            K=np.minimum.outer(times,times)+noise*(np.eye(len(times))+1)
            h=len(idx)-1
            W=np.linalg.solve(K[:h,:h],K[:h,h:]).T
            cond=K[h:,h:]-W@K[:h,h:]
            shift=z[idx[0]]+W@(z[idx[1:]]-z[idx[0]])
            means=shift+beta@((X[miss]-X[idx[0]])-W@(X[idx[1:]]-X[idx[0]])).T
            latent=means+(rng.normal(size=(n,len(miss)))@np.linalg.cholesky(cond).T)*sigma[:,None]
            output[code][np.ix_(take,miss)]=inverse(latent)
    return output
def validation(data,rng,inverse=inverse_completion):
    # Five system folds. Every scored country is outside parameter training.
    ids=np.array(sorted(data));rng.shuffle(ids);results=[]
    for fold,test in enumerate(np.array_split(ids,5)):
        fit=posterior({c:v for c,v in data.items() if c not in test})
        held={}; targets={}
        for c in test:
            idx,z,X,y=data[c]
            if len(idx)<3:continue
            width=int(rng.choice([1,5,10]));center=int(rng.choice(idx[1:-1]))
            removed=idx[(idx>=center-width//2)&(idx<center-width//2+width)&(idx>idx[0])&(idx<idx[-1])]
            kept=np.setdiff1d(idx,removed);held[c]=(kept,z,X,y);targets[c]=removed
        paths=draw_paths(fit,held,rng,inverse)
        for c,rs in targets.items():
            idx,z,X,y=held[c]
            for i in rs:
                a,b=idx[idx<i].max(),idx[idx>i].min()
                p=paths[c][:,i];lo,hi=np.quantile(p,[.05,.95])
                results.append(dict(code=c,year=YEARS[i],span=b-a,truth=y[i],pred=p.mean(),lo90=lo,hi90=hi,
                                    linear=np.interp(i,[a,b],y[[a,b]]),fold=fold))
    return pd.DataFrame(results)

def save_draws(path,data,paths):
    """Store country aggregates only, retaining each survey flag and draw index."""
    path.parent.mkdir(exist_ok=True)
    codes=sorted(paths)
    flags=np.zeros((len(codes),len(YEARS)),dtype=bool)
    for i,c in enumerate(codes):
        flags[i,data[c][0]]=True
    estimates=np.stack([paths[c].T for c in codes]).astype('float32')
    np.savez_compressed(path,codes=np.array(codes),years=YEARS,reported=flags,values=estimates)
