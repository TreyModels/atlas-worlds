"""Run the locked historical forecast comparisons. No network or source data required."""
import os
for v in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[v]='1'
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from collections import Counter

HERE = Path(__file__).resolve().parent
ACTORS = ['H','W','G']
DEM = ['logAge','logIncome','dAge','dIncome']
BASE = ['E','E2','dE'] + DEM
EXT = ACTORS + ['P','peerE','peerChange']
SEED = 20261229
COUNTRY = 'country_time'
TIME = 'time'
MODELS = ['zero','trend','B','H','W','G','P','D','A','squares','M']
LOG = []
MASKED = []

def read_panel():
    x = pd.read_csv(HERE/'input.csv.gz',low_memory=False, float_precision='round_trip')
    assert x.groupby(['stage','code']).year.nunique().eq(27).all()
    assert x.groupby(['stage','code']).year.diff().dropna().eq(1).all()
    x['fold'] = x.code.map({c:int(hashlib.sha256(c.encode()).hexdigest(),16)%5 for c in x.code.unique()})
    x['band'] = np.select([x.income.between(0,20000,inclusive='neither'),x.income.ge(20000)],
                          ['below_20000','at_least_20000'],default='unavailable')
    x['E'] = (100*x['roll']/x.age).where(x['roll'].gt(0)&x.age.gt(0))
    x['E2'] = x.E**2
    x['G'] = np.log(x.real_total.where(x.real_total>0)/x.population.where(x.population>0))
    x['logAge'] = np.log(x.age.where(x.age>0))
    x['logIncome'] = np.log(x.income.where(x.income>0))
    x['notes'] = x.notes.fillna('')
    group = x.groupby(['stage','code'])
    for c in ['E','logAge','logIncome']+ACTORS:
        x['d'+c.removeprefix('log')] = x[c]-group[c].shift(3)
        if c in ACTORS+['E']:
            x['target_'+c] = group[c].shift(-3)-x[c]
    for c in ['source','notes']:
        x.loc[~x[c].eq(group[c].shift(3)),'dW'] = np.nan
        x.loc[~x[c].eq(group[c].shift(-3)),'target_W'] = np.nan
    x['ready'] = x[BASE].notna().all(axis=1)
    x['base'] = x.ready & x.target_E.notna()
    x['levels'] = x.base & x[ACTORS+['P']].notna().all(axis=1)
    x['changes'] = x.base & x[['dH','dW','dG','P']].notna().all(axis=1)
    x['donor'] = x.base & x.P.notna() & x[ACTORS].notna().sum(axis=1).ge(2)
    for c in ACTORS:
        x['reverse_'+c] = x.ready & x[['d'+c,'target_'+c]].notna().all(axis=1)
    x['agency_flag'] = x[['roll_flag','age_flag','private_share_flag','public_share_flag','hhGDP_flag','spend_flag']].fillna('').apply(lambda v:v.str.contains('EST')).any(axis=1)
    return x[x.year.between(2001,2021)].copy()

def peers(x,fold):
    # Peers can report E and its past change even if t+3 is absent. Never filter on future records.
    ok = x.fold.ne(fold) & x.dE.notna()
    vals = x[['E','dE']].where(ok,axis=0).fillna(0.)
    n = ok.astype(int)
    r = [x.year,x.region]
    nr = n.groupby(r).transform('sum')-n
    ng = n.groupby(x.year).transform('sum')-n
    assert ng.min()>=3
    result = x.copy()
    result['nRegional'] = nr
    for c,d in zip(['E','dE'],['peerE','peerChange']):
        tot = vals[c].groupby(r).transform('sum')-vals[c]
        glob = vals[c].groupby(x.year).transform('sum')-vals[c]
        result[d] = (tot/nr.where(nr>=3)).where(nr>=3,glob/ng)
    return result

def standard(z,n,w):
    """Weighted training moments. z dimensions = draws, observations, features."""
    tr = z[:,:n]
    mean = (tr*w[None,:,None]).sum(axis=1,keepdims=True)
    sd = np.sqrt((((tr-mean)**2)*w[None,:,None]).sum(axis=1,keepdims=True))
    return np.where(sd<1e-10,0.,(z-mean)/np.where(sd<1e-10,1.,sd))

