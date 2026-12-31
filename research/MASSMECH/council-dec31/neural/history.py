"""Compare the network to forecasts that only know each target's own history."""
from model import *
def split(h,seed=2026):
    p,x,y,past=prepare(h)
    folds={c:i%5 for i,c in enumerate(np.random.default_rng(seed).permutation(sorted(p.code.unique())))}
    f=p.code.map(folds)
    prior=pd.read_csv(root/f'predictions_{h}.csv.gz')
    output=[]
    for split,k in [('country',i) for i in range(5)]+[('time',0)]:
        if split=='country':
            test=f.eq(k)
            learn=~test&y.notna().any(axis=1)
        else:
            learn=p.year.le(2016-h)&y.notna().any(axis=1)
            test=p.year.between(2017,2024-h)
        val=learn&f.eq((k+1)%5)
        train=learn&~val
        names=prior[(prior.split==split)&(prior.fold==k)].outcome.unique()
        for name in names:
            label=y[name].to_numpy(float)
            available=np.isfinite(label[train])
            if available.sum()<10:continue
            v=x[name].to_numpy()
            prev=past[name].to_numpy()
            base=np.column_stack([v,prev,p.year.to_numpy(),np.isfinite(prev)])
            m=train.to_numpy()&np.isfinite(label)
            a=base[m]
            if not np.isfinite(a[:,1]).any():a[:,1]=0
            mu=np.nanmean(a,axis=0)
            scale=np.nanstd(a,axis=0)
            scale[scale<1e-6]=1
            z=np.nan_to_num((base-mu)/scale)
            design=np.column_stack([np.ones(len(z)),z])
            penalty=np.diag([0,1,1,1,1])*.05*len(a)
            coef=np.linalg.solve(design[m].T@design[m]+penalty,design[m].T@label[m])
            rows=p.loc[test,['code','year']].copy()
            rows['history']=design[test]@coef
            rows['outcome']=name
            rows['split']=split
            output.append(rows)
    scores=prior.merge(pd.concat(output),on=['code','year','outcome','split'],how='left',validate='one_to_one')
    assert scores.history.notna().all()
    rows=[]
    for (test,name),v in scores.groupby(['split','outcome']):
        e=v[['history','compact','network','flat','ridge','drift']].sub(v.actual,axis=0).abs().groupby(v.code).mean()
        q=e.compact-e.history
        n=len(q)
        se=q.std()/np.sqrt(n)
        margin=t.ppf(.975,n-1)*se
        rows.append(dict(split=test,h=h,outcome=name,countries=n,**e.mean().to_dict(),difference=q.mean(),
                        low=q.mean()-margin,high=q.mean()+margin,p=2*t.sf(abs(q.mean()/se),n-1)))
    d=pd.DataFrame(rows)
    from scipy.stats import false_discovery_control
    for _,v in d.groupby('split'):
        d.loc[v.index,'q']=false_discovery_control(v.p.to_numpy())
    d.to_csv(root/f'history_{h}.csv',index=False,float_format='%.8g')
    for label,z in d.groupby('split'):
        print(label,'improved on own history',sum(z.difference<0),'adjusted',sum((z.difference<0)&(z.q<.05)))
    print(d.query("outcome in ['upper_teachers','upper_pupils','upper_skilled','jobs_skill_INT','age_high_25','tertiary_gross','y_youth_u','upper_completion']").round(3).to_string(index=False))
if __name__=='__main__':split(int(sys.argv[1]))
