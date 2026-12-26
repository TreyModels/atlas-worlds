"""Bounded bivariate trajectory imputation with held-country-out validation and calibrated dispersion."""
from pathlib import Path
from zipfile import ZipFile
import sys
import numpy as np
import pandas as pd
from scipy.linalg import qr,cholesky
from scipy.stats import t as student,norm
from scipy.special import expit,logit
from itertools import product

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]/'observed-audit'))
from pooling import pool
import argparse
ap=argparse.ArgumentParser()
ap.add_argument('stage', type=int,choices=[1,2,3,4])
ap.add_argument('economic',choices=['log_gdp','complexity','wage_share'])
args=ap.parse_args()
raw=Path.home()/'overnight-research-local'
if args.economic=='log_gdp':
    g=pd.read_csv(next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))).dropna(subset='Code')
    economic=np.log(g.pivot(index='Code',columns='Year',values='GDP per capita').where(lambda d:d>0))
elif args.economic=='complexity':
    g=pd.read_csv(Path.home()/'massification_package/massification-2026-11-20/09_relations/raw/eci_growth_proj_rankings.csv').query('in_rankings==True')
    economic=g.pivot(index='country_iso3_code',columns='year',values='eci_sitc')
else:
    with ZipFile(raw/'global-goals-dec26/SL.EMP.WORK.ZS.zip') as z:
        g=pd.read_csv(z.open(next(k for k in z.namelist() if k.startswith('API_'))),skiprows=4).set_index('Country Code')
    economic=g.filter(regex=r'^\d{4}$').rename(columns=int)
    economic=economic.where((economic>=0)&(economic<=100))
years=np.arange(1990,2025)
if args.stage!=4:
    a=np.load(root.parents[1]/f'observed-audit/draws/CR.{args.stage}-chart.npz')
    school=pd.DataFrame(np.where(a['reported'],a['values'][:,:,0],np.nan),index=a['codes'],columns=a['years'])
else:
    codes=set.union(*(set(np.load(f)['codes']) for f in (root.parents[1]/'observed-audit/draws').glob('*-chart.npz')))
    with ZipFile(raw/'comparative-transitions-dec26/sdg202611.zip') as z:
        chunks=pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=200000,low_memory=False)
        g=pd.concat([c[(c.INDICATOR_ID=='GER.5T8')&c.MAGNITUDE.isna()&c.QUALIFIER.isna()&c.COUNTRY_ID.isin(codes)] for c in chunks])
    school=g.pivot(index='COUNTRY_ID',columns='YEAR',values='VALUE').reindex(columns=years)
    school=school.where(school>=0)
stage_name=f'CR{args.stage}' if args.stage!=4 else 'GERter'
root=root/f'{stage_name}-{args.economic}'
root.mkdir(exist_ok=True)
panels={};M=100
for code in school.index.intersection(economic.index):
    p=np.column_stack([school.loc[code].reindex(years),economic.loc[code].reindex(years)]).astype(float)
    if min(np.isfinite(p).sum(0))>=2:panels[code]=p

def percent_transform(p):return logit((p+.1)/100.2)
def percent_inverse(z):return np.clip(100.2*expit(z)-.1,0,100)
def transform_field(p,j):
    if j==0 and args.stage==4: return np.log1p(p)
    return percent_transform(p) if j==0 or args.economic=='wage_share' else p
def inverse_field(z,j):
    if j==0 and args.stage==4: return np.maximum(0,np.expm1(z))
    return percent_inverse(z) if j==0 or args.economic=='wage_share' else z
def transform(p):return np.column_stack([transform_field(p[:,j],j) for j in (0,1)])
def inverse_by_field(z,js):
    out=z.copy()
    for j in (0,1):out[js==j]=inverse_field(z[js==j],j)
    return out

