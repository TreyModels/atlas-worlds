from forecast import *
def losses(p,name):
    y=p.outcome.to_numpy()[:,None]==np.array(CATS)
    return ((p[[name+'_'+c for c in CATS]].to_numpy()-y)**2).sum(1)
def summarize(kinds):
    rng=np.random.default_rng(6614)
    cases=[];subtests=[];prop=[];system=[]
    for kind in kinds:
        dat=pd.read_csv(R/('forecasts_'+kind+'.csv'))
        for s in ST:
            p=dat[dat.stage==s].copy().reset_index(drop=True)
            main=MODELS[1:]; ss=main+['base','history','constant']
            allcols=ss+['median_'+k for k in main]
            err=pd.DataFrame({name:losses(p,name) for name in allcols})
            b=err.groupby(p.code).mean()
            system.append(b.assign(stage=s,kind=kind).reset_index())
            dif=b[['base']].to_numpy()-b[main].to_numpy()
            if kind=='main':
                n=len(b)
                vals=np.vstack([rng.multinomial(n,np.ones(n)/n,size=2000)@dif/n for _ in range(20)])
                lo,hi=np.quantile(vals,[.025/40,1-.025/40],axis=0)
            for j,k in enumerate(main):
                reported=p['measured_'+k]
                a=dict(kind=kind,stage=s,model=k,systems=len(b),windows=len(p),actual_inputs=reported.sum(),reporting_systems=p[reported].code.nunique(),
                       constant=b.constant.mean(),history=b.history.mean(),base=b.base.mean(),loss=b[k].mean(),
                       gain=dif[:,j].mean(),pct=100*dif[:,j].mean()/b.base.mean(),wins=(dif[:,j]>0).sum(),
                       lo=lo[j] if kind=='main' else np.nan,hi=hi[j] if kind=='main' else np.nan,
                       median_gain=b.base.mean()-b['median_'+k].mean())
                cases.append(a)
                if kind!='main':continue
                slices={'measured':reported,'before2017':p.year<=2016,'later':p.year>2016,'unflagged':p.unflagged,
                        'spaced':(p.year-2002)%3==0,'pre2020':p.year<=2016}
                slices.update({'omit '+r:p.region!=r for r in sorted(p.region.unique())})
                slices.update({'prior '+c:p.prior.eq(c) for c in CATS})
                for name,mask in slices.items():
                    g=err.loc[mask,['base',k]].groupby(p.code[mask]).mean()
                    subtests.append(dict(stage=s,model=k,subset=name,systems=len(g),windows=mask.sum(),
                                    gain=(g.base-g[k]).mean(),base=g.base.mean(),loss=g[k].mean(),wins=(g.base>g[k]).sum()))
            for name in ss:
                guess=np.array(CATS)[p[[name+'_'+c for c in CATS]].values.argmax(1)]
                for actual in CATS:
                    mask=p.outcome==actual
                    prop.append(dict(stage=s,kind=kind,model=name,actual=actual,windows=mask.sum(),
                                **{f'pred_{c}':(mask&(guess==c)).sum() for c in CATS}))
            if kind=='main':
                q=p[['code','year','stage','prior','outcome']].copy()
                for model in ss:
                    a=p[[model+'_'+c for c in CATS]]
                    q[model]=np.array(CATS)[a.to_numpy().argmax(1)]
                q['miss']=q['all']!=q.outcome
                if s==ST[0]:labels=[]
                labels.append(q)
    write(pd.concat(labels),'hits_misses')
    write(pd.DataFrame(prop),'confusion')
    write(pd.DataFrame(subtests),'sensitivity')
    write(pd.concat(system),'country_errors')
    out=pd.DataFrame(cases)
    write(out,'scores')
    print(out[out.kind.eq('main')][['stage','model','systems','windows','actual_inputs','gain','pct','wins','lo','hi']].round(5).to_string(index=False))
    v=pd.read_csv(R/'donor_checks.csv').groupby(['stage','variable'])[['tests','reported','assessed','drawn_error','median_error']].sum()
    for k in ['drawn','median']:v[k+'_error']/=v.assessed.replace(0,np.nan)
    write(v.reset_index(),'masked')
if __name__=='__main__':summarize(sys.argv[1:] or ['main','narrow','wide','adjoining'])
