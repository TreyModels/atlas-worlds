"""Ministry decision experiment. All observations here are synthetic."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:
    os.environ[k]='1'
from pathlib import Path
import numpy as np
import pandas as pd
from itertools import product
D=Path(__file__).resolve().parent
REPS=10000
settings=['aligned','correlated','independent','draft_aligned','draft_independent']
laws=['public_rank','advice','offer','requests','null','mixture','draft']
def probability(x,d):
    r,s,f,h,b=x.T
    return .15+d*np.column_stack([r,s,f,h,np.full(len(x),.5),(r+f)/2,b])
def enumerate_states(mode,d):
    # Four cues plus a possible pre-offer draft. Exact joint probabilities.
    x=np.array(list(product([0,1],repeat=5)))
    rho={'aligned':1.,'correlated':.8}.get(mode,0.)
    def mass(z):
        return np.prod((1-rho)/2+rho*(x[:,:4]==z),axis=1)
    w=(mass(0)+mass(1))/4
    if mode=='draft_aligned':w*=2*(x[:,2]==x[:,4])
    assert np.isclose(w.sum(),1)
    p=probability(x,d)
    # Public scores integrate over cues. Staff and pupil probabilities
    # conditional on observed actions are identical across the seven rules.
    joint=[]
    for adopt in [0,1]:
        pay=.05+.75*adopt*x[:,2]
        for paid in [0,1]:
            joint.append((w*(pay if paid else 1-pay))@(p if adopt else 1-p))
    joint=np.array(joint)
    np.testing.assert_allclose(joint.sum(0),1.)
    np.testing.assert_allclose(joint[2:].sum(0),.15+d/2)
    if mode=='aligned':np.testing.assert_allclose(joint[:,:4],np.repeat(joint[:,0:1],4,axis=1))
    if mode=='draft_aligned':np.testing.assert_allclose(joint[:,2],joint[:,6])
    return w,p,np.log(joint)
def measure(L):
    best=L.max(1)[:,None]
    ties=(best-L<=1e-8)
    win=ties/ties.sum(1)[:,None]
    clear=(best.ravel()-np.partition(L,-2,axis=1)[:,-2])>=np.log(10.)
    return win,clear
def se(x):return x.std(ddof=1)/np.sqrt(len(x))
def run(mode,n,d,seed):
    w,p,public=enumerate_states(mode,d)
    by_source=[np.random.default_rng(s) for s in seed.spawn(6)]
    draft=mode.startswith('draft')
    arms=range(6) if not draft else [6]
    regimes=[6] if not draft else [6,7]
    output={};N=250
    assert REPS%N==0
    for _ in range(REPS//N):
        v,u_a,u_staff,u_pupil,u_paid,u_hide=[r.random((N,n)) for r in by_source]
        k=np.searchsorted(w.cumsum(),v)
        f=(k>>2)&1
        visible=u_hide>=.5
        # Exact sufficient counts for adoption conditional on cues and
        # publicity-adjusted records. No fit to realised school outcomes.
        def freq(z,m,where=True):
            return np.bincount((z+np.arange(N)[:,None]*m).ravel(),
              weights=None if where is True else where.astype(float).ravel(),minlength=N*m).reshape(N,m)
        for a in arms:
            adopt=u_a<p[k,a]
            staff=u_staff<np.where(adopt,.65,.25)
            pupil=u_pupil<np.where(staff,.7,.3)
            paid=u_paid<(.05+.75*f*adopt)
            obs=2*adopt.astype(int)+paid
            values=32*adopt.astype(int)+k
            logp=np.log(np.vstack([1-p,p]))
            scores={'records':freq(obs,4)@public,
                    'half':freq(obs,4,~visible)@public+freq(values,64,visible)@logp,
                    'full':freq(values,64)@logp}
            if mode=='draft_aligned':
                for val in scores.values():np.testing.assert_allclose(val[:,2],val[:,6],atol=1e-9)
            for count in regimes:
                for name,L in scores.items():
                    win,clear=measure(L[:,:count])
                    vals=np.column_stack([win,clear,adopt.mean(1),staff.mean(1),pupil.mean(1),paid.mean(1)])
                    output.setdefault((a,count,name),[]).append(vals)
    tall=[];conf=[];gains=[]
    for (a,count,name),runs in output.items():
        z=np.vstack(runs)
        assert len(z)==REPS
        win=z[:,:count];dec=z[:,count]
        np.testing.assert_allclose(win.sum(1),1.)
        correct=win[:,a] if a<count else np.zeros(REPS)
        wrong=dec*(1-correct)
        if a>=count:assert not correct.any()
        meta=dict(design=mode,ministries=n,effect=d,truth=laws[a],options=count,observed=name,panels=REPS)
        tall.append(dict(**meta,credit=correct.mean(),mcse=se(correct),
             decisive_right=(dec*correct).mean(),decisive_wrong=wrong.mean(),wrong_mcse=se(wrong),
             unresolved=1-dec.mean(),decisive_offer=(dec*win[:,2]).mean(),
             **dict(zip(['law','staff','pupils','payment'],z[:,count+1:].mean(0)))))
        for j in range(count):conf.append(dict(**meta,guess=laws[j],share=win[:,j].mean(),mcse=se(win[:,j])))
        if name!='records' and a<count:
            gap=correct-np.vstack(output[(a,count,'records')])[:,a]
            gains.append(dict(**meta,gain=gap.mean(),paired_mcse=se(gap)))
    return tall,conf,gains
if __name__=='__main__':
    grid=list(product(settings,[40,160],[.10,.30]))
    data=[[],[],[]]
    for params,seed in zip(grid,np.random.SeedSequence(30122026).spawn(len(grid))):
        print(params,flush=True)
        for dest,new in zip(data,run(*params,seed)):dest.extend(new)
    for out,key in zip(data,['recovery','confusion','paired']):
        pd.DataFrame(out).to_csv(D/(key+'.csv'),index=False,float_format='%.11g')
