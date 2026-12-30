import numpy as np,pandas as pd
from scipy.stats import t
w=pd.read_csv('feedback_windows.csv')
results=[]
pers=[]
def estimates(g,access,mode):
    # Control for the preceding change of the outcome itself. Use the
    # same controls in both directions and country-balanced weights.
    cols=['completion_early','completion_late',access+'_early',access+'_late']
    z=g[cols].to_numpy()
    weights=1/g.groupby('iso').iso.transform('size').to_numpy()
    q=np.sqrt(weights)[:,None]
    C=[np.ones(len(g)),g['first']-2010,g.u,g.v]
    if mode!='time':C.extend([g.completion0,g.access0])
    if mode=='within':
        C.extend(pd.get_dummies(g.iso,drop_first=True).values.T)
    X=np.column_stack(C)*q
    R=z*q-X@np.linalg.lstsq(X,z*q,rcond=None)[0]
    def partial(a,b,c):
        x,y,z=R[:,a],R[:,b],R[:,c]
        u=x-z*(x@z)/(z@z)
        v=y-z*(y@z)/(z@z)
        return (u@v)/np.sqrt((u@u)*(v@v))
    return np.array([partial(2,1,0),partial(0,3,2)])
for key,g in w.groupby(['measure','calendar','stage','access']):
    measure,calendar,stage,access=key
    for name,x in [('all',g),('lmics',g[g.income.str.startswith(('Low ','Lower ','Upper '),na=False)]),('unflagged',g[g.clean==1]),('pre2020',g[g['last']<2020])]:
        m=x.iso.nunique()
        if m<10:continue
        for mode in ['time','adjusted','within']:
            if mode=='within' and len(x)<m+10:continue
            v=estimates(x,access,mode)
            # Country-score sandwich for weighted partial correlations.
            # Partial correlations equal correlations of residuals after
            # partialling the common controls and the third series.
            wt=np.sqrt(1/x.groupby('iso').iso.transform('size').to_numpy())[:,None]
            controls=[np.ones(len(x)),x['first']-2010,x.u,x.v]
            if mode!='time':controls.extend([x.completion0,x.access0])
            if mode=='within':controls.extend(pd.get_dummies(x.iso,drop_first=True).values.T)
            X=np.column_stack(controls)*wt
            Y=x[['completion_early','completion_late',access+'_early',access+'_late']].values*wt
            R=Y-X@np.linalg.lstsq(X,Y,rcond=None)[0]
            scores=[]
            for i,(a,b,c) in enumerate([(2,1,0),(0,3,2)]):
                Z=R[:,[c]]
                U=R[:,[a,b]]-Z@np.linalg.lstsq(Z,R[:,[a,b]],rcond=None)[0]
                U=U/np.linalg.norm(U,axis=0)
                psi=U[:,0]*U[:,1]-v[i]*(U**2).sum(1)/2
                scores.append(pd.Series(psi).groupby(x.iso.to_numpy()).sum().values)
            scores=np.array(scores)
            se=np.sqrt((scores**2).sum(1)*m/(m-1))
            half=t.ppf(.975,m-1)*se
            for j,direction in enumerate(['access_first','completion_first']):
                results.append(dict(measure=measure,calendar=calendar,stage=stage,access=access,sample=name,mode=mode,direction=direction,n=len(x),countries=m,low=x[x.income=='Low income countries'].iso.nunique(),r=v[j],lo=v[j]-half[j],hi=v[j]+half[j],p=2*t.sf(abs(v[j]/se[j]),m-1)))
        if access!='rate':continue
        for outcome in ['rate','pupils']:
            s=x[(x[outcome+'_early']>0)&x[outcome+'_late'].notna()].copy()
            for state,z in [('gained',s[s.completion_early>0]),('did_not_gain',s[s.completion_early<=0])]:
                if z.empty:continue
                hit=z[outcome+'_late']>0
                pers.append(dict(measure=measure,calendar=calendar,stage=stage,sample=name,outcome=outcome,prior_completion=state,n=len(z),countries=z.iso.nunique(),continued=hit.sum(),share=hit.mean(),country_mean=hit.groupby(z.iso).mean().mean()))
f=pd.DataFrame(results)
for _,s in f.groupby(['measure','calendar','sample','mode']):
    p=s.p.sort_values()
    f.loc[p.index,'holm']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
f.to_csv('feedback_results.csv',index=False)
h=pd.DataFrame(pers)
h.to_csv('persistence_results.csv',index=False)
