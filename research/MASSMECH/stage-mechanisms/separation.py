"""Exploratory check. A one-year separation between added information and the origin."""
from score import *
def run(x):
    all_= [];summary=[]
    for task,s in [('expansion','primary'),('expansion','secondary'),('persistence','secondary')]:
        components=['school_border','school_language'] if s=='primary' else ['lower','dlower']
        add=['previous_'+name for name in components]
        p=x.copy()
        p[add]=p.groupby(['code','stage'])[components].shift(1)
        q,core,b,h=sample(p,task,s)
        b['current']=components
        b['earlier']=add
        seed=SEED+S.index(s)+100*['adoption','expansion','persistence','counts'].index(task)
        rng=np.random.default_rng(seed)
        cases=[]
        for yr in range(2012,2022):
            for f in range(5):
                v=q[(q.fold.ne(f)&(q.year+h<yr))|(q.fold.eq(f)&(q.year==yr))].reset_index(drop=True)
                tr=v.fold.ne(f).to_numpy()
                if tr.all():continue
                pred,_=fit(v,core,b,tr,rng,task=='persistence')
                o=v.loc[~tr,['code','year','actual','stage']].copy()
                o['task']=task
                o['measured']=v.loc[~tr,components+add].notna().all(axis=1)
                for k in ['base','current','earlier']:o[k]=pred[k]
                cases.append(o)
        d=pd.concat(cases)
        all_.append(d)
        prior=read('component_cases')
        p=prior[(prior.task==task)&(prior.stage==s)]
        np.testing.assert_allclose(d.current,p.linked_growth if s=='primary' else p.lower_only,atol=1.e-8)
        for label,g in [('all',d),('measured',d[d.measured])]:
            err=g[['base','current','earlier']].sub(g.actual,axis=0)
            loss=err.abs() if task=='expansion' else err**2
            a=loss.groupby(g.code).mean()
            summary.append(dict(stage=s,task=task,subset=label,systems=len(a),windows=len(g),**a.mean().to_dict(),
                current_wins=(a.current<a.base).sum(),earlier_wins=(a.earlier<a.base).sum()))
    save(pd.concat(all_),'timing_cases');save(pd.DataFrame(summary),'timing')
    print(pd.DataFrame(summary).to_string(index=False))
if __name__=='__main__':run(panel())
