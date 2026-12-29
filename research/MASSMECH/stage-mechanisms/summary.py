from design import *
block=list(fields('expansion','primary')[1])
models=['constant','flat','trend','base']+block+['combined','additive']+['omit_'+k for k in block]
pairs=[('base',k) for k in block+['combined']]+[('additive','motor')]
def loss(q,task,median=False):
    pred=q[[(('median_'+k) if (median and k not in ['flat','constant','trend']) else k) for k in models]].copy()
    pred.columns=models
    d=pred.sub(q.actual,axis=0)
    return d**2 if task in ('adoption','persistence') else d.abs()
def run():
    rng=np.random.default_rng(29324)
    rows=[];comparison=[];subs=[];coverage=[];mask=[];systems=[]
    x=panel()
    for task in ['adoption','expansion','persistence','counts']:
        p=read(task)
        for stage,q in p.groupby('stage'):
            binary=task in ['adoption','persistence']
            h=dict(task=task,stage=stage)
            err=loss(q,task)
            by=err.groupby(q.code).mean()
            systems.append(by.reset_index().assign(**h))
            common={**h,'systems':len(by),'windows':len(q),'events':int(q.actual.sum()) if binary else None,
                    'actual':q.groupby('code').actual.mean().mean()}
            scores=by.mean().to_dict()
            rows.append({**common,**scores})
            wins=np.stack([(by[i]-by[j]).values for i,j in pairs],axis=1)
            # Equal-weight system resampling. Do not treat overlapping windows as independent.
            boot=np.vstack([rng.multinomial(len(by),np.repeat(1/len(by),len(by)),size=2500)@wins/len(by) for _ in range(20)])
            bounds=np.quantile(boot,[.025/77,1-.025/77],axis=0)
            for k,(i,j) in enumerate(pairs):
                v=wins[:,k]
                comparison.append({**common,'reference':i,'model':j,'gain':v.mean(),'pct_of_reference':100*v.mean()/scores[i],
                    'low':bounds[0,k] if task!='counts' else None,'high':bounds[1,k] if task!='counts' else None,
                    'wins':(v>0).sum(),'losses':(v<0).sum(),'omission_cost':scores['omit_'+j]-scores['combined'] if j in block and i=='base' else None})
            populations=[('first',q.year<=2016),('later',q.year>2016),('actor',q.actor),('pay_fell',q.paycut),
                       ('pay_other',q.dW.notna()&~q.paycut),('median',q.year>0)]
            populations += [('omit '+reg,q.region.ne(reg)) for reg in sorted(q.region.unique())]
            for label,sel in populations:
                el=loss(q,task,True) if label=='median' else err
                a=el[sel].groupby(q.code[sel]).mean()
                sub=dict(**h,group=label,systems=len(a),windows=int(sel.sum()),events=q.actual[sel].sum() if binary else None)
                if len(a)>=8:sub.update(a.mean().to_dict())
                subs.append(sub)
            tab,_,features,_=sample(x,task,stage)
            b=q[['code','year']].merge(tab,on=['code','year'],validate='1:1')
            for label,cols in features.items():
                sel=b[[i for i in cols if i!='joint']].notna().all(axis=1)
                coverage.append(dict(**h,block=label,rows=len(q),systems=q.code.nunique(),complete_rows=sel.sum(),
                                     complete_systems=b[sel].code.nunique()))
        m=read(task+'_masked')
        for (s,v),a in m.groupby(['stage','variable']):
            z=a[a.donors>0]
            n=z.observed.sum()
            mask.append(dict(task=task,stage=s,variable=v,total=a.rows.sum(),seen=a.observed.sum(),assessed=n,
                    donor_mae=z.donor_total_error.sum()/n if n else None,median_mae=z.median_total_error.sum()/n if n else None))
    save(pd.concat(systems),'country_losses')
    for table,f in [(rows,'scores'),(comparison,'contrasts'),(subs,'checks'),(coverage,'coverage'),(mask,'masked')]:
        save(pd.DataFrame(table),f)
    a=pd.DataFrame(comparison);b=pd.DataFrame(rows)
    print(b[['task','stage','systems','windows','events','actual']+models[:15]].round(4).to_string(index=False))
    print('Intervals above or below zero')
    print(a[(a.low>0)|(a.high<0)][['task','stage','reference','model','gain','low','high']].round(6).to_string(index=False))
if __name__=='__main__':run()