def regress(z,y,n,w):
    design = z[:,:n]
    dw = (design*w[None,:,None]).transpose(0,2,1)
    lhs = dw@design + .1*np.eye(z.shape[-1])
    mu = y@w
    rhs = dw@(y-mu)[:,None]
    slopes = np.linalg.solve(lhs,rhs)
    fitted = (z[:,n:]@slopes)[:,:,0]+mu
    assert np.isfinite(fitted).all()
    return fitted.mean(axis=0)

def draw_donors(frame,n,w,meta):
    """Missing one of H,W,G. Same 30 random donor tables across candidate regressions."""
    rng = np.random.default_rng(int(hashlib.sha256(str(meta).encode()).hexdigest()[:12],16))
    codes = frame.code.to_numpy()
    raw = frame[BASE+EXT].to_numpy(float)
    j0 = len(BASE)
    missing = np.isnan(raw[:,j0:j0+3])
    assert missing.sum(axis=1).max()<=1
    filled = np.repeat(raw[None,:,:],30,axis=0)
    donors = np.where(~missing[:n].any(axis=1))[0]
    if len(donors)<10 or len(set(codes[donors]))<2:
        return None
    weights = w[donors]/w[donors].sum()
    for j,c in enumerate(ACTORS):
        rest = [*range(j0),j0+3]+[j0+s for s in range(3) if s!=j]
        wanted = np.where(missing[:,j] | ((np.arange(len(raw))>=n)&~missing.any(axis=1)))[0]
        if not len(wanted):
            continue
        ref = raw[donors][:,rest]
        sd = np.sqrt(weights @ ((ref-weights@ref)**2))
        sd[sd<1e-10]=1.
        dist = (((raw[wanted,None,:][:,:,rest]-ref[None,:,:])/sd)**2).sum(axis=2)
        dist[codes[wanted,None]==codes[donors][None,:]]=np.inf
        if np.any(np.isfinite(dist).sum(axis=1)<10):
            return None
        near = donors[np.argsort(dist,axis=1,kind='stable')[:,:10]]
        choices = near[np.arange(len(wanted))[None,:],rng.integers(0,10,size=(30,len(wanted)))]
        assert (choices<n).all() and (codes[choices]!=codes[wanted][None,:]).all()
        draws = raw[choices,j0+j]
        miss = missing[wanted,j]
        filled[:,wanted[miss],j0+j] = draws[:,miss]
        for k in np.where(~miss)[0]:
            row = wanted[k]
            assert row>=n
            v = raw[row,j0+j]
            q = draws[:,k]
            MASKED.append(dict(**meta,code=codes[row],region=frame.region.iat[row],actor=c,truth=v,
                               pred=q.mean(),q05=np.quantile(q,.05),q95=np.quantile(q,.95),
                               donor_mean=raw[donors,j0+j].mean()))
    return np.concatenate([filled,np.repeat(missing[None,:,:].astype(float),30,axis=0)],axis=2)

