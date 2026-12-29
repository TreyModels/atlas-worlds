"""Test subsequent schooling growth using only the frozen country-survey aggregates."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import logit,expit
from scipy.stats import t

HERE=Path(__file__).resolve().parent
ROUTES={'conditional':('primary','lower'),'lower':('primary','lower'),
        'upper':('primary','secondary'),'higher':('secondary','higher')}
COLS=['rich','poor','difference']
EPS=1e-9

def save(data,name):
    pd.DataFrame(data).to_csv(HERE/(name+'.csv'),index=False,float_format='%.12g')

def panel():
    cells=pd.read_csv(HERE/'inputs.csv')
    assert not cells.duplicated(['iso3','year','metric']).any()
    assert set(cells.survey)=={'DHS'}
    rows=[]; ledger=[]
    for route,(src,dst) in ROUTES.items():
        for (iso,year),g in cells.groupby(['iso3','year'],sort=True):
            g=g.set_index('metric')
            l,y=g.loc[src],g.loc[dst]
            item=dict(route=route,iso3=iso,year=year,country=l.country)
            fail=[]
            for c in [src,dst]:
                r=g.loc[c]
                if r.n_rates<4:fail.append(c+' rate missing')
                if r.n_bases<4:fail.append(c+' denominator missing')
                if r.minimum_count<50:fail.append(c+' denominator under 50')
                if not fail:
                    assert r.minimum_count>=50 and np.isclose(r.bottom,(r.q1+r.q2)/2) and np.isclose(r.top,(r.q4+r.q5)/2)
            if not fail and route=='conditional':
                if min(l.top,l.bottom)<=0:fail.append('zero primary completion group')
                for k in [1,2,4,5]:
                    if l['n'+str(k)]!=y['n'+str(k)]:fail.append('different denominators')
                    if l['q'+str(k)]<y['q'+str(k)]:fail.append('non-nested quintile rates')
            ledger.append(dict(**item,status=', '.join(sorted(set(fail))) if fail else 'eligible'))
            if fail:continue
            rows.append(dict(**item,lr=l.top,lp=l.bottom,
                yr=100*y.top/l.top if route=='conditional' else y.top,
                yp=100*y.bottom/l.bottom if route=='conditional' else y.bottom))
    save(ledger,'wave_screen')
    w=pd.DataFrame(rows)
    coverage=[]
    for (route,iso),g in pd.DataFrame(ledger).groupby(['route','iso3']):
        years=g.year[g.status=='eligible'].tolist()
        coverage.append(dict(route=route,iso3=iso,country=g.country.iloc[0],n=len(years),
            years=' '.join(map(str,years)),status='discovery' if iso=='PHL' else ('eligible' if len(years)>=3 else 'too few surveys')))
    save(coverage,'coverage')
    return w

def windows(w):
    rows=[]
    for (route,iso),z in w.groupby(['route','iso3']):
        z=z.sort_values('year').reset_index(drop=True)
        n=len(z)
        if n<3:continue
        j=min(range(1,n-1),key=lambda i:(abs(2*z.year[i]-z.year[0]-z.year[n-1]),i))
        for arm,i,k,l,m in [('main',0,j,j,n-1),('reverse',j,n-1,0,j),
                *([('separated',0,1,n-2,n-1)] if n>=4 else []),
                *[('rolling',u,u+1,u+1,u+2) for u in range(n-2)]]:
            a,b,c,d=[z.iloc[v] for v in [i,k,l,m]]
            p=b.lp-a.lp
            r=b.lr-a.lr
            signed=p-r
            start=a.lr-a.lp
            K=max(0,min(start,p,signed))
            if K<EPS:K=0.
            record=dict(route=route,iso3=iso,country=a.country,arm=arm,n_waves=n,
                A=a.year,B=b.year,S=c.year,C=d.year,prior_years=b.year-a.year,later_years=d.year-c.year,
                gain_poor=p,gain_rich=r,signed=signed,K=K,x=K/(b.year-a.year),
                x_poor=p/(b.year-a.year),x_signed=signed/(b.year-a.year),
                x_no_loss=0 if r < -EPS else K/(b.year-a.year))
            for letter,o in [('A',a),('B',b),('S',c),('C',d)]:
                for key in ['lr','lp','yr','yp']:record[key+letter]=o[key]
            rows.append(record)
    all_rows=pd.DataFrame(rows)
    save(all_rows[all_rows.iso3=='PHL'],'discovery')
    return all_rows[all_rows.iso3!='PHL'].reset_index(drop=True)

def h(x):
    return logit(.001+.998*x/100)

def inverse(z):
    return 100*(expit(z)-.001)/.998

def benchmark(g,group,method):
    # S starts the response. A,B bound the exposure. S=B in the main design.
    # All rows from the evaluation country are absent from its training sample.
    iso=g.iso3.to_numpy()
    start=g['y'+group+'S'].to_numpy()
    end=g['y'+group+'C'].to_numpy()
    span=g.later_years.to_numpy()
    obs=(end-start)*10/span
    out=pd.DataFrame(dict(start=start,end=end,obs=obs))
    if method in ['zero','pace']:
        change=np.zeros(len(g)) if method=='zero' else (g['y'+group+'B']-g['y'+group+'A']).to_numpy()*10/g.prior_years.to_numpy()
        out['expected']=change
        out['residual']=obs-change
        return out
    linear=method=='linear'
    target=(end-start)/span if linear else (h(end)-h(start))/span
    anchor='A' if method=='early' else 'S'
    X=[np.ones(len(g))]
    if linear:X.append(start/100)
    if method!='drift':
        X.extend([g['l'+group+anchor].to_numpy()/100,
                  (g['yr'+anchor]-g['yp'+anchor]).to_numpy()/100])
    if method=='momentum':
        X.append((h(g['y'+group+'B'])-h(g['y'+group+'A'])).to_numpy()/g.prior_years.to_numpy())
    X=np.stack(X,axis=1)
    weights=1/np.sqrt(g.groupby('iso3').iso3.transform('size').to_numpy())
    pred=np.zeros(len(g));outside=np.zeros(len(g),dtype=bool)
    for code in pd.unique(iso):
        train=iso!=code
        assert train.sum()>=X.shape[1]
        beta,_,rank,_=np.linalg.lstsq(X[train]*weights[train,None],target[train]*weights[train],rcond=None)
        assert rank==X.shape[1]
        pred[~train]=X[~train]@beta
        outside[~train]=((X[~train]<X[train].min(axis=0)-EPS)|(X[~train]>X[train].max(axis=0)+EPS)).any(axis=1)
    raw=start+pred*span if linear else inverse(h(start)+pred*span)
    bound=raw.clip(0,100)
    out['predicted']=bound
    out['outside']=outside
    out['clipped']=abs(raw-bound)>EPS
    out['expected']=(bound-start)*10/span
    out['residual']=obs-out.expected
    return out

def score(g,method='main'):
    out=g.reset_index(drop=True).copy()
    for key,group in [('rich','r'),('poor','p')]:
        a=benchmark(out,group,method)
        for c in a:out[key+'_'+c]=a[c]
        out[key]=a.residual
    out['difference']=out.rich-out.poor
    return out

def slopes(v,exposure='x',raw=False):
    # Average multiple windows within each country only for the rolling check.
    z=v[COLS].to_numpy()
    if raw:z=z*v.later_years.to_numpy()[:,None]/10
    x=v[exposure].to_numpy()/10 if raw else v[exposure].to_numpy()
    if v.iso3.duplicated().any():
        a=pd.DataFrame(np.column_stack((x,z))).groupby(v.iso3.to_numpy()).mean().to_numpy()
        x,z=a[:,0],a[:,1:]
    side=x-x.mean()
    if side@side<EPS:return np.full(3,np.nan)
    return (side@z)/(side@side)

def main_inference(g,s):
    assert not g.iso3.duplicated().any()
    count=len(g); pos=int((g.x>0).sum())
    point=slopes(s)
    estimates=np.array([slopes(score(g[g.iso3!=k])) for k in g.iso3])
    valid=np.isfinite(estimates).all(axis=0)
    se=np.sqrt(((estimates-estimates.mean(axis=0))**2).sum(axis=0)*(count-1)/count)
    enough=count>=12 and pos>=4 and len(set(g.x.round(8)))>=4
    results=[]
    for j,key in enumerate(COLS):
        use=enough and valid[j] and se[j]>EPS
        width=t.ppf(.975,count-1)*se[j] if use else np.nan
        results.append(dict(route=g.route.iloc[0],contrast=key,n=count,positive=pos,
            min_x=g.x.min(),max_x=g.x.max(),beta=point[j],se=se[j] if use else np.nan,
            lo=point[j]-width,hi=point[j]+width,
            p=2*t.sf(abs(point[j])/se[j],count-1) if use and key!='poor' else np.nan,
            adequate=bool(use),jack_min=np.nanmin(estimates[:,j]) if valid.any() else np.nan,
            jack_max=np.nanmax(estimates[:,j]) if valid.any() else np.nan,
            positive_above=int(((g.x.to_numpy()>0)&(s[key].to_numpy()>EPS)).sum()),
            other_above=int(((g.x.to_numpy()==0)&(s[key].to_numpy()>EPS)).sum())))
    return results,pd.DataFrame(dict(route=g.route.iloc[0],omitted=g.iso3.to_numpy(),rich=estimates[:,0],
                                    poor=estimates[:,1],difference=estimates[:,2]))

def run():
    w=windows(panel())
    main=[];stats=[];jack=[];checks=[];diagnostics=[];others=[]
    for route in ROUTES:
        z=w[w.route==route].copy()
        g=z[z.arm=='main'].reset_index(drop=True)
        s=score(g)
        main.append(s)
        status,leave=main_inference(g,s)
        stats.extend(status);jack.append(leave)
        def check(label,frame,exposure='x',raw=False):
            slope=slopes(frame,exposure,raw)
            checks.append(dict(route=route,check=label,n=frame.iso3.nunique(),rows=len(frame),
                positive=frame.loc[frame[exposure]>EPS].iso3.nunique(),rich=slope[0],poor=slope[1],difference=slope[2]))
        for method in ['main','zero','drift','linear','early','pace','momentum']:
            v=s if method=='main' else score(g,method)
            check(method,v)
            for key in ['rich','poor']:
                diagnostics.append(dict(route=route,model=method,group=key,n=len(v),
                    mae_per_decade=abs(v[key]).mean(),mae_end=abs(v[key]*v.later_years/10).mean(),
                    mean_error=(v[key]*v.later_years/10).mean(),
                    outside=v[key+'_outside'].sum() if key+'_outside' in v else np.nan,
                    clipped=v[key+'_clipped'].sum() if key+'_clipped' in v else np.nan))
            if method!='main':others.append(v.assign(model=method))
        for exposure in ['x_poor','x_signed','x_no_loss']:check(exposure,s,exposure)
        check('unannualized',s,'K',True)
        trimmed=g[g.yrS.between(1,99)&g.ypS.between(1,99)]
        if len(trimmed)>=6:
            v=score(trimmed)
            check('rates_1_99',v)
            others.append(v.assign(model='rates_1_99'))
        else:check('rates_1_99_drift',score(trimmed,'drift'))
        for arm in ['reverse','rolling']:
            v=score(z[z.arm==arm])
            check(arm,v)
            others.append(v.assign(model='main'))
        sep=z[z.arm=='separated'].copy()
        for label,sub in [('separated',sep),('matched_shared',g[g.iso3.isin(sep.iso3)])]:
            for method in ['drift','zero']:
                v=score(sub,method)
                check(label+'_'+method,v)
                others.append(v.assign(model=label+'_'+method))
    a=pd.DataFrame(stats)
    family=a[a.contrast!='poor'].copy()
    assert len(family)==8
    test=family.p.fillna(1.).sort_values()
    holm=np.minimum(1,np.maximum.accumulate(test.to_numpy()*np.arange(len(test),0,-1)))
    a.loc[test.index,'holm']=holm
    save(a,'summary')
    save(pd.concat(main,ignore_index=True),'cases')
    save(pd.concat(jack,ignore_index=True),'jackknife')
    save(pd.concat(others,ignore_index=True),'other_cases')
    save(checks,'sensitivity')
    save(diagnostics,'performance')
    print('Main country comparisons:',sum(len(u) for u in main))
    print(a[['route','contrast','n','positive','max_x','beta','lo','hi','p','holm','jack_min','jack_max','positive_above']].round(3).to_string(index=False))

if __name__=='__main__':run()
