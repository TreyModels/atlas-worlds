"""Different outcomes are tested separately. Never pool these scores with gross enrolment."""
from models import *
from scipy.special import expit,logit
def survey():
    d=pd.read_csv(D/'data/completion.csv.gz')
    assert set(d[d['sample']=='MICS'].code).isdisjoint(d[d['sample']=='DHS'].code)
    scores=[]; out=[]
    for s,q in d.groupby('stage'):
        p=q[['bottom0','top0','bottom1','top1']].to_numpy()
        # Solve for the common intercept that matches each observed two-group midpoint.
        # Optional annual change in relative log odds is calibrated only on DHS.
        x=logit(.001+.998*p[:,:2])
        midpoint=p[:,2:].mean(1)
        gap=p[:,3]-p[:,2]
        original=p[:,1]-p[:,0]
        n=(q.end-q.start).to_numpy()
        train=(q['sample']=='DHS').to_numpy()
        assert train.sum()==33 and (n>0).all()
        grid=np.arange(-150,151)*.001
        m=x[:,None,:]+(n[:,None]*grid[None,:])[:,:,None]*np.array([-.5,.5])[None,None,:]
        lo=np.full(m.shape[:2],-40.);hi=-lo
        for _ in range(55):
            v=(lo+hi)/2
            rate=np.clip((expit(m+v[:,:,None])-.001)/.998,0,1)
            small=rate.mean(2)<midpoint[:,None]
            lo=np.where(small,v,lo);hi=np.where(small,hi,v)
        assert np.abs(rate.mean(2)-midpoint[:,None]).max()<1.e-9
        estimate=rate[:,:,1]-rate[:,:,0]
        loss=np.abs(estimate[train]-gap[train,None]).mean(0)
        for label,allowed in [('common',grid==0),('rich_extra',grid>=0),('either',grid==grid)]:
            j=min(np.flatnonzero(allowed),key=lambda a:(loss[a],abs(grid[a])))
            pred=100*(estimate[:,j]-original)
            actual=100*(gap-original)
            y=q[['stage','code','sample','start','end']].copy()
            y['actual_change']=actual;y['predicted_change']=pred;y['error']=pred-actual
            y['rule']=label;y['annual_odds_shift']=grid[j];y['same_direction']=np.sign(actual)==np.sign(pred)
            out.append(y)
            for typ,g in y.groupby('sample'):
                scores.append(dict(stage=s,sample=typ,model=label,systems=len(g),annual_log_odds=grid[j],
                     mae=g.error.abs().mean(),hits=g.same_direction.sum(),actual_wider=(g.actual_change>0).sum(),
                     predicted_wider=(g.predicted_change>0).sum(),no_change_mae=g.actual_change.abs().mean()))
    save(pd.DataFrame(scores),'survey_scores')
    save(pd.concat(out),'survey_cases')
def entries():
    p=panel()
    fields=['code','stage','year']
    e=pd.read_csv(D/'data/register.csv.gz')
    log=[]; res=[]
    for stage,sample in e.groupby('stage'):
        for fold in range(5):
            peer=peers(p,[f for f in range(5) if f!=fold])
            q=sample.merge(peer,on=fields,validate='1:1')
            q['L']=np.log(q['now']); q['dL']=100*np.log(q['now']/q['prior'])
            q['actual']=100*np.log(q['later']/q['now'])
            q['formal_floor']=q.E*q.wage_emp/100
            q['funding_pay']=q.H*q.W
            q=q[q[['ageLog','dageLog','inc','dinc','H','G','W']].notna().all(axis=1)].copy()
            base=['L','dL','ageLog','dageLog','inc','dinc']
            human=['W','dY']; competition=['E','dE','formal_floor','priorStep'];diffusion=['peer','trend']
            models={'development':base,'human':base+human,'competition':base+competition,'diffusion':base+diffusion,
                    'motor':base+human+competition+['G','H','funding_pay']}
            for t in q.loc[q.fold==fold,'year'].unique():
                tr=q[(q.fold!=fold)&(q.year+3<=t)]
                ts=q[(q.fold==fold)&(q.year==t)]
                ok=len(tr)>=40 and tr.code.nunique()>=12
                log.append(dict(stage=stage,fold=fold,origin=t,last_train_target=tr.year.max()+3,train=len(tr),systems=tr.code.nunique(),eligible=len(ts),score=ok))
                if not ok:continue
                assert not set(tr.code)&set(ts.code)
                z=pd.concat([tr,ts]).reset_index(drop=True)
                train=z.index<len(tr);weights_=weights(tr)
                record=ts[['code','year','stage','fold','actual']].copy()
                record['zero']=0;record['trend']=ts.dL
                for name,cols in models.items():
                    a=z[cols]; f=a.fillna(tr[cols].median()).fillna(0)
                    X=scale(np.c_[f.to_numpy(),a.isna().to_numpy(float)],train,weights_)
                    record[name]=ridge(X,z.actual.to_numpy(),train,weights_)[~train]
                res.append(record)
    forecasts=pd.concat(res)
    save(pd.DataFrame(log),'entry_calendar');save(forecasts,'entry_cases')
    assert forecasts.code.nunique()==27 and len(forecasts)==36
    err=forecasts[MAIN+['zero','trend']].sub(forecasts.actual,axis=0).abs().groupby(forecasts.code).mean()
    out=pd.DataFrame({'model':err.columns,'mae':err.mean().values,'systems':len(err),'rows':len(forecasts),
                      'wins_over_base':err.lt(err.development,axis=0).sum().values})
    save(out,'entry_scores')
if __name__=='__main__':
    if not (R/'recovery.csv').exists():raise SystemExit('Recovery comes first')
    survey()
    entries()
