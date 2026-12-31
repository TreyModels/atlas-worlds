"""Run from MASSMECH. Re-create the pause selection on complete simulated country paths."""
from pathlib import Path
import numpy as np
import pandas as pd
import argparse
from time import monotonic

parser = argparse.ArgumentParser()
parser.add_argument('--stage', choices=['primary','lower','upper','tertiary'],required=True)
parser.add_argument('--replications',type=int,default=2000)
parser.add_argument('--seed',type=int,default=73114)
parser.add_argument('--pilot',action='store_true')
parser.add_argument('--cut',type=int,default=0)
args = parser.parse_args()
root = Path(__file__).resolve().parent
stage = args.stage
p = pd.read_csv('trajectories/data/panel.csv.gz').query('stage==@stage').sort_values(['code','year'])
s = pd.read_csv('trajectories/data/school_structure.csv.gz').query('stage==@stage')
p = p.merge(s,on=['code','year','stage'],how='left',validate='1:1')
p['ratio'] = 100*p.roll/p.age
p = p.sort_values(['code','year'])
nc = p.code.nunique()
ny = p.year.nunique()
assert len(p)==nc*ny and p.groupby('code').year.diff().dropna().eq(1).all()
def grid(k):
    return p[k].to_numpy().reshape(nc,ny)
years = grid('year')[0]
code = grid('code')[:,0]
fold = grid('fold')[:,0]
age = grid('age').astype(float)
ratio = grid('ratio').astype(float)
ratio[~(age>0)] = np.nan
valid = np.isfinite(ratio)&(ratio>0)
clean = grid('clean')==1
entry = grid('entry')
duration = grid('duration_y') if 'duration_y' in p else grid('duration')
lx = np.log(grid('income'))
lx = np.where(np.isfinite(lx),lx,9)
pop = np.nan_to_num(np.diff(np.log(age),axis=1,prepend=np.nan)).clip(-.2,.2)
region = pd.get_dummies(p.region,dtype=float).to_numpy().reshape(nc,ny,-1)[:,:,1:]
base = np.concatenate([np.stack([np.ones_like(ratio),lx-9,(grid('year')-2010)/10,pop*10],axis=2),region],axis=2)
stable = np.ones_like(valid)
if stage!='tertiary':
    for x in [entry,duration]:
        stable[:,1:] &= x[:,1:]==x[:,:-1]
pair = valid[:,1:]&valid[:,:-1]&stable[:,1:]
obs = np.diff(ratio,axis=1)
fit = np.zeros((nc,4))
params = []
pools = {}
def spline(x):
    return np.stack([x/100,np.maximum(x-50,0)/100,np.maximum(x-80,0)/100,np.maximum(x-100,0)/100],axis=-1)
x = np.concatenate([base[:,1:,:],spline(ratio[:,:-1])],axis=2)
for fold_id in sorted(set(fold)):
    use = pair&(fold[:,None]!=fold_id)
    if args.cut:
        use &= years[1:]<=args.cut
    y = obs[use]
    X = x[use]
    b = np.linalg.lstsq(X,y,rcond=None)[0]
    resid = y-X@b
    # Huber weights reduce reliance on single-year changes in reporting.
    for _ in range(8):
        scale = max(1.4826*np.median(np.abs(resid-np.median(resid))),.1)
        wt = np.sqrt(np.minimum(1,1.5*scale/np.maximum(abs(resid),1e-8)))
        b = np.linalg.lstsq(X*wt[:,None],y*wt,rcond=None)[0]
        resid = y-X@b
    raw = np.full_like(obs,np.nan)
    raw[use] = resid
    winsor = raw.clip(-4*scale,4*scale)
    def cov(k):
        if k==0:
            return np.nanmean(winsor**2)
        return np.nanmean(winsor[:,k:]*winsor[:,:-k])
    c = [cov(k) for k in range(5)]
    country = max(0,min(np.mean(c[2:]),c[0]*.6))
    err = max(0,min(country-c[1],(c[0]-country)*.45))
    rho = np.clip((c[1]-country)/(c[0]-country),-.65,.65)
    annual = np.sqrt(max(c[0]-country-2*err,0))
    pool = resid-resid.mean()
    pools[fold_id] = pool
    fit[fold==fold_id] = [np.sqrt(country),np.sqrt(err),annual,rho]
    params.append(dict(fold=fold_id,years=len(y),scale=scale,mean=np.mean(y),country_sd=np.sqrt(country),
                       error_sd=np.sqrt(err),annual_sd=annual,rho=rho,**{'cov'+str(i):v for i,v in enumerate(c)}))
    if fold_id==0:
        betas = np.zeros((nc,len(b)))
    betas[fold==fold_id] = b
