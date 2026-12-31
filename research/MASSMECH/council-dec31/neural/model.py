"""Shared-trunk neural forecast of changes in country-year outcomes."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.linalg import cho_factor, cho_solve
from scipy.stats import t
import sys
root=Path(__file__).resolve().parent
targets=[
    'primary_pupils','lower_pupils','upper_pupils','tertiary_pupils',
    'primary_gross','lower_gross','upper_gross','tertiary_gross',
    'primary_completion','lower_completion','upper_completion',
    'primary_survey','lower_survey','upper_survey','first_degree_rate',
    'primary_teachers','lower_teachers','upper_teachers','tertiary_teachers',
    'primary_non_survival','primary_grade1_loss','lower_general_grade1_loss',
    'primary_age','lower_age','upper_age','tertiary_age','fertility','urban','electricity',
    'gdp_pc','employment_rate','adult_employment_rate','wage_emp','farm_jobs_share',
    'high_skill_jobs_share','public_admin_jobs_share','education_jobs_share',
    'y_youth_u','y_youth_emp','y_youth_lfp','y_neet','y_adult_u',
    'age_high_25','age25_grad','age_25_intermediate_ey','age_25_intermediate_uy',
    'age_25_advanced_ey','age_25_advanced_uy','jobs_skill_INT','jobs_skill_ADV',
    'lower_skilled','upper_skilled','upper_paid','upper_real_pay','upper_prime_informal',
    'public_budget','education_share','foreign_share','aid_net','observed_formal_share',
    'observed_real_monthly_pay','finance_b_wages_educ','finance_b_capex_educ']
def prepare(h):
    p=pd.read_csv(root/'panel.csv.gz').sort_values(['code','year']).reset_index(drop=True)
    assert p.groupby('code').year.diff().dropna().eq(1).all()
    values=p.select_dtypes(include='number').drop(columns='year').astype(float)
    group=p.code
    history=values-values.groupby(group).shift(3)
    out=values[targets].groupby(group).shift(-h)-values[targets]
    past=values[targets]-values[targets].groupby(group).shift(h)
    features=pd.concat([values,history.add_prefix('delta_'),p[['year']]],axis=1)
    return p,features,out,past
def standardize(a,train):
    x=a.to_numpy(float)
    n=np.isfinite(x[train]).sum(axis=0)
    keep=n>=30
    x=x[:,keep]
    mean=np.nanmean(x[train],axis=0)
    sd=np.nanstd(x[train],axis=0)
    sd=np.where(sd>1e-6,sd,1)
    z=np.clip((x-mean)/sd,-5,5)
    missing=np.isnan(z)
    z[missing]=0
    vary=missing[train].any(axis=0)
    names=a.columns[keep].to_numpy(dtype=str)
    return np.column_stack([z,missing[:,vary].astype(float)]),dict(mean=mean,sd=sd,names=names,mask=vary)
def train_mlp(x,y,seed=81,epochs=60):
    rng=np.random.default_rng(seed)
    mask=np.isfinite(y)
    counts=mask.sum(axis=0)
    weights=np.sqrt(len(y)/np.maximum(counts,1))
    y=np.nan_to_num(y)
    sizes=[x.shape[1],64,32,y.shape[1]]
    par=[]
    for m,n in zip(sizes[:-1],sizes[1:]):
        par.extend([rng.normal(0,np.sqrt(2/(m+n)),(m,n)),np.zeros(n)])
    mom=[np.zeros_like(a) for a in par]
    sq=[np.zeros_like(a) for a in par]
    step=0
    for epoch in range(epochs):
        for ix in np.array_split(rng.permutation(len(y)),max(1,len(y)//160)):
            step+=1
            a=x[ix]
            am=np.tanh(a@par[0]+par[1])
            bm=np.tanh(am@par[2]+par[3])
            pred=bm@par[4]+par[5]
            err=np.clip(pred-y[ix],-1.5,1.5)*mask[ix]*weights/len(ix)
            v=(err@par[4].T)*(1-bm**2)
            u=(v@par[2].T)*(1-am**2)
            grads=[a.T@u,u.sum(axis=0),am.T@v,v.sum(axis=0),bm.T@err,err.sum(axis=0)]
            for j,(w,g) in enumerate(zip(par,grads)):
                if not j%2:g=g+.0008*w
                mom[j]=.9*mom[j]+.1*g
                sq[j]=.999*sq[j]+.001*g*g
                w-=.0015*(mom[j]/(1-.9**step))/(np.sqrt(sq[j]/(1-.999**step))+1e-8)
    return par
def forward(x,p):
    return np.tanh(np.tanh(x@p[0]+p[1])@p[2]+p[3])@p[4]+p[5]
def ridge(x,y,z):
    out=np.full((len(z),y.shape[1]),np.nan)
    for j in range(y.shape[1]):
        m=np.isfinite(y[:,j])
        if m.sum()<40:continue
        a=x[m]
        center=a.mean(axis=0)
        b=a-center
        target=y[m,j]
        matrix=b.T@b
        matrix.flat[::len(matrix)+1]+=max(10,.25*len(a))
        w=cho_solve(cho_factor(matrix),b.T@(target-target.mean()))
        out[:,j]=(z-center)@w+target.mean()
    return out
def split_predict(p,features,y,past,train,test,split,fold,h):
    X,info=standardize(features,train)
    Y=y.to_numpy(float)
    eligible=np.isfinite(Y[train]).sum(axis=0)>=40
    target=Y[train][:,eligible]
    loc=np.nanmean(target,axis=0)
    scale=np.nanstd(target,axis=0)
    scale=np.where(scale>1e-6,scale,1)
    norm=np.clip((target-loc)/scale,-5,5)
    x=X[train]
    v=X[test]
    pred=forward(v,train_mlp(x,norm,seed=81+fold))*scale+loc
    linear=ridge(x,norm,v)*scale+loc
    records=[]
    for j,name in enumerate(np.array(targets)[eligible]):
        z=p.loc[test,['code','year','income_group']].copy()
        z['outcome']=name
        z['actual']=y.loc[test,name]
        z['base']=p.loc[test,name]
        z['previous']=past.loc[test,name]
        z['flat']=0.
        z['drift']=z.previous.fillna(0)
        z['network']=pred[:,j]
        z['ridge']=linear[:,j]
        z['split']=split
        z['fold']=fold
        z['h']=h
        z['n_train']=np.isfinite(target[:,j]).sum()
        records.append(z.dropna(subset=['actual']))
    return pd.concat(records,ignore_index=True)
def evaluate(allpred):
    rows=[]
    for (h,split),data in allpred.groupby(['h','split']):
        for scope,p in [('all',data),('LMIC',data[data.income_group.isin(['Low income countries','Lower middle income countries','Upper middle income countries'])])]:
            for name,g in p.groupby('outcome'):
                if g.code.nunique()<5:continue
                errors=g[['flat','drift','ridge','network']].sub(g.actual,axis=0)
                mae=errors.abs().groupby(g.code).mean()
                rmse=np.sqrt(errors.pow(2).groupby(g.code).mean().mean())
                n=len(mae)
                r=dict(h=h,split=split,scope=scope,outcome=name,countries=n,n=len(g),n_train_min=g.n_train.min(),n_train_max=g.n_train.max())
                for col in mae:
                    r[col]=mae[col].mean()
                    r[col+'_rmse']=rmse[col]
                for comp in ['ridge','flat','drift']:
                    diff=mae.network-mae[comp]
                    se=diff.std()/np.sqrt(n)
                    m=t.ppf(.975,n-1)*se
                    r['vs_'+comp]=diff.mean()
                    r['low_'+comp]=diff.mean()-m
                    r['high_'+comp]=diff.mean()+m
                    r['p_'+comp]=2*t.sf(abs(diff.mean()/se),n-1) if se else np.nan
                rows.append(r)
    results=pd.DataFrame(rows)
    from scipy.stats import false_discovery_control
    for _,v in results.groupby(['h','split','scope']):
        for other in ['ridge','flat','drift']:
            a=v['p_'+other].dropna()
            results.loc[a.index,'q_'+other]=false_discovery_control(a)
    return results
def run(h):
    p,x,y,past=prepare(h)
    ids=np.array(sorted(p.code.unique()))
    rng=np.random.default_rng(2026)
    folds={country:i%5 for i,country in enumerate(rng.permutation(ids))}
    f=p.code.map(folds)
    rows=[]
    for k in range(5):
        test=f.eq(k)
        train=~test&y.notna().any(axis=1)
        assert not set(p.code[train])&set(p.code[test])
        rows.append(split_predict(p,x,y,past,train,test,'country',k,h))
        print('country',h,k,flush=True)
    train=p.year.le(2016-h)&y.notna().any(axis=1)
    test=p.year.ge(2017)&p.year.le(2024-h)
    rows.append(split_predict(p,x,y,past,train,test,'time',0,h))
    predicted=pd.concat(rows,ignore_index=True)
    predicted.to_csv(root/f'predictions_{h}.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.8g')
    d=evaluate(predicted)
    d.to_csv(root/f'scores_{h}.csv',index=False,float_format='%.8g')
    print(d.query("scope=='all' and split=='country'")[['outcome','countries','n','flat','drift','network','ridge','q_ridge']].round(3).to_string(index=False))
    # Final fit uses all labelled observations, never the training scores as validation.
    train=y.notna().any(axis=1)
    Z,info=standardize(x,train)
    a=y[train].to_numpy(float)
    use=np.isfinite(a).sum(axis=0)>=40
    a=a[:,use]
    loc=np.nanmean(a,axis=0)
    scale=np.nanstd(a,axis=0)
    scale=np.where(scale>1e-6,scale,1)
    model=train_mlp(Z[train],np.clip((a-loc)/scale,-5,5))
    np.savez_compressed(root/f'network_{h}.npz',**info,targets=np.array(targets)[use],loc=loc,scale=scale,**{f'w{i}':w for i,w in enumerate(model)})
    print('saved',h,Z.shape,len(loc),flush=True)
if __name__=='__main__':run(int(sys.argv[1]))
