"""Paper 06. New synthetic experiment only. Run from this directory."""
import os
for key in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[key]='1'
import sys
import numpy as np
import pandas as pd
import scipy
from scipy.sparse import csr_matrix
from scipy.stats import beta
import replay as old

SEED=629061
BLOCKS=80
CAL=1999
EVAL=250
METHODS=['Asia','learned','initial','shrink','contrast','dispersion']
def stream(block,key):
    return np.random.Generator(np.random.PCG64([SEED,block,key]))

def norm(w):
    total=w.sum(axis=-1,keepdims=True)
    assert np.all(total>0), 'empty group'
    return w/total

# Map a within-country outcome to separate country slopes via sparse L.
keep=np.bincount(old.ix,(old.v/10)**2,minlength=old.C)>1e-10
ok=keep[old.ix]
d=old.d[ok].reset_index(drop=True)
codes,i=np.unique(d.country.to_numpy(),return_inverse=True)
G=len(codes)
assert G==196
n=len(i)
j=np.arange(n)
country=d.sort_values('year').groupby('country').first().loc[codes]
regions,rid=np.unique(country.region.values,return_inverse=True)
assert len(regions)==5
asia=country.region.values=='Asia'
africa=country.region.values=='Africa'
low=country.x.values<50
u=old.v[ok]/10
w=np.bincount(i,u*u)
L=csr_matrix((u/w[i],(i,j)),shape=(G,n))
D=csr_matrix((u,(j,i)),shape=(n,G))
# Omit last demeaned decade. Fit initial income, urban share and remaining decades.
Z=old.Z[ok,1:-1]
NU=old.nuis[ok]
Zb=L@Z
Qr=Z-D@Zb
assert np.max(np.abs(L@Qr))<1e-8
# One column per independent shock. Ten consecutive annual innovations per window.
year=d.year.to_numpy()-d.year.min()
T=year.max()+10
h=year[:,None]+np.arange(10)
rms=np.sqrt(np.bincount(i,old.eps[ok]**2)/np.bincount(i))
common=csr_matrix((np.repeat(rms[i]/np.sqrt(10.),20),
    (np.repeat(j,20),np.column_stack([h,h+(rid[i,None]+1)*T]).ravel())),shape=(n,T*6))
idio=csr_matrix((old.eps[ok],(j,i)),shape=(n,G))
# Both L and Qr' annihilate country constants. No explicit centering needed for loadings.
masks=np.array([[int(c) for c in f'{a:05b}'] for a in range(1,16)],bool)[:,rid]
correct=np.flatnonzero((masks==asia).all(1)|(masks!=asia).all(1))
assert len(correct)==1

