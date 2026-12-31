"""Equivalent implementation of CR2 for one coefficient to avoid constructing the
full covariance array for every coefficient. Each matrix is shared by all outcomes
in a design. Inputs are temporary municipal records. Outputs are aggregate."""

import numpy as np,pandas as pd
from scipy.stats import t
from scipy.sparse import csr_matrix
from scipy.linalg import eigh

from statsmodels.stats.multitest import multipletests

out=[]
leave=[]
def setup(z,extra,key):
    X=np.column_stack([z['treated'].to_numpy(),pd.get_dummies(z.cell,dtype=float).to_numpy(),z[extra].to_numpy()])
    w=z.w.to_numpy()
    M=np.linalg.inv(X.T@(X*w[:,None]))
    WX=X*w[:,None]
    A=M@WX.T
    c=A[0]
    B=A@A.T
    clusters=z[key].to_numpy()
    group=pd.factorize(clusters)[0]
    rows=np.argsort(group)
    seq=np.split(rows,np.where(np.diff(group[rows]))[0]+1)
    C=np.empty(len(w))
    for ii in seq:
        xi=X[ii]
        H=xi@A[:,ii]
        V=np.eye(len(ii))-H-H.T+xi@B@xi.T
        eig,vec=eigh(V)
        v=np.where(eig>1e-10,1/np.sqrt(np.maximum(eig,1e-10)),0)
        C[ii]=vec@(v*(vec.T@c[ii]))
    mat=csr_matrix((C,(group,np.arange(len(w)))),shape=(len(seq),len(w)))
    # Cluster scores are linear in the residuals. Their working covariance is
    # C'(I-H)(I-H)'C. Its squared trace ratio gives the Satterthwaite df.
    U=mat@X
    H=U@A
    V=(mat@mat.T).toarray()-H@mat.T-mat@H.T+U@B@U.T
    df=np.trace(V)**2/(V*V).sum()
    return X,A,mat,df
def score(z,model,extra,targets,key):
    X,A,mat,df=setup(z,extra,key)
    Y=z[targets].to_numpy()
    beta=A@Y
    E=Y-X@beta
    se=np.sqrt(((mat@E)**2).sum(0))
    for k,y in enumerate(targets):
        b=beta[0,k]
        s=se[k]
        q=t.ppf(.975,df)
        out.append(dict(sample=z['sample'].iloc[0],model=model,outcome=y,cluster=key,openings=z.treated.sum(),controls=z.loc[z.treated==0,'unit'].nunique(),states=z.state.nunique(),estimate=b,lo=b-q*s,hi=b+q*s,df=df,p=2*t.sf(abs(b/s),df)))
def omit(z,extra,model):
    y=['entryrate_post1','grade8rate_post1']
    q=z[['treated']+extra+y]
    center=q.mul(z.w,axis=0).groupby(z.cell).transform('sum').div(z.w.groupby(z.cell).transform('sum'),axis=0)
    X=(q-center).mul(np.sqrt(z.w),axis=0).to_numpy()
    for st in z.state.unique():
        U=X[z.state!=st]
        b=np.linalg.lstsq(U[:,:-2],U[:,-2:],rcond=None)[0][0]
        for metric,val in zip(y,b):
            leave.append(dict(model=model,outcome=metric,omitted_state=st,estimate=val))
def main():
    d=pd.read_csv('internal.csv')
    initial='entryrate_initial grade8rate_initial laterrate_initial entryrate_prior grade8rate_prior laterrate_prior age14_initial age15_initial age14_prior age15_prior staff_initial rooms_initial staff_prior rooms_prior'.split()
    fiscal='spend_initial spend_prior share_initial share_prior'.split()
    targets=['entryrate','grade8rate','laterrate','entry','grade8','later']
    for s,z in d.groupby('sample',sort=False):
        z=z.reset_index(drop=True)
        simple=[k+'_post1' for k in targets]
        if s=='main':
            simple=[k+'_'+t for k in targets+['age15','age14','age_later','staff','rooms'] for t in ['early','latepre','post0','post1','post3']]
        if s=='finance':simple += [k+'_'+t for k in ['spend','share'] for t in ['early','latepre','prior','initial']]
        if s=='later':simple += [k+'_'+t for k in targets[:3] for t in ['early','latepre']]
        score(z,'calendar',[],simple,'unit')
        score(z,'adjusted',initial,[k+'_post1' for k in targets],'unit')
        if s=='finance':score(z,'budget',initial+fiscal,[k+'_post1' for k in targets],'unit')
        if s=='main':
            for k,extra in [('calendar',[]),('adjusted',initial)]:
                score(z,k,extra,['entryrate_post1','grade8rate_post1'],'state')
                omit(z,extra,k)
        print('Done',s,flush=True)
    r=pd.DataFrame(out)
    r['holm']=multipletests(r.p,method='holm')[1]
    r.to_csv('estimates.csv',index=False)
    pd.DataFrame(leave).to_csv('leave.csv',index=False)
if __name__=='__main__':main()
