"""Same-row, equal-country forecasts for competing accounts of regional clustering."""
from models import *
from scipy.spatial.distance import cdist
def audit():
    p=pd.read_csv(D/'data/joint_patterns.csv')
    p['flat']=0.
    names=MAIN+['flat']
    for k in names:
        p[k+'_pass']=(p[k]-p.observed).abs()<=p.margin
        p[k+'_sign']=np.sign(p[k])==np.sign(p.observed)
    p['different']=p.development_pass!=p.diffusion_pass
    save(p,'old_audit')
    out=[]
    for part,g in [('all',p),*p.groupby('outcome')]:
        for m in names:
            out.append(dict(outcome=part,model=m,patterns=len(g),pass_count=g[m+'_pass'].sum(),sign_count=g[m+'_sign'].sum(),
                            mean_abs_error=(g[m]-g.observed).abs().mean() if part!='all' else np.nan))
    save(pd.DataFrame(out),'old_scores')
a=panel()
keys=['code','year','stage']
econ=['inc','dinc','urban','fertility','wage_emp','dageLog','E']
flags=['urban','fertility','wage_emp']
def rows(stage,gap,complete):
    q=a[a.stage==stage].copy()
    q['adult']=q[['urban','fertility','wage_emp']].notna().all(axis=1)
    base=q[q[['E','dE','ageLog','dageLog','inc','dinc']].notna().all(axis=1)].copy()
    if complete:base=base[base.adult]
    tr=base.fold.lt(3)&base.year.between(2001,2013)
    for col in flags:
        base[col+'NA']=base[col].isna().astype(float)
        base[col]=base[col].fillna(base.loc[tr,col].median())
    use=base[tr|(base.fold.ge(3)&base.year.between(2017,2021))].dropna(subset=['outE']).copy()
    u=base.loc[tr,econ].std().replace(0,1).values
    get=[]
    for t,g in use.groupby('year'):
        b=base[base.year.eq(t-gap)&base.fold.lt(3)].sort_values('code')
        if not len(b):continue
        dist=cdist(g[econ].values/u,b[econ].values/u)
        for i,r in enumerate(g.itertuples()):
            keep=(b.code!=r.code).values
            inside=(b.region==r.region).values
            rank=np.argsort(dist[i],kind='stable')
            pools=[rank[(keep&mask)[rank]] for mask in (inside,~inside)]
            k=min(5,*map(len,pools))
            if k<3:continue
            row={'ix':r.Index,'n':k}
            for loc,pool in zip(['r','o'],pools):
                partners=b.iloc[pool[:k]]
                assert r.code not in partners.code.values and partners.fold.lt(3).all()
                row[loc+'codes']=' '.join(partners.code)
                row[loc+'distance']=dist[i,pool[:k]].mean()
                row[loc+'gap']=partners.E.mean()-r.E
                row[loc+'prior']=partners.dE.mean()
                for f in econ[:-1]:row[loc+f]=partners[f].mean()
            get.append(row)
    return use.join(pd.DataFrame(get).set_index('ix'),how='inner')
def score(q):
    train=q.fold.lt(3).values
    assert q.year[train].max()+3<q.year[~train].min() and not set(q.code[train])&set(q.code[~train])
    y=q.outE.values
    w=weights(q[train]);own=BASE+[c+'NA' for c in flags]
    richer=['rgap','ogap','oprior']+['r'+k for k in econ[:-1]]
    designs={'own':[], 'level':['rgap'], 'recent':['rprior'], 'regional':['rgap','rprior'],
             'outside':['ogap','oprior'],'rich':richer,'rich_plus':richer+['rprior']}
    q=q.copy()
    for name,cols in designs.items():
        q[name]=ridge(scale(q[own+cols].to_numpy(),train,w),y,train,w)
    q['flat']=0.
    return q[~train].copy(),list(designs)+['flat'],sum(train),q.code[train].nunique()
def run():
    audit()
    summary=[];scores=[];cases=[];roster=[]
    for label,gap,complete in [('main',0,False),('one_year',1,False),('reported',0,True)]:
        for s in S:
            q=rows(s,gap,complete)
            test,names,ntr,ctr=score(q)
            roster.append(q[keys+['region','fold','n','rcodes','ocodes','rdistance','odistance','rgap','ogap','rprior','oprior']].assign(sample=label))
            cases.append(test[keys+['region','outE']+names].assign(sample=label))
            for omit in ['none']+sorted(test.region.unique()):
                sub=test if omit=='none' else test[test.region!=omit]
                z=sub[names].sub(sub.outE,axis=0).abs().groupby(sub.code).mean()
                common=dict(sample=label,stage=s,omit=omit,windows=len(sub),systems=len(z),train=ntr,train_systems=ctr)
                scores.append({**common,**z.mean().to_dict()})
                rng=np.random.default_rng(224986)
                for k,l in [('own','regional'),('outside','regional'),('rich','rich_plus')]:
                    d=(z[k]-z[l]).values
                    row=dict(**common,reference=k,challenger=l,gain=d.mean(),wins=sum(d>0),losses=sum(d<0))
                    if omit=='none' and label=='main':
                        gain=d[rng.integers(len(d),size=(20000,len(d)))].mean(1)
                        row['low'],row['high']=np.quantile(gain,[.025/9,1-.025/9])
                    summary.append(row)
    save(pd.concat(cases),'forecast_cases')
    save(pd.concat(roster),'peer_roster')
    save(pd.DataFrame(scores),'forecast_errors')
    save(pd.DataFrame(summary),'gain')
    print(pd.DataFrame(scores).query("omit=='none'").round(3).to_string(index=False))
    print(pd.DataFrame(summary).query("omit=='none' and sample=='main'").round(3).to_string(index=False))
if __name__=='__main__':run()