def predict(frame,n,meta):
    case = meta['case']
    names = frame.code.to_numpy()[:n]
    freq = Counter(names)
    w = np.array([1/freq[c] for c in names])/len(freq)
    assert np.isclose(w.sum(),1.)
    rev = case.startswith('reverse_')
    c = case[-1] if rev else 'E'
    y = frame['target_'+c].to_numpy()
    out = {'zero':np.zeros(len(frame)-n),'trend':frame['d'+c].to_numpy()[n:]}
    if rev:
        raw = frame[[c,'d'+c]+DEM+['E','dE']].to_numpy()
        raw = np.c_[raw[:,0]**2,raw]
        z = standard(raw[None,:,:],n,w)
        for model,zz in [('own',z[:,:,:-2]),('with_E',z)]:
            out[model] = regress(zz,y[:n],n,w)
    else:
        if case=='donor':
            raw = draw_donors(frame,n,w,meta)
            if raw is None:
                return None
        else:
            cols = BASE+(['dH','dW','dG']+EXT[3:] if case=='changes' else EXT)
            raw = frame[cols].to_numpy()[None,:,:]
        z = standard(raw,n,w)
        j = len(BASE)
        b = np.concatenate([z[:,:,:j],z[:,:,j+len(EXT):]],axis=-1)
        h,wage,g = z[:,:,j],z[:,:,j+1],z[:,:,j+2]
        pair = np.stack([h*wage,h*g,wage*g,h*wage*g],axis=-1)
        def add(x1,x2):
            return np.concatenate([x1,x2],axis=-1)
        designs = {'B':b,'A':z,'M':add(z,standard(pair,n,w)),
                   'squares':add(z,standard(z[:,:,j:j+3]**2,n,w))}
        for i,name in enumerate(['H','W','G','P','D']):
            designs[name] = add(b,z[:,:,j+i:j+i+(2 if name=='D' else 1)])
        for name in MODELS[2:]:
            out[name] = regress(designs[name],y[:n],n,w)
    result = frame.iloc[n:][['code','region','band','agency_flag','nRegional','peerE','peerChange']].copy()
    result['actual'] = y[n:]
    for name,v in {**meta,**out}.items():
        result[name] = v
    return result

def run_forecast(x):
    all_results = []
    for stage,panel in x.groupby('stage'):
        for fold in [-1,0,1,2,3,4]:
            f = peers(panel,fold)
            cases = ['levels'] if fold<0 else ['levels','changes','donor','reverse_H','reverse_W','reverse_G']
            for case in cases:
                rows = f[f[case]]
                train_pool = rows[rows.fold!=fold]
                tests = rows if fold<0 else rows[rows.fold==fold]
                for t in range(2013,2022):
                    train = train_pool[train_pool.year+3<=t]
                    test = tests[tests.year.eq(t)]
                    if fold>=0:
                        assert not set(train.code)&set(test.code)
                    assert (train.year+3<=t).all()
                    meta = dict(stage=stage,case=case,split=TIME if fold<0 else COUNTRY,fold=fold,origin=t)
                    log = dict(**meta,n_train=len(train),countries_train=train.code.nunique(),
                               last_target=train.year.max()+3,n_test=len(test),status='scored')
                    LOG.append(log)
                    if len(train)<40 or train.code.nunique()<12:
                        log['status']='sparse_train'
                    elif not len(test):
                        log['status']='no_test_rows'
                    else:
                        res = predict(pd.concat([train,test],ignore_index=True),len(train),meta)
                        if res is None:
                            log['status']='sparse_donors'
                        else:
                            all_results.append(res)
        print(stage,'done',flush=True)
    out = pd.concat(all_results,ignore_index=True)
    assert not out.duplicated(['case','stage','split','code','origin']).any()
    return out

def save(d,name):
    d.to_csv(HERE/(name+'.csv'),index=False,float_format='%.12g')

def report_coverage(x):
    x = x.copy()
    for var in ['H','W','G','P']:
        x['has_'+var] = x.base & x[var].notna()
    rows = []
    for dims in [['stage','year'],['stage','region'],['stage','band'],['stage','code'],['stage']]:
        for k,g in x[x.year.ge(2013)].groupby(dims):
            groups = dict(zip(dims,k if isinstance(k,tuple) else (k,)))
            m = dict(**groups,partition=dims[-1],potential=len(g),systems=g.code.nunique())
            for c in ['ready','base','has_H','has_W','has_G','has_P','levels','changes','donor','reverse_H','reverse_W','reverse_G']:
                m[c] = int(g[c].sum())
                m[c+'_systems'] = g[g[c]].code.nunique()
            rows.append(m)
    save(pd.DataFrame(rows),'coverage')

if __name__=='__main__':
    x = read_panel()
    report_coverage(x)
    y = run_forecast(x)
    save(y,'predictions')
    save(pd.DataFrame(LOG),'folds')
    save(pd.DataFrame(MASKED),'masked')
    print(y.groupby(['case','stage','split']).code.agg(['size','nunique']))