def local_sums(p):
    out=[]
    for col in p.T:
        ix=np.flatnonzero(np.isfinite(col))
        dt=np.diff(ix); dy=np.diff(col[ix]);drift=dy.sum()/dt.sum()
        out.append((np.sum((dy-drift*dt)**2/dt),max(len(dt)-1,0)))
    return np.array(out)

def training_stats(panel):
    z=transform(panel)
    d=np.diff(z,axis=0)
    paired=d[np.isfinite(d).all(1)]
    return np.r_[local_sums(z).ravel(),(paired.T@paired).ravel()]

def parameters(training, weights):
    # Bayesian bootstrap weights assigned to whole countries.
    s=weights@training
    v=np.array([s[0]/s[1],s[2]/s[3]])
    rho=np.clip(s[5]/np.sqrt(s[4]*s[7]),-.95,.95)
    return v,rho

def target_indices(panel,maxgap=10):
    mask=np.zeros(panel.shape,bool)
    for j in range(2):
        ix=np.flatnonzero(np.isfinite(panel[:,j]))
        for l,r in zip(ix[:-1],ix[1:]):
            if r-l<=maxgap:mask[l+1:r,j]=True
    return np.where(mask)

def draw(panel,target,params,rng,inflate):
    ti,ji=target
    if len(ti)==0:return np.empty((0,M))
    z=transform(panel);t,j=np.where(np.isfinite(z));X=np.eye(2)[j]
    Z=np.eye(2)[ji];stats=local_sums(z);output=[]
    for v,rho in params:
        # Stage-specific shrinkage to the cross-country annual variance with four pseudo-df.
        scale=np.sqrt((stats[:,0]+4*v)/rng.chisquare(stats[:,1]+4))
        S=np.outer(scale,scale)*np.array([[1,rho],[rho,1]])
        def cov(t1,j1,t2,j2):return np.minimum.outer(t1,t2)*S[np.ix_(j1,j2)]
        A=np.block([[cov(t,j,t,j),X],[X.T,np.zeros((2,2))]])
        C=np.column_stack([cov(ti,ji,t,j),Z])
        weights=np.linalg.solve(A,C.T).T
        mu=weights[:,:len(t)]@z[t,j]
        K=cov(ti,ji,ti,ji)-weights@C.T
        L=cholesky((K+K.T)/2+np.eye(len(ti))*1e-12,lower=True)
        output.append(mu+inflate[ji]*(L@rng.normal(size=len(ti))))
    return np.array(output).T

def bootstrap(ids,seed):
    g=np.random.default_rng(seed);stats=np.array([training_stats(panels[c]) for c in ids])
    return [parameters(stats,g.exponential(size=len(ids))) for _ in range(M)]

allcodes=np.array(sorted(panels));rng=np.random.default_rng(9731)
folds=np.array_split(rng.permutation(allcodes),5)
fold_of={code:i for i,group in enumerate(folds) for code in group}
def validation_codes(ids,params):
    rows=[]
    for code in ids:
        g=np.random.default_rng(1731+list(allcodes).index(code));p=panels[code]
        for j in [0,1]:
            ix=np.flatnonzero(np.isfinite(p[:,j]))
            choices=[k for k in range(1,len(ix)-2) if ix[k+2]-ix[k-1]<=10]
            if not choices:continue
            k=g.choice(choices);hidden=ix[k:k+2];masked=p.copy()
            masked[hidden,j]=np.nan
            k2=np.repeat(j,2)
            latent=draw(masked,(hidden,k2),params,g,np.ones(2))
            truth=transform_field(p[hidden,j],j);cent=np.median(latent,axis=1)
            lo,hi=np.quantile(latent,[.025,.975],axis=1)
            scale=np.where(truth<cent,cent-lo,hi-cent)
            linear=np.interp(hidden,ix[[k-1,k+2]],p[ix[[k-1,k+2]],j])
            for i,h in enumerate(hidden):
                rows.append(dict(code=code,year=years[h],field=j,span=ix[k+2]-ix[k-1],
                                 truth=p[h,j],center=cent[i],lo=lo[i],hi=hi[i],
                                 score=abs(truth[i]-cent[i])/scale[i],linear=linear[i]))
    return pd.DataFrame(rows)