def prepare(b):
    rg=stream(b,0)
    train=np.zeros(G,bool)
    for g in range(5):
        idx=rg.permutation(np.flatnonzero(rid==g))
        train[idx[:len(idx)//2]]=True
    assert train.sum()==97
    fit=train[i]
    Q=Qr[fit]
    assert np.linalg.matrix_rank(Q)==Q.shape[1]
    # FWL: train-only controls partialling out the 97 separate x slopes.
    pin=np.linalg.pinv(Q)
    np.testing.assert_allclose(Z@(pin@NU[fit]),NU,atol=1e-10)
    def loadings(S):
        return (L@S).toarray()-Zb@(S[fit].T@pin.T).T
    A=loadings(idio)
    C=loadings(common)
    if b==0:
        # Compare to a dense regression for a constructed shock and slope vector.
        z=np.cos(np.arange(G))
        f=np.sin(np.arange(C.shape[1]))
        truth=.02*z
        y=NU+idio@z+common@f+D@truth
        y-=np.bincount(i,y)[i]/np.bincount(i)[i]
        dense=np.column_stack([Z[fit],D[fit][:,train].toarray()])
        gamma=np.linalg.lstsq(dense,y[fit],rcond=None)[0][:Z.shape[1]]
        np.testing.assert_allclose(L@(y-Z@gamma),A@z+C@f+truth,atol=1e-9)
    return train,A,C

def scoring(tr):
    test=~tr
    p=norm(w*tr)
    q=norm(w*test)
    left=norm(masks*p)
    right=norm((~masks)*p)
    weight=masks@p
    fixed=norm(np.stack([asia,~asia,low,~low])*p)
    region=norm((rid==np.arange(5)[:,None])*p)
    contrast=norm(asia*q)-norm(africa*q)
    assert (q[low].sum()>0 and q[~low].sum()>0)
    def score(x,theta=None):
        mu=p@x
        a,b=left@x,right@x
        best=(weight[:,None]*(1-weight[:,None])*(a-b)**2).argmax(axis=0)
        idx=np.arange(x.shape[1])
        learned=np.where(masks[best].T,a[best,idx],b[best,idx])
        m=fixed@x
        predictions=[np.where(asia[:,None],m[0],m[1]),learned,
                     np.where(low[:,None],m[2],m[3]),.5*(mu+(region@x)[rid])]
        # Difference of squares keeps large individual residuals from dominating numerically.
        def gains(target):
            return np.stack([q@((pred-mu)*(2*target-pred-mu)) for pred in predictions])
        stats=np.vstack([gains(x),abs(contrast@x),q@((x-q@x)**2)])
        assert np.isfinite(stats).all()
        if theta is None:
            return stats
        truth=gains(theta)
        assert np.isfinite(truth).all()
        return stats,truth,(best==correct[0])
    return score

def run():
    print('Python',sys.version,'numpy',np.__version__,'pandas',pd.__version__,'scipy',scipy.__version__)
    print('rows',n,'countries',G,'initial <50',low.sum(), 'Asia',asia.sum(), 'Africa',africa.sum())
    results=[]
    splits=[]
    for b in range(BLOCKS):
        tr,A,C=prepare(b)
        score=scoring(tr)
        splits.append(tr)
        signs=stream(b,1).choice([-1.,1.],(G,EVAL))
        directions={'binary':2.*asia[:,None]-1.,'regional':asia[:,None]*1.-africa[:,None],
                    'school':2.*low[:,None]-1.,'random':signs}
        settings=[('zero',0,np.zeros((G,1))),('uniform',2,np.full((G,1),np.log1p(.02)))]
        settings.extend((name,dose,vec*np.log1p(dose/100)) for name,vec in directions.items() for dose in [2,5,10])
        for k,design in enumerate(['independent','shared']):
            def shocks(key,R):
                z=A@stream(b,key).standard_normal((G,R))
                if not k:
                    return z
                return np.sqrt(.5)*z+.5*C@stream(b,key+1).standard_normal((C.shape[1],R))
            ref=score(shocks(2,CAL))
            crit=np.partition(ref,1899,axis=1)[:,1899]
            if not k:
                base=crit
            noise=shocks(4,EVAL)
            for name,dose,t in settings:
                st,truth,recovery=score(noise+t,t)
                for a,method in enumerate(METHODS):
                    row=dict(block=b,shock=design,assignment=name,dose=dose,method=method,
                             cutoff=crit[a],reject=int((st[a]>crit[a]).sum()))
                    if name=='zero':
                        row['ind_cut_reject']=int((st[a]>base[a]).sum())
                    if a<4:
                        row.update(gain=st[a].mean(),true_gain=truth[a].mean(),positive=int((st[a]>0).sum()))
                    if a==1 and name=='binary':
                        row['recovered']=int(recovery.sum())
                    results.append(row)
    pd.DataFrame(np.array(splits,dtype=int).T,index=country.code).to_csv('new_splits.csv')
    data=pd.DataFrame(results)
    data['target_gap']=data.gain-data.true_gain
    data.to_csv('new_blocks.csv',index=False)
    assert len(data)==BLOCKS*2*14*6
    output=[]
    def summarize(v,keys,measure):
        assert len(v)==BLOCKS and np.isfinite(v).all()
        output.append([*keys,measure,v.mean(),v.std(ddof=1)/np.sqrt(BLOCKS),*np.quantile(v,[.10,.90])])
    for key,g in data.groupby(['shock','assignment','dose']):
        for measure in ['reject','ind_cut_reject','positive','gain','true_gain','target_gap','recovered']:
            v=g.pivot(index='block',columns='method',values=measure)
            v=v.dropna(axis=1,how='all')
            if measure not in ['gain','true_gain','target_gap']:
                v=v*(100/EVAL)
            if 'Asia' in v:
                v['Asia - learned']=v.Asia-v.learned
            for method in v:
                summarize(v[method],(*key,method),measure)
    df=pd.DataFrame(output,columns=['shock','assignment','dose','method','measure','mean','mcse','p10','p90'])
    df.to_csv('new_results.csv',index=False)
    print(df.query("shock=='shared' & dose==2 & assignment=='binary'").to_string(index=False))
    print('Completed',len(data),'cells. Failures 0.')

def audit():
    # The same-group test is duplicated on the two single-specification rows.
    a=pd.read_csv('data/archive.csv')
    assert (a.MC_draws==400).all()
    assert (a.groupby(['x','y']).both_emp_p_up.nunique()==1).all()
    a=a.query('trend==0')[['x','y','both_emp_p_up','both_q_BH272']].copy()
    m=len(a)
    assert m==272 and not a.duplicated(['x','y']).any()
    r=np.arange(1,m+1)
    def bh(p):
        order=np.argsort(p)
        adj=np.minimum.accumulate((np.array(p)[order]*m/r)[::-1])[::-1]
        return np.minimum(adj,1.)[np.argsort(order)]
    p=a.both_emp_p_up.to_numpy()
    np.testing.assert_allclose(bh(p),a.both_q_BH272)
    k=np.rint(p*401).astype(int)-1
    assert ((k>=0)&(k<=400)).all()
    np.testing.assert_allclose((k+1)/401,p)
    a['exceed']=k
    for name,t in [('lower',.05/(2*m)),('upper',1-.05/(2*m))]:
        if name=='lower':
            prob=np.where(k==0,0.,beta.ppf(t,k,401-k))
        else:
            prob=np.where(k==400,1.,beta.ppf(t,k+1,400-k))
        assert np.isfinite(prob).all()
        a[name]=prob
        a[name+'_bh']=bh(prob)
        print(name,'BH count',int((bh(prob)<=.05).sum()))
    a.to_csv('audit_bounds.csv',index=False)
    ix=(a.x=='sec') & (a.y=='gdppc_log')
    print('Schooling row',a[ix].to_string(index=False))
    print('floor count',int((k==0).sum()),'best screening q',min(bh(p)),
          'schooling q if at floor',bh(np.where(ix,1/401,p))[ix])
    pd.DataFrame({'rank':r,'critical':r/(20*m),'minimum_draws':(20*m+r-1)//r-1}).to_csv('audit_resolution.csv',index=False)

if __name__=='__main__':
    run()
    audit()
