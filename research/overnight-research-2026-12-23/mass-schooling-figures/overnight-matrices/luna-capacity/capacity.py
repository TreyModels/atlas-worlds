"""Joint four-series draw and paired timing sensitivity for school flows, staffing and ages."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.linalg import qr
from scipy.stats import invwishart,t as student

root=Path(__file__).resolve().parent
fig=root.parents[1]
sys.path.insert(0,str(fig/'observed-audit'))
from pooling import pool
models={
    'primary_lower_roll':('primary_intake','lower_roll','primary_age','lower_age'),
    'primary_lower_staff':('primary_intake','lower_staff','primary_age','lower_age'),
    'upper_tertiary_roll':('upper_roll','tertiary_roll','upper_age_official','tertiary_age_official'),
    'upper_tertiary_staff':('upper_roll','tertiary_staff','upper_age_official','tertiary_age_official'),
    'graduates_staff':('grad','tertiary_staff','upper_age_official','tertiary_age_official'),
    'graduates_entrants':('grad','entrant','upper_age_official','tertiary_age_official')}
years=np.arange(1970,2025)
original=pd.read_csv(fig/'direction-111/original_windows.csv')
validations=[];chains=[];results=[];support=[]

def setup(y,regime):
    active=np.zeros(y.shape[:2],bool);edges=np.zeros_like(active)
    z=np.zeros_like(y);spec=[]
    for i in range(len(y)):
        for r in np.unique(regime[i]):
            # Require at least two common anchors for each segment.
            anchors=np.flatnonzero((regime[i]==r)&np.isfinite(y[i]).all(1))
            if len(anchors)<2: continue
            a,b=anchors[[0,-1]];active[i,a:b+1]=True;edges[i,a+1:b+1]=True
            for j in range(4):
                obs=np.flatnonzero(np.isfinite(y[i,a:b+1,j]))+a
                z[i,a:b+1,j]=np.interp(np.arange(a,b+1),obs,y[i,obs,j])
    for j in range(4):
        c,t=np.where(active & ~np.isfinite(y[:,:,j]))
        left=[];right=[]
        for i,k in zip(c,t):
            obs=np.flatnonzero((regime[i]==regime[i,k])&np.isfinite(y[i,:,j]))
            p=np.searchsorted(obs,k);left.append(obs[p-1]);right.append(obs[p])
        l=np.array(left,int);r=np.array(right,int)
        spec.append((c,t,l,r,(t-l)/(r-l)))
    return z,edges,spec

def gibbs(y,reg,train,seed,chains_n,retained,burn,thin):
    start,edges,ops=setup(y,reg)
    training=train[:,None]&edges[:,1:]
    n=training.sum()
    outputs=[];diag=[]
    for chain in range(chains_n):
        rng=np.random.default_rng(seed+chain*6571)
        z=start.copy()
        for it in range(burn+retained*thin):
            increment=np.diff(z,axis=1)[training]
            mu=increment.sum(0)/(n+.01)
            centered=increment-mu
            scale=np.eye(4)*.005+centered.T@centered+.01*np.outer(mu,mu)
            sigma=invwishart.rvs(df=n+6,scale=scale,random_state=rng)
            for j,(c,t,l,r,w) in enumerate(ops):
                if not len(t):continue
                others=np.delete(np.arange(4),j)
                beta=np.linalg.solve(sigma[np.ix_(others,others)],sigma[others,j])
                v=sigma[j,j]-sigma[j,others]@beta
                adjusted=z[:,:,j]-z[:,:,others]@beta
                walk=rng.normal(size=y.shape[:2]).cumsum(1)
                noise=walk[c,t]-(1-w)*walk[c,l]-w*walk[c,r]
                z[c,t,j]=z[c,t][:,others]@beta+(1-w)*adjusted[c,l]+w*adjusted[c,r]+np.sqrt(v)*noise
            if it>=burn and (it-burn)%thin==0:
                out=y.copy()
                for j,(c,t,l,r,w) in enumerate(ops):
                    ok=(r-l<=10)
                    out[c[ok],t[ok],j]=z[c[ok],t[ok],j]
                outputs.append(out.astype('float32'))
                diag.append(np.r_[np.diag(sigma),sigma[np.triu_indices(4,1)]])
    return np.stack(outputs,axis=-1),np.array(diag).reshape(chains_n,retained,-1)

def analyze(model,codes,y,draws,reg,shift,mode,fields):
    v=draws.copy();raw=np.isfinite(y)
    if mode=='reported': v[~raw]=np.nan;v=v[:,:,:,:1]
    elif mode=='reported_demography':
        for j in (2,3):v[:,:,j][~raw[:,:,j]]=np.nan
    if fields[0]=='primary_intake':v[:,:,0]+=v[:,:,2]-np.log(100)
    anchors=np.arange(3,len(years)-3-shift);tt=[anchors-3,anchors,anchors+shift,anchors+3+shift]
    mask=np.logical_and.reduce([np.isfinite(v[...,0][:,k,:]).all(2) for k in tt])
    mask &= reg[:,tt[0]]==reg[:,tt[-1]]
    if mode=='joint_common':
        both=[anchors-3,anchors,anchors+2,anchors+3,anchors+5]
        ok=both[-1]<len(years)
        for k in both:
            idx=np.minimum(k,len(years)-1)
            mask &= np.isfinite(v[...,0][:,idx,:]).all(2) & (reg[:,idx]==reg[:,tt[0]])
        mask &= ok[None,:]
    if model.startswith('primary_lower'):
        roster={(c,a) for c,a in original.itertuples(index=False,name=None)}
        mask &= np.array([[(c,year) in roster for year in years[anchors]] for c in codes])
    while True:
        new=mask&(mask.sum(1)>=2)[:,None]&(mask.sum(0)>=2)[None,:]
        if np.array_equal(new,mask):break
        mask=new
    c,ii=np.where(mask);G=len(set(c));N=len(c)
    meta=dict(model=model,mode=mode,shift=shift,systems=G,windows=N)
    for j in range(4):
        meta[f'imputed_{fields[j]}']=sum(np.logical_or.reduce([~raw[c,k[ii],j] for k in tt]))
    support.append(meta.copy())
    if G<10:return
    fixed=pd.get_dummies(pd.DataFrame(dict(c=c,t=ii)).astype(str),dtype=float)
    q,r,_=qr(fixed.to_numpy(),pivoting=True,mode='economic');q=q[:,:np.sum(np.abs(r.diagonal())>1e-8)]
    def residual(z):return z-q@(q.T@z)
    arr=[[residual(v[c,k[ii],j].astype(float)) for k in tt] for j in range(4)]
    groups=np.r_[0,np.where(np.diff(c))[0]+1]
    for direction,j in [('lower_first',0),('higher_first',1)]:
        b=[];var=[]
        for m in range(v.shape[-1]):
            def col(field,t):return arr[field][t][:,m]
            def change(field,left,right):return col(field,right)-col(field,left)
            controls=np.column_stack([col(j,0),col(1-j,0),change(1-j,0,1),
                                      *(change(i,a,b) for i in [2,3] for a,b in [(0,1),(2,3)])])
            xy=np.column_stack([change(j,0,1),change(1-j,2,3)])
            x,u=(xy-controls@np.linalg.lstsq(controls,xy,rcond=None)[0]).T
            slope=x@u/(x@x);scores=np.add.reduceat(x*(u-x*slope)/(x@x),groups)
            b.append(slope);var.append(scores@scores * G/(G-1)*(N-1)/(N-q.shape[1]-np.linalg.matrix_rank(controls)-1))
        if len(b)>1:est,se,df,fmi,mc=pool(np.array(b),var,G)
        else:est,se,df,fmi,mc=b[0],np.sqrt(var[0]),G-1,0,0
        width=student.ppf(.975,df)*se
        results.append(dict(model=model,mode=mode,shift=shift,direction=direction,systems=G,windows=N,
                            pct_per_10pct=100*np.expm1(np.log(1.1)*est),
                            low=100*np.expm1(np.log(1.1)*(est-width)),high=100*np.expm1(np.log(1.1)*(est+width)),
                            p=2*student.sf(abs(est/se),df),fmi=fmi,mc_se_log_slope=mc))

def run(model,fields):
    lower=model.startswith('primary_lower');flow=model.startswith('graduates')
    src=pd.read_csv(fig/('direction-111' if lower else 'upper-tertiary-direction')/'source.csv.gz')
    if lower:src=src[src.code.isin(original.code.unique())]
    relevant=src.dropna(subset=list(fields))
    codes=np.sort(relevant.code.unique())
    data=src.set_index(['code','year']).reindex(pd.MultiIndex.from_product([codes,years]))
    v=data[list(fields)].to_numpy(float).reshape(len(codes),len(years),4)
    y=np.log(np.where(v>0,v,np.nan))
    reg=data.flow_segment.fillna(-1).to_numpy().reshape(y.shape[:2]) if flow else np.zeros(y.shape[:2])
    d,diagnostic=gibbs(y,reg,np.ones(len(codes),bool),5310,4,25,80,3)
    within=diagnostic.var(1,ddof=1).mean(0)
    rhat=np.sqrt(24/25+diagnostic.mean(1).var(0,ddof=1)/within)
    chains.append(dict(model=model,max_rhat=max(rhat),countries=len(codes)))
    np.savez_compressed(root/f'{model}.npz',log_values=d,codes=codes.astype(str),years=years,reported=np.isfinite(y),fields=fields)
    rng=np.random.default_rng(250181)
    for fold,held in enumerate(np.array_split(rng.permutation(len(y)),5)):
        masked=y.copy();targets=[]
        for i in held:
            for segment in np.unique(reg[i]):
                complete=np.flatnonzero((reg[i]==segment)&np.isfinite(y[i]).all(1))
                if len(complete)<3:continue
                center=rng.choice(complete[1:-1]);width=rng.choice([1,3,5])
                ts=np.arange(max(complete[0]+1,center-width//2),min(complete[-1],center+width//2+1))
                # Mask the four series together to assess joint uncertainty in the enrolled and age counts.
                for j in range(4):
                    ix=ts[np.isfinite(y[i,ts,j])]
                    masked[i,ix,j]=np.nan
                    kept=np.flatnonzero((reg[i]==segment)&np.isfinite(masked[i,:,j]))
                    for k in ix:
                        l=kept[kept<k][-1];r=kept[kept>k][0]
                        if r-l<=10:targets.append((i,k,j,l,r))
        if not targets:continue
        train=np.ones(len(codes),bool);train[held]=False
        sim,_=gibbs(masked,reg,train,72252+fold,2,50,45,1)
        for i,k,j,l,r in targets:
            pred=np.exp(sim[i,k,j]);truth=np.exp(y[i,k,j]);lo,hi=np.quantile(pred,[.05,.95])
            assert np.isfinite(pred).all()
            validations.append(dict(model=model,field=fields[j],code=codes[i],year=years[k],span=r-l,
                                    truth=truth,estimate=pred.mean(),low90=lo,high90=hi,
                                    linear=np.interp(k,[l,r],np.exp(y[i,[l,r],j])),fold=fold))
    for shift in [0,2]:
        for mode in ['reported','reported_demography','joint','joint_common']:
            analyze(model,codes,y,d,reg,shift,mode,fields)
    print(model,flush=True)

for model,fields in models.items():run(model,fields)
pd.DataFrame(support).to_csv(root/'coverage.csv',index=False)
pd.DataFrame(chains).to_csv(root/'chain_check.csv',index=False)
r=pd.DataFrame(results)
p=r.p.sort_values()
r.loc[p.index,'holm']=np.minimum(1,np.maximum.accumulate(p.to_numpy()*(96-np.arange(len(p)))))
r.to_csv(root/'results.csv',index=False)
val=pd.DataFrame(validations)
val.to_csv(root/'validation.csv.gz',index=False,compression={'method':'gzip','mtime':0})
val['covered']=val.truth.between(val.low90,val.high90);val['ape']=(val.estimate/val.truth-1).abs()
val['linear_ape']=(val.linear/val.truth-1).abs()
val.groupby(['model','field']).agg(systems=('code','nunique'),hidden=('year','size'),coverage90=('covered','mean'),
                                   median_abs_rel_error=('ape','median'),linear_abs_rel_error=('linear_ape','median')).to_csv(root/'validation_summary.csv')