def simultaneous(ids,params,inflate):
    rows=[]
    for code in ids:
        p=panels[code]
        g=np.random.default_rng(7189+list(allcodes).index(code))
        for h in g.permutation(np.arange(1,len(years)-2)):
            masked=p.copy();masked[h:h+2]=np.nan
            target=target_indices(masked)
            hidden=[(i,j) for i,j in zip(*target) if h<=i<h+2 and np.isfinite(p[i,j])]
            if {j for _,j in hidden}!={0,1}: continue
            ti,ji=np.array(hidden).T
            simulated=inverse_by_field(draw(masked,(ti,ji),params,g,inflate),ji)
            lo,hi=np.quantile(simulated,[.025,.975],axis=1)
            for i,(yr,j) in enumerate(hidden):
                rows.append(dict(code=code,field=j,year=years[yr],truth=p[yr,j],lo=lo[i],hi=hi[i],
                                 covered=lo[i]<=p[yr,j]<=hi[i]))
            break
    return pd.DataFrame(rows)

dual=[]
validated=[]
for f in range(5):
    test=folds[f];cal=folds[(f+1)%5]
    train=np.setdiff1d(allcodes,np.r_[test,cal])
    par=bootstrap(train,12871+f)
    v=validation_codes(test,par)
    c=validation_codes(cal,par)
    for j in (0,1):
        # Country-block maxima calibrate for covering the entire two-point block.
        maxima=c[c.field==j].groupby('code').score.max().sort_values().to_numpy()
        scale=max(1,maxima[min(len(maxima)-1,int(np.ceil(.95*(len(maxima)+1)))-1)])
        v.loc[v.field==j,'inflation']=scale
    v['fold']=f;validated.append(v)
    factors=v.groupby('field').inflation.first().sort_index().to_numpy()
    dual.append(simultaneous(test,par,factors).assign(fold=f))
pd.concat(dual).to_csv(root/'simultaneous_validation.csv',index=False)
cv=pd.concat(validated)
cv['est']=inverse_by_field(cv.center.to_numpy(),cv.field.to_numpy())
for side in ['lo','hi']:
    cv['cal_'+side]=inverse_by_field((cv.center+cv.inflation*(cv[side]-cv.center)).to_numpy(),cv.field.to_numpy())
    cv[side]=inverse_by_field(cv[side].to_numpy(),cv.field.to_numpy())
cv['raw_cover']=cv.truth.between(cv.lo,cv.hi)
cv['cover']=cv.truth.between(cv.cal_lo,cv.cal_hi)
cv.to_csv(root/'validation.csv',index=False)
calibrators=[]
for j in (0,1):
    scores=cv.query('field==@j').groupby('code').score.max().to_numpy()
    calibrators.append(max(1,np.sort(scores)[min(len(scores)-1,int(np.ceil(.95*(len(scores)+1)))-1)]))
calibrators=np.array(calibrators)
par=bootstrap(allcodes,6910)
filled=np.full((len(allcodes),len(years),2,M),np.nan)
observed=np.array([np.isfinite(panels[c]) for c in allcodes])
for i,c in enumerate(allcodes):
    p=panels[c];target=target_indices(p)
    filled[i]=np.broadcast_to(p[:,:,None],(len(years),2,M))
    if len(target[0]):
        filled[i,target[0],target[1],:]=inverse_by_field(draw(p,target,par,rng,calibrators),target[1])
assert np.allclose(filled[:,:,:,0][observed],np.stack(list(map(panels.get,allcodes)))[observed])
np.savez_compressed(root/'joint_paths.npz',codes=allcodes,years=years,reported=observed,
                    values=filled.astype('float32'),calibration=calibrators)

