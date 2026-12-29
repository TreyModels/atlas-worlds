"""Exploratory checks of directions, sparse law events and the overlap of finance observations."""
from summary import *
def run():
    tab=[];out=[];prior=read('within_system');bootstrap=np.random.default_rng(29812)
    for (s,k),g in prior.groupby(['stage','outcome']):
        v=g.difference.values
        l,h=np.quantile(bootstrap.choice(v,size=(20000,len(v))).mean(1),[.025/12,1-.025/12])
        out.append(dict(stage=s,outcome=k,systems=len(v),positive=sum(v>0),negative=sum(v<0),mean=v.mean(),low=l,high=h))
    save(pd.DataFrame(out),'within_intervals')
    # The no-change benchmark and the added information of the simpler building blocks.
    for task in ['expansion','counts','persistence','adoption']:
        q=read(task)
        for s,g in q.groupby('stage'):
            loss_=loss(g,task).groupby(g.code).mean()
            ref='constant' if task in ['persistence','adoption'] else 'flat'
            for name in ['base']+block+['combined']:
                d=loss_[ref]-loss_[name]
                row=dict(task=task,stage=s,model=name,ref=ref,systems=len(d),wins=(d>0).sum(),gain=d.mean())
                if task=='adoption':
                    # Ties receive half credit. No data-dependent threshold.
                    x=g[g.actual.eq(1)][name].values
                    y=g[g.actual.eq(0)][name].values
                    row.update(auc=np.mean(x[:,None]>y)+.5*np.mean(x[:,None]==y),
                               mean_when_extended=x.mean(),mean_other=y.mean())
                tab.append(row)
    save(pd.DataFrame(tab),'benchmarks')
    # Reconstruct the actual denominator contribution and identify common-stage exposure.
    p=read('law_pairs')
    pairs=[]
    for label,b in p.groupby('stage'):
        den=b.copy()
        for g in ['extension_','control_']:
            den[g+'log_ratio']=den[g+'nextN']-den[g+'nextA']
        for field in ['nextN','nextA','log_ratio','nextE']:
            v=den.groupby(['treated','year'])[['extension_'+field,'control_'+field]].mean().groupby('treated').mean()
            gap=v.iloc[:,0]-v.iloc[:,1]
            pairs.append(dict(stage=label,measure=field,n=len(gap),numerator=v.iloc[:,0].mean(),comparison=v.iloc[:,1].mean(),gap=gap.mean()))
    save(pd.DataFrame(pairs),'accounting')
    # All actor values measured at forecast origin. Estimate gain on original over baseline.
    a=[]
    for task in ['adoption','expansion','persistence']:
        for stage,q in read(task).groupby('stage'):
            L=loss(q,task)
            for kind,sel in [('measured',q.actor),('missing',~q.actor)]:
                v=L[sel].groupby(q.code[sel]).mean()
                if len(v)<8:continue
                a.append(dict(stage=stage,task=task,kind=kind,systems=len(v),rows=sel.sum(),gain=(v.base-v.motor).mean(),
                         interaction=(v.additive-v.motor).mean(),baseline=v.base.mean()))
    save(pd.DataFrame(a),'motor_observed')
if __name__=='__main__':run()
