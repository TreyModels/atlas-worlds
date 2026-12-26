"""Impute primary intake within reported brackets conditional on school rolls and age populations."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.linalg import qr
from scipy.stats import t
import impute
from pooling import pool

out=Path(__file__).resolve().parent
base=Path(sys.argv[1])
panel=pd.read_csv(base/'study/cross-level-dec26/annual_panel.csv.gz')
impute.YEARS=np.arange(panel.year.min(),panel.year.max()+1)
years=impute.YEARS
data={}
variables=['lower_roll','primary_age','lower_age']
for code,d in panel.groupby('code'):
    q=d.set_index('year').reindex(years)
    y=q.primary_intake.where(q.primary_intake>0).to_numpy()
    idx=np.flatnonzero(np.isfinite(y))
    if len(idx)<2:continue
    features=[(years-2000)/10]
    for v in variables:
        for lag in [-6,-3,0,3,6]:
            z=np.log(q[v].where(q[v]>0)).shift(-lag)
            features.extend([z.fillna(0).to_numpy()/10,z.isna().astype(float).to_numpy()])
    data[code]=(idx,np.log(y),np.column_stack(features),y)
rng=np.random.default_rng(34512)
fit=impute.posterior(data)
paths=impute.draw_paths(fit,data,rng,np.exp)
impute.save_draws(out/"draws"/"primary-gross-intake.npz",data,paths)
v=impute.validation(data,np.random.default_rng(25617),np.exp)
v.to_csv(out/'intake_validation.csv',index=False,float_format='%.8g')
res=[]
for cap in [0,5,10,len(years)]:
    rows=[]; intake=[]
    for code,d in panel.groupby('code'):
        if code not in paths:continue
        q=d.set_index('year').reindex(years)
        idx=data[code][0]; vals=q[variables].where(q[variables]>0).to_numpy()
        for i in range(3,len(years)-3):
            end=np.array([i-3,i,i+3]);e=vals[end]
            if not np.isfinite(e).all() or end.min()<idx.min() or end.max()>idx.max():continue
            missing=end[~np.isin(end,idx)]
            if any(idx[idx>j].min()-idx[idx<j].max()>cap for j in missing):continue
            b,p,l=(100*np.log(e)).T
            rows.append((code,years[i],*np.diff(b),b[0],*np.diff(p),*np.diff(l),len(missing)>0))
            intake.append(100*np.log(paths[code][:,end]*e[:,1]/100))
    d=pd.DataFrame(rows,columns=['code','year','prior','y','b0','p0','p1','l0','l1','filled'])
    take=d.groupby('code').code.transform('size').ge(2)
    A=np.stack(intake)[take];d=d[take]
    flags=pd.get_dummies(d[['code','year']].astype(str),drop_first=True,dtype=float)
    C=np.column_stack([np.ones(len(d)),flags,d[['prior','b0','p0','p1','l0','l1']]])
    Q,R,_=qr(C,pivoting=True,mode='economic');rank=sum(abs(R.diagonal())>1e-8);Q=Q[:,:rank]
    def absorb(v):return v-Q@(Q.T@v)
    by=absorb(d.y.to_numpy())[:,None];x=absorb(A[:,:,1]-A[:,:,0]);a=absorb(A[:,:,0])
    x-=a*((x*a).sum(axis=0)/(a*a).sum(axis=0))
    y=by-a*((by*a).sum(axis=0)/(a*a).sum(axis=0))
    slope=(x*y).sum(axis=0)/(x*x).sum(axis=0)
    score=x*(y-x*slope)/(x*x).sum(axis=0)
    summed=pd.DataFrame(score).groupby(d.code.to_numpy()).sum()
    n,g=len(d),len(summed)
    var=(summed*summed).sum(axis=0)*(g/(g-1))*((n-1)/(n-rank-2))
    b,se,df,frac,mc=pool(slope,var,g);width=t.ppf(.975,df)*se
    vals=100*(1.1**np.array([b,b-width,b+width])-1)
    res.append(dict(gap_cap=cap,systems=g,windows=n,imputed_windows=d.filled.sum(),elasticity=b,
                    percent=vals[0],lo=vals[1],hi=vals[2],df=df,missing_variance=frac,mc_se_elasticity=mc))
results=pd.DataFrame(res)
ref=pd.read_csv(base/'study/mass-schooling-figures/textbook_progression.csv').iloc[0]
assert abs(results.iloc[0].percent-ref.percent_estimate)<1e-5 and results.iloc[0].systems==ref.systems
results.to_csv(out/'intake_mi.csv',index=False,float_format='%.9g')
