"""Use all ten pairs of plausible values and the 45 active JK2 replicates."""
from gates import papers,weights,root,variance
from scipy.stats import t
import numpy as np
import pandas as pd

out=[]
def estimate(x,y,w):
    x=np.asarray(x,float)
    y=np.asarray(y,float)
    w=np.asarray(w,float)
    c=np.einsum('ri,rj,rk->ijk',w,x,x,optimize=True)
    b=np.einsum('ri,rj,r->ij',w,x,y,optimize=True)
    return np.linalg.solve(c,b[:,:,None]).squeeze(2)
def combine(x):
    # rows are ten plausible-value draws, columns are the full and replicate estimates.
    means=x[:,0]
    sample=np.mean((x[:,1:]-means[:,None])**2,axis=0).sum()
    imp=(1+1/len(means))*means.var(ddof=1) if len(means)>1 else 0.
    return means.mean(),sample,imp
def summarize(what,model,x,counts,covariate):
    a,b=[combine(q) for q in x]
    for period,val,samp,imp in [('14',*a),('17',*b),('change',b[0]-a[0],a[1]+b[1],a[2]+b[2])]:
        se=np.sqrt(samp+imp)
        if not se:
            continue
        df=(samp+imp)**2/(samp**2/45+imp**2/9)
        half=t.ppf(.975,df)*se
        out.append(dict(outcome=what,model=model,period=period,term=covariate,n14=counts[0],n17=counts[1],
                        estimate=val,se=se,lo=val-half,hi=val+half,p=2*t.sf(abs(val/se),df),df=df,
                        sampling=samp,imputation=imp))
def controls(a):
    z=pd.DataFrame(index=a.index)
    z['constant']=1.
    z['age']=(a.age-5)/2
    z['sex']=a.GENDER_R.eq(2)
    z['public']=a.D_Q03.eq(2)
    z['nonprofit']=a.D_Q03.eq(3)
    z['supervise']=a.supervisor
    z['hours']=a.D_Q10_C/10
    z['experience']=a.experienced
    z['degree']=a.degree
    z['own_degree']=a.own_degree
    z['lower']=a.lower
    z['higher']=a.higher
    z['post']=a.job.between(5,6)
    z['school']=a.job.eq(4)
    return z.astype(float)
def groups(a,occupations):
    return pd.get_dummies(a[occupations],drop_first=True,prefix='occ',dtype=float)
def prof(a,k):
    return np.column_stack([(a['PVLIT'+str(k)]-270)/50,(a['PVNUM'+str(k)]-260)/50])
def show(w):
    return w[['outcome','model','period','term','estimate','lo','hi','p']].round(3).to_string(index=False)
if __name__=="__main__":
    for sample in ['base','bachelor']:
        a=[z[z[sample]].copy() for z in papers.values()]
        x=[]
        for u in a:
            t1=[]
            for k in range(1,11):
                x1=prof(u,k)
                w=u[weights].to_numpy()
                t1.append((w.T@x1)/w.sum(axis=0)[:,None])
            x.append(np.stack(t1)*50)
        for j,key in enumerate(['literacy','numeracy']):
            summarize(key,sample,[q[:,:,j] for q in x],list(map(len,a)),'mean')
    for style in ['wage','lower','degree','own_degree','qualification_gap']:
        for sample in ['base','bachelor']:
            if sample=='bachelor' and style=='degree':
                continue
            a=[z[z[sample]].dropna(subset=['own','wage','D_Q03','D_Q10_C','two','D_Q12C']).copy() for z in papers.values()]
            keep=a[0].two.value_counts().index.intersection(a[1].two.value_counts().index)
            keep=[k for k in keep if min((z.two==k).sum() for z in a)>=10]
            a=[z[z.two.isin(keep)].copy() for z in a]
            for kind in ['work','skills','tasks']:
                outputs=[]
                for z in a:
                    control=controls(z)
                    columns=['constant','age','sex','public','nonprofit','supervise','hours','experience']
                    if style=='wage':
                        columns+=['own_degree','lower','higher']
                        if sample=='base':
                            columns+=['degree','post','school']
                    if style=='lower':
                        columns+=['own_degree']
                        if sample=='base':
                            columns+=['degree','post','school']
                    if style=='degree':
                        columns+=['own_degree']
                    if style=='own_degree' and sample=='base':
                        columns+=['degree','post','school']
                    if style=='qualification_gap':
                        columns+=['own_degree']
                    x=pd.concat([control[columns],groups(z,'two')],axis=1)
                    y=100*z[style].astype(float).to_numpy()
                    t2=[]
                    for k in range(1,11 if kind!='work' else 2):
                        X=x.to_numpy()
                        if kind in ['skills','tasks']:
                            X=np.column_stack([X,prof(z,k)])
                        if kind=='tasks':
                            activity=z[['READWORK','WRITWORK','NUMWORK','ICTWORK','LEARNATWORK']]
                            # Missing index values are kept distinct from zero activity.
                            X=np.column_stack([X,activity.fillna(0),activity.isna().astype(float)])
                        cols=np.std(X,axis=0)>1e-10
                        cols[0]=True
                        V=X[:,cols]
                        tags=list(np.array(list(x.columns)+['literacy','numeracy']+list(activity.columns if kind=='tasks' else [])+['missing']*5,dtype=str)[:len(cols)][cols])
                        w=z[weights].to_numpy()
                        res=estimate(V,y,w)
                        t2.append(res)
                    outputs.append(np.stack(t2))
                for name in ['degree','own_degree','lower','higher','literacy','numeracy']:
                    if name not in tags:
                        continue
                    i=tags.index(name)
                    summarize(style,sample+'_'+kind,[q[:,:,i] for q in outputs],list(map(len,a)),name)
    r=pd.DataFrame(out)
    r.to_csv(root/'skills.csv',index=False)
    print(show(r.query("period=='change' and model=='base_skills' and outcome in ['lower','degree','wage']")))
    print(show(r.query("outcome in ['literacy','numeracy'] and period=='change'")))
