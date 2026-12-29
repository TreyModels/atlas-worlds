"""Shared signed response equations. No outcome after origin enters a predictor."""
import os
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[name]='1'
import pandas as pd, numpy as np
from pathlib import Path
from scipy.spatial.distance import cdist
D=Path(__file__).resolve().parent
R=D/'results'
S=['primary','secondary','tertiary']
K=['capital','position','floor','diffusion','family','state','firm','reinforce']
MODELS={'development':[], 'human':['capital'],'competition':['position','floor'],'diffusion':['diffusion'],
        'motor':[k for k in K if k!='diffusion']}
MAIN=list(MODELS)
# The joint response needs the family, public and employer mechanisms.
for k in ['capital','position','floor','state','firm','reinforce','family']:
    MODELS['without_'+k]=[a for a in MODELS['motor'] if a!=k and not
        (a=='reinforce' and k in ('family','state','firm')) and not (k=='firm' and a=='floor')]
MODELS['motor_diffusion']=K
BASE=['E','E2','dE','inc','dinc','ageLog','dageLog','urban','fertility','wage_emp']
EXTRA=['W','H','G','dW','dG','dH','dY','P','pastE','priorStep','nextStep','peer','trend']
TARGETS=['E','G','H','W','Y']
draws=np.random.default_rng(126301).uniform(.04,.60,(2048,len(K)))
THETA={k:draws*np.array([j in v for j in K])[None,:] if v else np.zeros((1,len(K))) for k,v in MODELS.items()}
def save(d,file):
    d.to_csv(R/(file+'.csv'),index=False,float_format='%.11g')
def panel():
    x=pd.read_csv(D/'data/national.csv.gz',low_memory=False)
    assert x.groupby(['code','stage']).year.diff().dropna().eq(1).all()
    x['E']=(100*x['roll']/x.age).where((x['roll']>0)&(x.age>0))
    x['E2']=x.E**2
    x['G']=100*np.log((x.real_total/x.population).where((x.real_total>0)&(x.population>0)))
    for v,c in [('Y','productivity'),('ageLog','age'),('inc','income')]:
        x[v]=100*np.log(x[c].where(x[c]>0))
    x['notes']=x.notes.fillna('')
    g=x.groupby(['code','stage'])
    for c in TARGETS+['ageLog','inc']:
        x['d'+c]=x[c]-g[c].shift(3)
        if c in TARGETS:x['out'+c]=g[c].shift(-3)-x[c]
    for c in ['source','notes']:
        x.loc[~x[c].eq(g[c].shift(3)),'dW']=np.nan
        x.loc[~x[c].eq(g[c].shift(-3)),'outW']=np.nan
    # Older exposure proxy, no alignment with precise labour-force entry is claimed.
    x['pastE']=g.E.shift(10)
    for key,m in [('priorStep',{'primary':'secondary','secondary':'tertiary'}),
                  ('nextStep',{'tertiary':'secondary','secondary':'primary'})]:
        z=x[['code','year','stage','dE']].copy()
        z['stage']=z.stage.map(m)
        x=x.merge(z.dropna(subset=['stage']).rename(columns={'dE':key}),on=['code','year','stage'],how='left',validate='1:1')
    x['flagged']=x[['roll_flag','age_flag','hhGDP_flag','spend_flag']].fillna('').apply(lambda q:q.str.contains('EST')).any(axis=1)
    return x
def peers(x,allowed):
    x=x.copy()
    ok=x.fold.isin(allowed)&x.dE.notna()
    key=['region','year','stage']
    for var,label in [('E','peer'),('dE','trend')]:
        v=x[var].where(ok,0.)
        gr=[x[c] for c in key]
        n=ok.astype(int).groupby(gr).transform('sum')-ok.astype(int)
        x[label]=(v.groupby(gr).transform('sum')-v)/n.where(n>=3)
    x['peer']=x.peer-x.E
    return x
def weights(a):
    return (1/a.groupby('code').code.transform('size')/a.code.nunique()).to_numpy()
def scale(mat,tr,w):
    m=w@mat[tr]
    s=np.sqrt(w@((mat[tr]-m)**2)); s=np.where(s<1.e-9,1,s)
    return np.clip((mat-m)/s,-3,3)
def ridge(z,y,tr,w):
    lhs=z[tr].T@(w[:,None]*z[tr])+.10*np.eye(z.shape[1])
    return w@y[tr]+z@np.linalg.solve(lhs,z[tr].T@(w*(y[tr]-w@y[tr])))
