"""Post-score component checks. Preserve all main fits. Use identical draws and rows."""
from score import *
def probe(task,s,x):
    q,core,blocks,h=sample(x,task,s)
    if s=='primary':
        extras={'regional_gap':['school_gap'],'shared_border':['school_border'],'language':['school_language'],
                'linked_growth':['school_border','school_language'],'regional_level':['regional_mean']}
        q['regional_mean']=q.E+q.school_gap
        # The regional mean reconstructs a level without subtracting domestic E.
    else:
        extras={'lower_only':['lower','dlower'],'tertiary_only':['roll_tertiary','delta_tertiary'],
           'private_only':['P'],'lower_level':['lower'],'lower_change':['dlower'],'both_levels':blocks['momentum'][:-1]}
    blocks.update(extras)
    rng=np.random.default_rng(SEED+S.index(s)+100*['adoption','expansion','persistence','counts'].index(task))
    res=[]
    for t in range(2012,2022):
        for f in range(5):
            v=q[(q.fold.ne(f)&(q.year+h<t))|(q.fold.eq(f)&(q.year==t))].reset_index(drop=True)
            tr=v.fold.ne(f).values
            if tr.all():continue
            p,_=fit(v,core,blocks,tr,rng,task=='persistence')
            out=v.loc[~tr,['code','year','stage','region','actual']].copy()
            out['task']=task
            for j in ['base','local','momentum']+list(extras):out[j]=p[j]
            out['reported']=v.loc[~tr,blocks['local' if s=='primary' else 'momentum']].notna().all(axis=1)
            res.append(out)
    d=pd.concat(res)
    prior=read(task).query("stage==@s")
    assert len(prior)==len(d)
    np.testing.assert_allclose(d[['base','local','momentum']],prior[['base','local','momentum']],atol=1.e-8)
    rows=[]
    for mode,q in [('all',d),('reported',d[d.reported])]:
        err=q[['base','local','momentum']+list(extras)].sub(q.actual,axis=0)
        loss=err.abs() if task=='expansion' else err**2
        rows.append(dict(stage=s,task=task,sample=mode,systems=q.code.nunique(),windows=len(q),**loss.groupby(q.code).mean().mean().to_dict()))
    return rows,d
if __name__=='__main__':
    x=panel();q=[];cases=[]
    for t,s in [('expansion','primary'),('expansion','secondary'),('persistence','secondary')]:
        rows,d=probe(t,s,x);q.extend(rows);cases.append(d)
    save(pd.DataFrame(q),'components')
    save(pd.concat(cases),'component_cases')
    print(pd.DataFrame(q).round(5).to_string(index=False))
