"""Rolling other-country simulated forecasts. Run in this directory after prepare.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import argparse,time

out = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--n',type=int,default=1000)
parser.add_argument('--edition',choices=['feb','nov'],default='feb')
parser.add_argument('--stage',choices=['primary','lower','upper'],default='upper')
parser.add_argument('--seed',type=int,default=72110)
args = parser.parse_args()
data = pd.read_csv(out/'panel.csv.gz').query("edition==@args.edition and stage==@args.stage").sort_values(['code','year'])
assert not data.duplicated(['code','year']).any()
key = args.edition+'-'+args.stage
codes = data.code.unique()
years = data.year.unique()
shape = (len(codes),len(years))
assert len(data)==np.prod(shape)
def grid(k):
    return data[k].to_numpy().reshape(shape)
clean = grid('clean')
fold = grid('fold')[:,0]
V = grid('valid')
H = grid('gross')
N = grid('net')
age = grid('age')
gdp = np.log(grid('income'))
gdp[~np.isfinite(gdp)] = 9
rate = np.stack([H,N],axis=2)
rate[~V] = np.nan
entry,duration = grid('entry'),grid('duration')
stable = np.zeros_like(V)
stable[:,1:] = (entry[:,1:]==entry[:,:-1])&(duration[:,1:]==duration[:,:-1])
change = np.diff(rate,axis=1,prepend=np.nan)
growth = np.diff(np.log(age),axis=1,prepend=np.nan)
growth = np.nan_to_num(growth).clip(-.2,.2)
event = np.zeros_like(V)
repeat = np.zeros_like(V)
valid = np.zeros_like(V)
for j in range(6,len(years)-3):
    flag = stable[:,j-5:j+4].all(axis=1)&V[:,[j-6,j-3,j,j+3]].all(axis=1)
    valid[:,j] = flag & V[:,j-1]
    before = H[:,j-3]-H[:,j-6]
    after = H[:,j]-H[:,j-3]
    event[:,j] = (before>3)&(abs(after)<=3)
    repeat[:,j] = (before>3)&(after>3)
def xmatrix(current,prior,older,income,age_change,year,kind,flag):
    gross,net = current[...,0],current[...,1]
    x = [np.ones_like(gross),gross/100,net/100,np.maximum(gross-80,0)/100,np.maximum(net-80,0)/100,
         np.maximum(net-95,0)/100,(income-9)/2,age_change*10,(year-2010)/10]
    if kind!='level':
        x.extend([prior[...,0]/10,prior[...,1]/10])
    if kind in ['long','pause']:
        x.extend([older[...,0]/10,older[...,1]/10])
    if kind=='pause':
        x.append(flag)
    return np.stack(np.broadcast_arrays(*x),axis=-1)
def regression(x,y,robust):
    b = np.linalg.lstsq(x,y,rcond=None)[0]
    if robust:
        for _ in range(6):
            resid = y-x@b
            scales = np.maximum(1.4826*np.median(np.abs(resid-np.median(resid,axis=0)),axis=0),.3)
            size = np.max(abs(resid/scales),axis=1)
            wt = np.sqrt(np.minimum(1,1.8/np.maximum(size,1e-6)))[:,None]
            b = np.linalg.lstsq(x*wt,y*wt,rcond=None)[0]
    return b,y-x@b
def sample_blocks(resid,rows,cols):
    cube = np.full((*shape,2),np.nan)
    cube[rows,cols] = resid
    k,j = np.where(np.isfinite(cube[:,:-2,0])&np.isfinite(cube[:,1:-1,0])&np.isfinite(cube[:,2:,0]))
    return np.stack([cube[k,j+h] for h in range(3)],axis=1)
def design(k,j,model):
    a = rate[k,j]
    prior = change[k,j] if model=='annual' else a-rate[k,j-3]
    older = rate[k,j-3]-rate[k,j-6]
    return xmatrix(a,prior,older,gdp[k,j],growth[k,j],years[j],model,event[k,j])
def simulate(k,j,model,b,resid,blocks,rng,method):
    n = args.n
    idx = rng.integers(0,len(resid),size=(n,len(k),3))
    innovation = resid[idx]
    if method=='block':
        idx = rng.integers(0,len(blocks),size=(n,len(k)))
        innovation = blocks[idx]
    elif method=='separate':
        innovation[:,:,:,1] = resid[rng.integers(0,len(resid),size=(n,len(k),3)),1]
    elif method=='persistent':
        # Allocate part of the residual variance to a country term estimated on the training dates.
        innovation = innovation*np.sqrt(1-persistent)+resid[rng.integers(0,len(resid),size=(n,len(k),1))]*np.sqrt(persistent)
    level = np.broadcast_to(rate[k,j],(n,len(k),2)).copy()
    prior = np.broadcast_to(change[k,j],level.shape).copy()
    for h in range(3):
        if model=='annual':
            x = xmatrix(level,prior,prior,gdp[k,j],growth[k,j],years[j]+h,model,0)
        else:
            # Hold the larger-window history fixed and advance the initial levels.
            x = xmatrix(level,rate[k,j]-rate[k,j-3],rate[k,j-3]-rate[k,j-6],
                        gdp[k,j],growth[k,j],years[j]+h,model,event[k,j] if h==0 else 0)
        move = x@b+innovation[:,:,h,:]
        new = np.clip(level+move,[.01,0.],[350.,100.])
        prior = new-level
        level = new
    gross,net = level[:,:,0],level[:,:,1]
    up = gross*age[k,j+3]>H[k,j]*age[k,j]
    join = (net>N[k,j])&up
    return np.stack([(gross-H[k,j]).mean(axis=0),(net-N[k,j]).mean(axis=0),up.mean(axis=0),
                     (net>N[k,j]).mean(axis=0),join.mean(axis=0)],axis=1)
records, diagnostics = [], []
for j in range(9,len(years)-3):
    if years[j]>2019:
        continue
    for f in sorted(set(fold)):
        k = np.flatnonzero(valid[:,j]&(fold==f))
        if not len(k):
            continue
        dates = np.arange(len(years))[None,:]
        candidates = V&stable&np.isfinite(change[:,:,0])&(dates<j)&(fold[:,None]!=f)
        # One-step predictions use the realized rate at the end of the next year as the training response.
        train = candidates & (dates+1<j)&np.roll(stable&V,-1,axis=1)
        i,h = np.where(train)
        if len(set(i))<30:
            continue
        y = change[i,h+1]
        X = design(i,h,'annual')
        b,resid = regression(X,y,True)
        blocks = sample_blocks(resid,i,h)
        if len(blocks)<30:
            continue
        cov = np.mean(resid**2)
        persistent = min(.6,max(0,np.mean(blocks[:,0,:]*blocks[:,2,:])/cov))
        diagnostics.append(dict(year=years[j],fold=f,train=len(i),blocks=len(blocks),countries=len(set(i)),persistent=persistent,
                                corr=np.corrcoef(resid.T)[0,1],gross_sd=np.std(resid[:,0]),net_sd=np.std(resid[:,1])))
        actual = rate[k,j+3]-rate[k,j]
        larger = (H[k,j+3]*age[k,j+3]>H[k,j]*age[k,j]).astype(float)
        net_up = (actual[:,1]>0).astype(float)
        both = larger*net_up
        def save(name,values):
            for loc,idx in enumerate(k):
                records.append(dict(code=codes[idx],year=years[j],model=name,paused=event[idx,j],continued=repeat[idx,j],
                                    clean=clean[idx,j-6:j+4].all(),gross=H[idx,j],net=N[idx,j],age_change=100*np.log(age[idx,j+3]/age[idx,j]),
                                    gross_change=actual[loc,0],net_change=actual[loc,1],roll_up=larger[loc],net_up=net_up[loc],both=both[loc],
                                    **dict(zip(['gross_pred','net_pred','roll_prob','net_prob','both_prob'],values[loc]))))
        seed = args.seed+100*years[j]+f
        for method in ['iid','block','persistent','separate']:
            val = simulate(k,j,'annual',b,resid,blocks,np.random.default_rng(seed),method)
            save('annual_'+method,val)
        # An annual forecast based on the preceding three years, with their values available at origin.
        prior_ix = (h>=6)&np.isfinite(rate[i,h-3,0])&np.isfinite(rate[i,h-6,0])&np.array([stable[q,c-5:c+1].all() for q,c in zip(i,h)])
        previous = design(i[prior_ix],h[prior_ix],"long")
        beta3,res3 = regression(previous,y[prior_ix],True)
        save("annual_long",simulate(k,j,"long",beta3,res3,sample_blocks(res3,i[prior_ix],h[prior_ix]),np.random.default_rng(seed),"iid"))
        beta,r = regression(X,y,False)
        save('annual_ols',simulate(k,j,'annual',beta,r,sample_blocks(r,i,h),np.random.default_rng(seed),'iid'))
        # Direct three-year estimates use only earlier, completed outcomes.
        ix,t0 = np.where(valid&(dates+3<j)&(fold[:,None]!=f))
        if len(set(ix))<30:
            continue
        delta = rate[ix,t0+3]-rate[ix,t0]
        def direct(name,estimate,res):
            rng = np.random.default_rng(seed)
            sims = estimate[None,:,:]+res[rng.integers(0,len(res),size=(args.n,len(k)))]
            ending = np.clip(rate[k,j]+sims,[.01,0],[350,100])
            more = ending[:,:,0]*age[k,j+3]>H[k,j]*age[k,j]
            higher = ending[:,:,1]>N[k,j]
            save(name,np.column_stack([(ending-rate[k,j]).mean(axis=0),more.mean(axis=0),higher.mean(axis=0),(higher&more).mean(axis=0)]))
        direct('flat',np.zeros_like(actual),np.zeros_like(delta))
        direct('mean',np.broadcast_to(delta.mean(axis=0),actual.shape),delta-delta.mean(axis=0))
        for name in ['level','long','pause']:
            x = design(ix,t0,name)
            coef,res = regression(x,delta,True)
            direct(name,design(k,j,name)@coef,res)
results = pd.DataFrame(records)
assert not results.duplicated(['code','year','model']).any()
results = results[results.groupby(['code','year']).model.transform('nunique').eq(11)]
results.to_csv(out/f'{key}-predictions.csv.gz',compression={'method':'gzip','mtime':0},index=False)
pd.DataFrame(diagnostics).to_csv(out/f'{key}-calibration.csv',index=False)
print(key,results.groupby('model').size().to_dict(),flush=True)
print(results[results.paused].groupby('model')[['net_change','net_pred','gross_change','gross_pred','roll_up','roll_prob']].mean().round(3).to_string())
