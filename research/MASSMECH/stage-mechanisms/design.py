import os
for n in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[n]='1'
from pathlib import Path
import numpy as np,pandas as pd
D=Path(__file__).resolve().parent
R=D/'results'
S=['primary','secondary','tertiary']
def save(x,n):
    x.to_csv(R/(n+'.csv'),index=False,float_format='%.11g')
def read(n):return pd.read_csv(R/(n+'.csv'))
def log(x):return 100*np.log(x.where(x>0))
def panel():
    x=pd.read_csv(D/'data/aggregate.csv.gz',low_memory=False)
    x['E']=100*x.roll.where(x.roll>0)/x.age.where(x.age>0)
    x['G']=log(x.real_total/x.population.where(x.population>0))
    x['B']=log(x.purchases/x.population.where(x.population>0))
    for v,a in [('N','roll'),('A','age'),('I','income'),('Y','productivity')]:x[v]=log(x[a])
    g=x.groupby(['stage','code'])
    assert g.year.diff().dropna().eq(1).all()
    for v in ['E','N','G','B','W','H','Y','I','A','fertility','urban','wage_emp','lower']:
        x['d'+v]=x[v]-g[v].shift(3)
        if v in ['E','N','G','B','W','A']:x['next'+v]=g[v].shift(-3)-x[v]
    x['notes']=x.notes.fillna('')
    for v in ['source','notes']:
        x.loc[g[v].shift(3).ne(x[v]),'dW']=np.nan
        x.loc[g[v].shift(-3).ne(x[v]),'nextW']=np.nan
    # Most recent pre-existing broad adult credential stock. Do not project it forward indefinitely.
    for v in ['adult_lower','adult_upper','adult_tertiary']:x[v]=g[v].ffill(limit=4)
    x['adult']=np.select([x.stage=='primary',x.stage=='secondary'],[x.adult_lower,x.adult_upper],default=x.adult_tertiary)
    x['workfloor']=x.adult*x.wage_emp/100
    x['compression']=x.adult*(-x.dW).clip(lower=0)/100
    x['paycut']=x.dW.le(-5)
    x['actor']=x[['H','G','W']].notna().all(axis=1)
    x['rise']=x.dE>0
    x['more']=(x.nextE>0).astype(float).where(x.nextE.notna())
    for s in S:
        z=x[x.stage==s][['code','year','E','dE']].rename(columns={'E':'roll_'+s,'dE':'delta_'+s})
        x=x.merge(z,on=['code','year'],how='left',validate='m:1')
    years=pd.read_csv(D/'data/duration.csv').pivot(index='code',columns='year',values='years')
    years=years.reindex(index=sorted(x.code.unique()),columns=range(1998,2026)).where(lambda z:z>0)
    jump=((years-years.shift(1,axis=1)>=1)&(years.shift(-1,axis=1)>=years)).astype(float)
    jump=jump.where(years.notna()&years.shift(1,axis=1).notna()&years.shift(-1,axis=1).notna())
    prev=jump.shift(1,axis=1).T.rolling(3,min_periods=3).max().T
    z=pd.DataFrame({'code':np.repeat(years.index,len(years.columns)),'year':np.tile(years.columns,len(years)),
                    'duration':years.values.ravel(),'recent':prev.values.ravel(),'law':jump.shift(-1,axis=1).values.ravel()})
    x=x.merge(z,on=['code','year'],how='left',validate='m:1')
    x['short']=x.duration**2
    x['E2']=x.E**2
    x['N2']=x.N**2
    edges=pd.read_csv(D/'data/links.csv')
    ids=years.index
    r=x.groupby('code').region.first().loc[ids].values
    same=(r[:,None]==r[None,:]).astype(float); other=1.-same;np.fill_diagonal(same,0)
    mats=[]
    for mask in [edges.contig.eq(1),edges.comlang_off.eq(1)&edges.contig.eq(0)]:
        mat=pd.DataFrame(0.,index=ids,columns=ids)
        for i,j in edges.loc[mask,['iso_o','iso_d']].values:mat.loc[i,j]=mat.loc[j,i]=1.
        mats.append(mat.values)
    def peers(A,v,n=1):
        den=A@np.isfinite(v).astype(float)
        return (A@np.nan_to_num(v))/np.where(den>=n,den,np.nan)
    for s in S:
        ix=x.stage.eq(s)
        q=x[ix]
        assert np.all(q.code.values==np.repeat(ids,27))
        def col(v):return q[v].values.reshape(len(ids),27)
        for islaw in [True,False]:
            pre='law_' if islaw else 'school_'
            basis=col('duration' if islaw else 'E')
            trend=col('recent' if islaw else 'dE')
            for name,v in [('border',peers(mats[0],trend)),('language',peers(mats[1],trend)),
                          ('gap',peers(same,basis,3)-basis),('outside',peers(other,basis,10)),
                          ('outtrend',peers(other,trend,10))]:
                x.loc[ix,pre+name]=v.ravel()
            # Share of all outside systems above the initial level.
            vals=np.zeros_like(basis)
            for j in range(27):
                z=basis[:,j]
                vals[:,j]=((z[None,:]>z[:,None])*other).sum(axis=1)/np.maximum(1,other@np.isfinite(z).astype(float))
                vals[~np.isfinite(z),j]=np.nan
            x.loc[ix,pre+'ahead']=vals.ravel()
    return x
def fields(task,stage):
    l=task=='adoption'
    core=['I','dI']+(['duration','short','recent'] if l else (['N','N2','dN'] if task=='counts' else ['E','E2','dE']))
    adj={'primary':['lower','dlower'],'secondary':['lower','dlower','roll_tertiary','delta_tertiary'],
         'tertiary':['roll_secondary','delta_secondary']}[stage]
    if l:adj=['roll_primary','delta_primary','roll_secondary','delta_secondary']
    p='law_' if l else 'school_'
    blocks=dict(demography=['A','dA','fertility','dfertility'],
           structure=['urban','wage_emp','farm','durban','dwage_emp'],
           state=['electricity','tax_share','dpt','admin'],human=['W','dW','Y','dY'],
           credential=['adult','workfloor','compression'],momentum=adj+['P'],
           international=[p+'outside',p+'outtrend',p+'ahead'],local=[p+'border',p+'language',p+'gap'],
           motor=['G','H','W','joint'])
    return core,blocks
def sample(x,task,stage):
    h=2 if task=='adoption' else 3
    target={'adoption':'law','expansion':'nextE','persistence':'more','counts':'nextN'}[task]
    core,b=fields(task,stage)
    q=x[(x.stage==stage)&x.year.between(2002,2025-h if task=='adoption' else 2024-h)].dropna(subset=core+[target]).copy()
    if task=='persistence':q=q[q.rise].copy()
    q['actual']=q[target]
    return q.reset_index(drop=True),core,b,h
if __name__=='__main__':
    x=panel()
    for task in ['adoption','expansion','persistence','counts']:
        for s in (['secondary'] if task=='adoption' else S):
            q,core,b,h=sample(x,task,s)
            print(task,s,len(q),q.code.nunique(),q.year.min(),q.year.max(),int(q.actor.sum()))
