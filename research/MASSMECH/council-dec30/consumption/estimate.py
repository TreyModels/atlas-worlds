"""Past-only country-blocked ridge forecasts. No later staffing data are used."""
from histories import np,pd,levels,pair,peer
from scipy.spatial import cKDTree

M=20
def zfit(a,n):
    mu=a[:n].mean(axis=0)
    scale=a[:n].std(axis=0)
    mult=np.divide(1.,scale,out=np.zeros_like(scale),where=scale>1e-12)
    return mu,mult
def complete(a,n,stages,rng,reverse,complete_only,mask):
    # No outcome or consumption term is used to choose teacher donors.
    cols=[]; flags=[]; checks=[]; suppressed=[]
    for s in stages:
        q=a[[s+'_staff',s+'_density']].to_numpy()
        miss=np.isnan(q)
        if complete_only:
            assert not miss.any()
            cols.append(np.broadcast_to(q,(M,*q.shape)))
            continue
        names=['year','income',s+'_ratio',s+'_age']
        if not reverse:names.append(s+'_roll')
        v=a[names].to_numpy(float)
        mu,mult=zfit(v,n); v=(v-mu)*mult
        donor=np.flatnonzero(~miss[:n].any(axis=1))
        country=a.code.to_numpy()
        if len(np.unique(country[donor]))<3:
            suppressed.append(s); continue
        target=miss.any(axis=1)
        if mask: target[n:]=True
        ids=np.flatnonzero(target)
        completed=np.repeat(q[None,:,:],M,axis=0)
        if len(ids):
            # Excluding all own histories removes at most n_years candidates.
            k=min(10+a.year.nunique(),len(donor))
            _,ind=cKDTree(v[donor]).query(v[ids],k=k,workers=1)
            cands=donor[ind]
            good=country[cands]!=country[ids,None]
            counts=np.minimum(good.sum(axis=1),10)
            assert (counts>=2).all()
            order=np.argsort(~good,axis=1,kind='stable')[:,:10]
            nearest=np.take_along_axis(cands,order,axis=1)
            draws=nearest[np.arange(len(ids)),rng.integers(0,counts,size=(M,len(ids)))]
            assert (draws<n).all() and (country[draws]!=country[ids]).all()
            sampled=q[draws]
            completed[:,ids,:]=np.where(miss[ids],sampled,q[ids])
            if mask:
                test=(ids>=n)&(~miss[ids].any(axis=1))
                for j,var in enumerate(['teacher_growth','teacher_log_density']):
                    vals=sampled[:,test,j]
                    if vals.shape[1]:
                        target_ids=ids[test]
                        lo,hi=np.quantile(vals,[.05,.95],axis=0)
                        checks.append(pd.DataFrame(dict(stage=s,field=var,code=country[target_ids],year=a.year.to_numpy()[target_ids],
                                                  actual=q[target_ids,j],estimate=vals.mean(axis=0),low=lo,high=hi)))
        assert np.isfinite(completed).all()
        assert np.all(completed[:,~miss]==q[~miss])
        cols.append(completed); flags.append(miss.astype(float))
    if not cols:return np.empty((M,len(a),0)),checks,suppressed
    if flags:
        cols.append(np.broadcast_to(np.column_stack(flags),(M,len(a),2*len(flags))))
    return np.concatenate(cols,axis=2),checks,suppressed
def fit(b,y,n,counter=None):
    # OLS intercept is the conditional mean at centered predictors, after clipping.
    mu,mult=zfit(b,n)
    z=np.clip((b-mu)*mult,-3,3)
    zm=z[:n].mean(axis=0); ym=y[:n].mean(axis=0)
    X=z[:n]-zm
    coef=np.linalg.solve(X.T@X+(.03*n)*np.eye(X.shape[1]),X.T@(y[:n]-ym))
    baseline=ym+(z[n:]-zm)@coef
    contrast=np.zeros_like(baseline)
    if counter is not None:
        h=counter.shape[-1]
        u=np.clip((counter-mu[-h:])*mult[-h:],-3,3)
        contrast=(u[0]-u[1])@coef[-h:]
    return baseline,contrast
def support(a,n):
    inc=a.income.to_numpy(); dg=a.incgrow.to_numpy()
    g=a.g.to_numpy()[:n]; country=a.code.to_numpy()[:n]
    band=[(g>=-7.5)&(g< -2.5),(g>=-2.5)&(g<=2.5)]
    return np.array([all(np.unique(country[b&(np.abs(inc[:n]-i)<=np.log(3))&(np.abs(dg[:n]-j)<=5)]).size>=3
                     for b in band) for i,j in zip(inc[n:],dg[n:])])
def policy(x,f):
    law=peer(x,f,'law',False)
    p={'policy':law}
    for s in levels:
        p[s+'_regional'],p[s+'_fallback']=peer(x,f,s+'_roll',True)
    return x.assign(**p)