def prepare(tab,stage,train,seed,check=False):
    # Fill missing predictors only. Average complete-design responses over 30 matched donor draws.
    t=tab.reset_index(drop=True).copy()
    tr=np.asarray(train)
    assert tr.any()
    w=weights(t.loc[tr])
    rng=np.random.default_rng(seed)
    checks=[]
    for c in ['urban','fertility','wage_emp']:
        t[c+'NA']=t[c].isna().astype(float)
        t[c]=t[c].fillna(t.loc[tr,c].median())
    Z=scale(t[BASE].to_numpy(float),tr,w)
    codes=t.code.to_numpy()
    dist=cdist(Z,Z,'sqeuclidean')
    dist[(codes[:,None]==codes[None,:])|(~tr[None,:])]=np.inf
    # Identical donor ranks for the actor variables where available. No borrowing from a held-out country.
    uniforms=rng.random((len(t),30))
    filled={}
    for c in EXTRA:
        if (c=='priorStep' and stage=='primary') or (c=='nextStep' and stage=='tertiary'):
            filled[c]=np.zeros_like(uniforms)
            continue
        y=t[c].to_numpy(float)
        donors=np.isfinite(y)&tr
        if not donors.any(): # too early for the decade lag in some training subsets
            filled[c]=np.zeros_like(uniforms)
            continue
        pool=dist[:,donors]; n=np.isfinite(pool).sum(axis=1)
        assert n.min()>=1,c
        rank=(uniforms*np.minimum(10,n)[:,None]).astype(int)
        sel=np.take_along_axis(np.argsort(pool,axis=1,kind='stable')[:,:10],rank,axis=1)
        vals=y[donors][sel]
        if check:
            observed=(~tr)&np.isfinite(y)
            if observed.sum():
                diff=(vals.mean(1)-y)[observed]
                lo,hi=np.quantile(vals,[.05,.95],axis=1)
                cov=(y>=lo)&(y<=hi)
                checks.append(dict(stage=stage,variable=c,rows=observed.sum(),systems=t.loc[observed,'code'].nunique(),
                    masked_mae=np.mean(abs(diff)),median_mae=np.mean(abs(y[observed]-np.median(y[donors]))),coverage=cov[observed].mean()))
        # The actual value is used wherever present. Standardise using reported training values only.
        filled[c]=np.where(np.isfinite(y)[:,None],y[:,None],vals)
    def z(c):
        if c in filled:
            a=filled[c]
            if (c=='priorStep' and stage=='primary') or (c=='nextStep' and stage=='tertiary'):return a
        else:a=t[c].to_numpy()[:,None]
        v=t.loc[tr,c].dropna().to_numpy()
        if len(v)<2 or np.std(v)<1.e-9:return np.zeros_like(a)
        return np.clip((a-np.mean(v))/np.std(v),-2,2)
    # Mean predictions use the mean of the feature functions, including joint products.
    # Each column represents a unit response in training residual SDs.
    Q={k:np.zeros((len(t),len(K))) for k in TARGETS}
    def put(target,term,val):
        a=val.mean(axis=1)
        Q[target][:,K.index(term)]=np.clip(a-w@a[tr],-2,2)
    e=z('E'); de=z('dE'); price=z('W'); gov=z('G'); fam=z('H')
    dg=z('dG'); dw=z('dW'); dh=z('dH')
    # Older exposure in output equation. Pay differential compression in W equation.
    put('E','capital',.60*price+.20*dw+.20*z('dY'))
    put('Y','capital',z('pastE'))
    put('H','capital',.7*price+.3*dw)
    put('W','capital',.50*z('pastE')+.5*z('dY'))
    # More students approaching the level or competition for the level above.
    put('E','position',.45*z('priorStep')+.25*z('nextStep')+.30*z('P'))
    put('H','position',.50*de+.50*z('priorStep'))
    put('E','floor',.5*(1+.40*z('wage_emp'))*(de+.5*e))
    put('H','floor',.50*(1+.40*z('wage_emp'))*(de-.4*dw))
    put('W','floor',-.65*de)
    put('E','diffusion',.60*z('peer')+.40*z('trend'))
    put('G','diffusion',.50*z('peer')+.50*z('trend'))
    put('E','family',.55*fam+.45*dh)
    put('G','family',.50*fam+.50*dh)
    put('E','state',.5*gov+.5*dg)
    put('H','state',-.50*dg)
    put('G','state',.50*de+.50*z('dY'))
    put('W','firm',.50*de+.50*z('wage_emp'))
    put('Y','firm',.50*z('pastE')+.50*z('wage_emp'))
    put('E','firm',.50*z('wage_emp')+.50*dw)
    # Complementarity when all three signals are above typical values.
    joint=np.maximum(0,gov+.5)*np.maximum(0,fam+.5)*np.maximum(0,price+.5)
    for target in ['E','G','H']:put(target,'reinforce',np.minimum(2,joint))
    t['dev']=tr
    t['joint_proxy']=joint.mean(1)
    return t,Q,checks