pd.DataFrame(params).to_csv(root/f'{args.stage}-{args.cut}-parameters.csv',index=False)
print(args.stage,args.cut,pd.DataFrame(params).round(2).to_string(index=False),flush=True)
drift = np.sum(base*betas[:,None,:base.shape[2]],axis=2)
coef = betas[:,base.shape[2]:]/100
def trend(value,j):
    z = drift[:,j]+coef[:,0]*value
    for k,hinge in enumerate([50,80,100],1):
        z += coef[:,k]*np.maximum(value-hinge,0)
    return z.clip(-8,8)
def candidate():
    check = np.zeros_like(valid)
    for t in range(6,ny-3):
        if years[t]>2019 or (args.cut and years[t]<2012):
            continue
        check[:,t] = valid[:,[t-6,t-3,t,t+3]].all(axis=1)&stable[:,t-5:t+4].all(axis=1)
    return check
support = candidate()
mask = support[:,6:-3]
age0 = np.where(mask,age[:,6:-3],1)
age3 = np.where(mask,age[:,9:],1)
clean_mask = mask.copy()
for j in range(10):
    clean_mask &= clean[:,j:ny-9+j]
def select(r):
    a = r[:,:,6:-3]
    prior = r[:,:,3:-6]-r[:,:,:-9]
    change = a-r[:,:,3:-6]
    later = r[:,:,9:]-a
    return a,prior,change,later
a0,pr0,ch0,post0 = select(ratio[None,:,:])
observed = mask&(pr0[0]>3)&(ch0[0]>=-3)
if not args.cut:
    ref = pd.read_csv('did-dec31/pause_windows.csv').query('stage==@stage')
    expected = set(zip(ref.code,ref.t))
    rows,cols = np.where(observed)
    found = set(zip(code[rows],years[6:-3][cols]))
    assert expected==found,(sorted(expected-found)[:10],sorted(found-expected)[:10])
print('candidate',mask.sum(),'observed',observed.sum(),'paused',(observed&(ch0[0]<=3)).sum(),flush=True)
def weight(v):
    u = v/np.maximum(1,v.sum(axis=2,keepdims=True))
    return u/np.maximum(1,u.sum(axis=(1,2),keepdims=True))
def estimate(r,alt=None):
    a,prior,change,later = select(r)
    if alt is not None:
        a = alt[:,:,6:-3]
        later = r[:,:,9:]-a
    growth = 100*np.log(np.maximum(a+later,.01)/np.maximum(a,.01)*age3/age0)
    cases = []
    for tag,limit in [('main',3),('clean',3),('first',3),('five',5)]:
        chosen = mask & (prior>limit)&(change>=-limit)
        if tag=='clean':
            chosen &= clean_mask
        if tag=='first':
            chosen &= chosen.cumsum(axis=2)==1
        pause = chosen & (change<=limit)
        rising = chosen & (change>limit)
        common = pause.any(axis=1)&rising.any(axis=1)
        q = pause & common[:,None,:]
        w = weight(q)
        ctrl = weight(rising&common[:,None,:])
        ctrl *= w.sum(axis=1,keepdims=True)/np.maximum(ctrl.sum(axis=1,keepdims=True),1e-12)
        units = q.any(axis=2).sum(axis=1)
        cr = (rising & common[:,None,:]).any(axis=2).sum(axis=1)
        def avg(arr,ww=w):
            return (ww*np.nan_to_num(arr)).sum(axis=(1,2))
        selected = dict(n=q.sum(axis=(1,2)),systems=units,controls=cr,prior=avg(prior),change=avg(change),
                        base=avg(a),later=avg(later),restart=avg(100*(later>limit)),growth=avg(growth),
                        positive=avg(100*(growth>0)),control_positive=avg(100*(growth>0),ctrl),
                        positive_gap=avg(100*(growth>0),w-ctrl),later_gap=avg(later,w-ctrl),
                        growth_gap=avg(growth,w-ctrl),incidence=avg(100*pause,weight(mask[None,:,:])),
                        dispersion=np.sqrt(np.maximum(avg(later**2)-avg(later)**2,0)))
        cases.append(pd.DataFrame(selected).assign(sample=tag))
    return pd.concat(cases,ignore_index=True)