def compare(sample,gap,ds,dt):
    v=filled.copy()
    if sample=='reported':
        v[~observed]=np.nan
        v=v[:,:,:,:1]
    else:
        for j,delta in enumerate([ds,dt]):
            v[:,:,j]+=delta*(~observed[:,:,j,None])
            if j==0 and args.stage==4:v[:,:,j]=np.maximum(0,v[:,:,j])
            elif j==0 or args.economic=="wage_share":v[:,:,j]=np.clip(v[:,:,j],0,100)
    # Anchor years comparable to Figure 5, with an additional separated-window variant.
    start=np.arange(5,20-gap); endpoints=[start,start+5,start+5+gap,start+15+gap]
    mask=np.logical_and.reduce([np.isfinite(v[...,0][:,k,:]).all(2) for k in endpoints])
    while True:
        new=mask&(mask.sum(1)>=2)[:,None]&(mask.sum(0)>=2)[None,:]
        if np.array_equal(new,mask):break
        mask=new
    ci,ai=np.where(mask);G=len(set(ci));N=len(ci)
    if G<10:return [dict(sample=sample,gap=gap,school_delta=ds,economic_delta=dt,direction=dr,systems=G,windows=N) for dr in ('school_first','economic_first')]
    fixed=pd.get_dummies(pd.DataFrame(dict(country=ci,anchor=ai)).astype(str),dtype=float)
    q,r,_=qr(fixed.to_numpy(),pivoting=True,mode='economic');q=q[:,:np.sum(abs(r.diagonal())>1e-8)]
    def resid(val):return val-q@(q.T@val)
    cells=[[resid(v[ci,k[ai],j]) for k in endpoints] for j in range(2)]
    groups=np.r_[0,np.where(np.diff(ci))[0]+1]
    out=[]
    for j,direction in enumerate(['school_first','economic_first']):
        s,e=cells[j],cells[1-j]
        bs=[];vs=[]
        for m in range(v.shape[-1]):
            controls=np.column_stack([s[0][:,m],e[0][:,m],e[1][:,m]-e[0][:,m]])
            x=s[1][:,m]-s[0][:,m];y=e[3][:,m]-e[2][:,m]
            a=np.column_stack([x,y]);x,y=(a-controls@np.linalg.lstsq(controls,a,rcond=None)[0]).T
            beta=x@y/(x@x)
            u=x*(y-beta*x)/(x@x)
            scores=np.add.reduceat(u,groups)
            var=(scores@scores)*(N-1)/(N-q.shape[1]-np.linalg.matrix_rank(controls)-1)*G/(G-1)
            bs.append(beta);vs.append(var)
        if len(bs)>1:est,se,df,fmi,mc=pool(np.array(bs),vs,G)
        else:est,se,df,fmi,mc=bs[0],np.sqrt(vs[0]),G-1,0,0
        w=student.ppf(.975,df)*se
        out.append(dict(sample=sample,gap=gap,school_delta=ds,economic_delta=dt,direction=direction,systems=G,
                        windows=N,with_school_imputation=np.logical_or.reduce([~observed[ci,k[ai],0] for k in endpoints]).sum(),
                        with_economic_imputation=np.logical_or.reduce([~observed[ci,k[ai],1] for k in endpoints]).sum(),
                        slope=est,low=est-w,high=est+w,p=2*student.sf(abs(est/se),df),fmi=fmi,mc_se=mc))
    return out
rows=[]
for gap in [0,1]:
    rows.extend(compare('reported',gap,0,0))
    delta={'log_gdp':.05,'complexity':.15,'wage_share':2}[args.economic]
    for ds,dt in product([-2,0,2],[-delta,0,delta]):
        rows.extend(compare('imputed',gap,ds,dt))
d=pd.DataFrame(rows)
p=d.p.dropna().sort_values()
d.loc[p.index,'holm_all']=np.minimum(1,np.maximum.accumulate(p*(len(d)-np.arange(len(p)))))
d.to_csv(root/'results.csv',index=False)