def scenarios():
    yield 'main',pair,'pair',None
    yield 'measured',pair,'pair',None
    yield 'one_year',pair,'pair',None
    for v in ['aid','secondary_budget','policy']:
        yield v+'_common',pair,'pair',v
        yield v+'_adjusted',pair,'pair',v
    yield 'forward_common',pair,'pair','future'
    yield 'reverse',pair,'pair','future'
    for s in levels:
        yield s+'_own',[s],s+'_ok',None
        yield s+'_common',[s],'all4',None
def fit_block(x,f,scenario,stages,criterion,extra,ledger,mask_rows):
    reverse=scenario=='reverse'
    chosen=x[criterion].copy()
    if extra:chosen &= x[extra].notna()
    if scenario=='measured':chosen &= x.upper_teachers&x.lower_teachers
    if scenario=='one_year':chosen &= x.g1.notna()
    z=x[chosen].copy()
    if scenario=='one_year':z['g']=z.g1
    # Baseline columns are fixed within a fold. Region membership is known at origin.
    const=['year','income','incgrow']
    for s in stages:
        const.extend([s+'_age',s+'_ratio'])
        if not reverse:const.extend([s+'_roll',s+'_regional',s+'_fallback'])
    if scenario.endswith('_adjusted'):const.append(extra)
    if reverse:const.append('g')
    if len(stages)==2:
        z['difference']=z.upper_next_roll-z.lower_next_roll
        z['past_difference']=z.upper_roll-z.lower_roll
        names,targets,lag=['upper','difference'],['upper_next_roll','difference'],['upper_roll','past_difference']
    else:
        names=stages;targets=[stages[0]+'_next_roll'];lag=[stages[0]+'_roll']
    if reverse:names,targets,lag=['consumption'],['future'],['g']
    for year in range(2012,2022):
        train=z[(z.fold!=f)&(z.year+3<year)]
        test=z[(z.fold==f)&(z.year==year)]
        n=len(train);nc=train.code.nunique();neg=train.loc[train.g<0,'code'].nunique()
        record=dict(scenario=scenario,year=year,fold=f,training=n,systems=nc,contracting=neg,
                    latest_end=train.year.max()+3,eligible_test=len(test),teacher_terms_omitted='')
        ledger.append(record)
        if not len(test) or n<40 or nc<12 or neg<5:
            record['status']='empty test' if not len(test) else 'training support'
            continue
        assert not set(train.code)&set(test.code) and (train.year+3).max()<year
        a=pd.concat([train,test],ignore_index=True)
        rng=np.random.default_rng(301226+year*10+int(f))
        b=np.column_stack([a[const].to_numpy(float),pd.get_dummies(a.region,dtype=float).values])
        c,checks,suppress=complete(a,n,stages,rng,reverse,scenario=='measured',scenario=='main')
        mask_rows.extend(checks)
        record.update(teacher_terms_omitted=' '.join(suppress),status='fit')
        if reverse:
            extra_cols=a[['upper_roll','lower_roll']].to_numpy()
            counter=None
        else:
            g=a.g.to_numpy()
            income=a.income.to_numpy()-train.income.mean()
            S=np.maximum(0,-g)
            extra_cols=np.column_stack([g,S,S*income])
            counter=np.zeros((2,len(test),3))
            counter[0,:,0]=-5;counter[0,:,1]=5;counter[0,:,2]=5*income[n:]
        y=a[targets].to_numpy()
        assert np.isfinite(b).all() and np.isfinite(extra_cols).all() and np.isfinite(y).all()
        res=[]
        for h in range(M if scenario!='measured' else 1):
            basic=np.column_stack([b,c[h]])
            base,_=fit(basic,y,n)
            aug,contrast=fit(np.column_stack([basic,extra_cols]),y,n,counter)
            res.append(np.stack([base,aug,contrast]))
        base,aug,contrast=np.mean(res,axis=0)
        b10,a10,_=np.mean(res[:10],axis=0)
        supported=support(a,n) if scenario=='main' else np.zeros(len(test),bool)
        for j,t in enumerate(names):
            u=test[['code','year','fold','region','income','incgrow','g']].copy()
            u['scenario']=scenario;u['outcome']=t;u['actual']=y[n:,j]
            u['prior']=test[lag[j]];u['baseline']=base[:,j];u['augmented']=aug[:,j]
            u['baseline10']=b10[:,j];u['augmented10']=a10[:,j]
            u['contrast']=np.where(supported,contrast[:,j],np.nan)
            u['clean']=test[[s+'_clean' for s in stages]].all(axis=1)
            u['staff_complete']=test[[s+'_teachers' for s in stages]].all(axis=1)
            yield u