data = estimate(ratio[None,:,:])
data.to_csv(root/f'{args.stage}-{args.cut}-observed.csv',index=False)
print(data[['sample','n','systems','later','positive','positive_gap']].round(2).to_string(index=False),flush=True)
def draw(n,seed):
    rng = np.random.default_rng(seed)
    noise = rng.normal(size=(n,nc,ny))
    country = rng.normal(size=(n,nc,1))
    errors = rng.normal(size=(n,nc,ny))
    unrelated = rng.normal(size=(n,nc,ny))
    empirical = np.empty_like(noise)
    for k in pools:
        empirical[:,fold==k,:] = rng.choice(pools[k],(n,(fold==k).sum(),ny))
    v,e,a,rho = fit.T
    previous = noise.copy()
    for j in range(1,ny):
        previous[:,:,j] = rho*previous[:,:,j-1]+np.sqrt(1-rho**2)*noise[:,:,j]
    base_sd = np.sqrt(a**2+2*e**2)[None,:,None]
    offset = country*v[None,:,None]
    err = e[None,:,None]
    for name,innov,scale in [('independent',noise*base_sd,0),('serial',previous*base_sd,0),
                            ('estimated',noise*a[None,:,None],err),('level_noise',noise*base_sd/np.sqrt(2),base_sd/2),
                            ('empirical',empirical,0),('constant',np.zeros_like(noise),0)]:
        y = np.zeros_like(noise)
        y[:,:,0] = np.nan_to_num(ratio[:,0])
        for j in range(1,ny):
            initial = np.nan_to_num(ratio[:,j])
            move = trend(y[:,:,j-1],j)
            if name=='constant':
                move = np.broadcast_to(np.array([q['mean'] for q in params])[fold],move.shape)
            elif name!='empirical':
                move += offset[:,:,0]
            next_level = np.clip(y[:,:,j-1]+move+innov[:,:,j],.01,350)
            y[:,:,j] = np.where(pair[:,j-1],next_level,initial)
        if name in ['level_noise','estimated']:
            noise_mask = np.column_stack([np.zeros(nc,dtype=bool),pair])
            values = np.maximum(y+errors*scale*noise_mask,.01)
            second = np.maximum(y+unrelated*scale*noise_mask,.01)
            yield name,estimate(values)
            yield name+'_separate',estimate(values,second)
        else:
            yield name,estimate(y)
def run():
    rows = []
    n = 40
    target = n if args.pilot else args.replications
    start = monotonic()
    for i in range(0,target,n):
        for name,frame in draw(min(n,target-i),args.seed+i):
            rows.append(frame.assign(model=name,replication=frame.groupby('sample').cumcount()+i))
        if not i%400:
            print('completed',i+n,'seconds',round(monotonic()-start,1),flush=True)
    result = pd.concat(rows,ignore_index=True)
    result.to_csv(root/f'{args.stage}-{args.cut}-draws.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    print('elapsed',round(monotonic()-start,1),flush=True)
if __name__=='__main__':
    run()
