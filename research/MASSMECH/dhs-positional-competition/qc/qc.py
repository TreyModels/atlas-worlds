"""Independent verification from the published DHS wealth tables. Aggregate rates only."""
import csv, sys, hashlib
from collections import defaultdict
from pathlib import Path
from math import log, exp, sqrt, isclose
from itertools import product
import numpy as np
from scipy.stats import t

ROOT=Path(__file__).resolve().parents[1]
SRC=Path(sys.argv[1]).expanduser() if len(sys.argv)>1 else ROOT.parent/'dhs-wealth-transitions'
ROUTES=dict(conditional=('primary','lower'),lower=('primary','lower'),upper=('primary','secondary'),higher=('secondary','higher'))
def get(path):
    with path.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def published(rel,hashcode):
    path=SRC/rel
    assert hashlib.sha256(path.read_bytes()).hexdigest()==hashcode,rel
    return get(path)
def close(x,y,tol=3e-6):
    if not isclose(x,y,rel_tol=0,abs_tol=tol):raise ValueError((x,y))
def available():
    groups=defaultdict(dict)
    for r in published('wide/cells.csv','df6a56115f2353f224ac163d85d8045d361deff62318a5cb882009b6cfb487d8'):
        if r['iso3']=='PHL' or not r['minimum_count'] or float(r['minimum_count'])<50:continue
        values=[float(r['q'+q]) for q in '1245']
        close((values[0]+values[1])/2,float(r['bottom']))
        close((values[2]+values[3])/2,float(r['top']))
        groups[r['iso3'],int(r['year'])][r['metric']]=(values,float(r['minimum_count']))
    out={name:defaultdict(dict)for name in ROUTES}
    for (iso,year),values in groups.items():
        for route,(a,b) in ROUTES.items():
            if a not in values or b not in values:continue
            x,n=values[a];y,m=values[b]
            if route=='conditional':
                assert n==m and all(s<=r for s,r in zip(y,x))
                if min(sum(x[:2]),sum(x[2:]))<=0:continue
            row=[(sum(x[2:])/2,sum(y[2:])/2),(sum(x[:2])/2,sum(y[:2])/2)]
            if route=='conditional':row=[(p,100*q/p)for p,q in row]
            out[route][iso][year]=np.array(row)
    return out

def selected(countries):
    result={}
    for c,obs in countries.items():
        times=sorted(obs)
        if len(times)<3:continue
        a,d=times[0],times[-1]
        b=min(times[1:-1],key=lambda x:(abs(2*x-a-d),x))
        result[c]=((a,b,d),np.stack([obs[a],obs[b],obs[d]]))
    return result
def catch(u,v):
    rich0,poor0=u;rich1,poor1=v
    # Positive part of the closing of an existing deficit. Cap the
    # contribution at the positive gain in the poorer group's rate.
    gap_before=max(0.,rich0-poor0)
    gap_after=max(0.,rich1-poor1)
    return max(0.,min(poor1-poor0,gap_before-gap_after))
def slope(x,y):
    u=x-np.mean(x)
    return (u @ y)/(u@u)
def h(x): return np.log((.001+.00998*x)/(.999-.00998*x))
def invert(z):return np.clip((1/(1+np.exp(-z))-.001)/.00998,0,100)

def refit(cases,reverse=False,drift=False):
    codes=sorted(cases)
    l=[]; starts=[]; final=[]; length=[];X=[]
    for iso in codes:
        dates,w=cases[iso]
        a,b,c,d=(1,2,0,1) if reverse else (0,1,1,2)
        X.append(catch(w[a,:,0],w[b,:,0])/(dates[b]-dates[a]))
        length.append(dates[d]-dates[c]);l.append(w[c,:,0]);starts.append(w[c,:,1]);final.append(w[d,:,1])
    duration=np.array(length)[:,None]
    s,f,prior,x=map(np.array,[starts,final,l,X])
    growth=(h(f)-h(s))/duration
    yhat=np.zeros_like(growth)
    for arm in range(2):
        predictors=np.column_stack([np.ones(len(x)),prior[:,arm]/100,(s[:,0]-s[:,1])/100])
        if drift:predictors=predictors[:,:1]
        for i in range(len(x)):
            # Normal equations on the complement in centred coordinates.
            z=np.delete(predictors,i,axis=0); v=np.delete(growth[:,arm],i)
            center=z.mean(axis=0);center[0]=0.
            xc=z-center
            yhat[i,arm]=(predictors[i]-center)@np.linalg.solve(xc.T@xc,xc.T@v)
    predicted=invert(h(s)+duration*yhat)
    residual=10*(f-predicted)/duration
    directions=np.column_stack([residual,residual[:,0]-residual[:,1]])
    return x,directions,slope(x,directions)
def inference(cases):
    x,y,point=refit(cases)
    n=len(x)
    omitted=np.array([refit({k:v for k,v in cases.items() if k!=country})[2]for country in cases])
    se=omitted.std(axis=0,ddof=0)*sqrt(n-1)
    p=2*t.sf(abs(point/se),n-1)
    crit=t.isf(.025,n-1)
    return dict(beta=point,se=se,p=p,lo=point-crit*se,hi=point+crit*se,
                n=n,positive=int((x>1e-9).sum()),above=int(((x>1e-9)&(y[:,0]>0)).sum()),
                minx=x.min(),maxx=x.max(),minb=omitted.min(axis=0),maxb=omitted.max(axis=0))

def roster_windows():
    waves=defaultdict(dict)
    src=published('surveys.csv','565925c2e7f7ae2e1502b11d23bf34d480dcbbe7ebbe6c77760c5d4e310517f6')
    for r in src:
        waves[r['iso3'],r['age'],r['survey']][r['metric']]=r
    series=defaultdict(dict)
    for (iso,age,d),pieces in waves.items():
        for a,b in (('primary','secondary'),('secondary','higher')):
            k=b+'_given_'+a
            if any(j not in pieces for j in (a,b,k)):continue
            for col in ('top','bottom'):
                close(float(pieces[a][col])*float(pieces[k][col])/100,float(pieces[b][col]))
            series[iso,age,a+'_'+b][d]=pieces[a],pieces[k]
    windows={}
    for name,seq in series.items():
        years=sorted(seq)
        y=lambda label:int(label[:4])
        n=len(years)
        if n<3:continue
        j=min(years[1:-1],key=lambda year:(abs(2*y(year)-y(years[0])-y(years[-1])),y(year)))
        sets=[('main',years[0],j,j,years[-1])]
        sets.extend(('consecutive',a,b,b,c) for a,b,c in zip(years,years[1:],years[2:]))
        sets.extend(('disjoint',a,b,c,d) for a,b,c,d in zip(years,years[1:],years[2:],years[3:]))
        for tag,a,b,c,d in sets:
            times=sorted(set((a,b,c,d)))
            vals=lambda m:np.array([[float(seq[tim][m][col])for col in ('top','bottom')]for tim in times])
            p,q=vals(0),vals(1)
            k=catch(p[0],p[1]);k2=catch(p[-2],p[-1])
            first,last=y(b)-y(a),y(d)-y(c)
            B=np.zeros(len(times));C=B.copy()
            B[:2]=[-10/first,10/first];C[-2:]=[-10/last,10/last]
            rates=q/100
            logit=np.log(rates/(1-rates))
            old=B@q; new=C@q
            old_log=B@logit; new_log=C@logit
            delta=lambda z:z[0]-z[1]
            raw=new[0]>0 and delta(new)>0 and new[0]>old[0]
            strict=raw and delta(new_log)>0 and new_log[0]>old_log[0]
            results=dict(k=k,x=k/first,k_later=k2,r_before=old[0],poor_before=old[1],
               r_after=new[0],poor_after=new[1],gap_after=delta(new),accel=new[0]-old[0],
               odds_before=delta(old_log),odds_after=delta(new_log),odds_accel=new_log[0]-old_log[0],
               raw_pattern=raw,strict_pattern=strict)
            V=np.zeros((2*len(times),2*len(times)))
            for i,tim in enumerate(times):
                r=seq[tim][1]
                st,sb,sg=(float(r[key])for key in ('se_top','se_bottom','se'))
                v=(st**2+sb**2-sg**2)/2
                V[2*i:2*i+2,2*i:2*i+2]=[[st**2,v],[v,sb**2]]
            assert np.linalg.eigvalsh(V).min()>=-1e-8
            deriv=1/(q*(1-rates))
            sums={}; derivatives={}
            for metric,w,mult,transform in [('r_after',C,[1,0],1),('gap_after',C,[1,-1],1),
                    ('accel',C-B,[1,0],1),('odds_after',C,[1,-1],deriv),('odds_accel',C-B,[1,0],deriv),
                    ('r_before',B,[1,0],1), ('poor_before',B,[0,1],1), ('gap_before',B,[1,-1],1),
                    ('odds_before',B,[1,-1],deriv), ('poor_after',C,[0,1],1)]:
                derivatives[metric]=np.outer(w,mult)*transform
            strength=logit[-2,0]+logit[-1,1]-logit[-2,1]
            pred=100/(1+exp(-strength))
            rate=10/last
            dp=np.zeros_like(q)
            dp[-2]=[1,-1];dp[-1,1]=1
            dp=dp*deriv*pred*(1-pred/100)
            de=-rate*dp;de[-1,0]+=rate
            derivatives.update(benchmark_rich=dp,excess_rich=de)
            results.update(benchmark_rich=pred,excess_rich=rate*(q[-1,0]-pred),gap_before=delta(old))
            for j,label in enumerate(['headroom_rich','headroom_poor']):
                numer,denom=q[-1,j]-q[-2,j],100-q[-2,j]
                grad=np.zeros_like(q)
                grad[-1,j]=rate/denom
                grad[-2,j]=rate*(numer-denom)/denom**2
                derivatives[label]=grad
                results[label]=new[j]/denom
            results['headroom_diff']=results['headroom_rich']-results['headroom_poor']
            derivatives['headroom_diff']=derivatives['headroom_rich']-derivatives['headroom_poor']
            for metric,dv in derivatives.items():
                grad=dv.ravel()
                df=min(int(seq[tim][1]['df']) for tim,drow in zip(times,dv)if np.any(abs(drow)>1.e-12))
                sums[metric]=sqrt(grad@V@grad),df
            for start,end,names in [(a,b,['k_lo','k_hi']),(c,d,['k_later_lo','k_later_hi'])]:
                u,v=seq[start][0],seq[end][0]
                crit=t.isf(.025/3,min(int(u['df']),int(v['df'])))
                loc=np.array([float(u['gap']), float(v['bottom'])-float(u['bottom']),float(u['gap'])-float(v['gap'])])
                sd=np.array([float(u['se']),np.hypot(float(u['se_bottom']),float(v['se_bottom'])),np.hypot(float(u['se']),float(v['se']))])
                for bound,kdir in zip(names,[-1,1]):
                    results[bound]=max(0.,min(loc+kdir*crit*sd))
            windows[name+(tag,a,b,c,d)]=(results,sums)
    return windows

def check_tables():
    rows={(r['route'],r['iso3']):r for r in get(ROOT/'cases.csv')}
    summaries={(s['route'],s['contrast']):s for s in get(ROOT/'summary.csv')}
    diag={(s['route'],s['check']):s for s in get(ROOT/'sensitivity.csv')}
    columns=['rich','poor','difference']
    checked=set(); probs=[];adj=[]
    for route,full in available().items():
        c=selected(full);iso=sorted(c)
        x,y,point=refit(c)
        inf=inference(c)
        support=inf['n']>=12 and inf['positive']>=4 and len(set(x.round(8)))>=4
        for i,name in enumerate(iso):
            r=rows[route,name]; dates,rates=c[name]
            checked.add((route,name))
            assert dates==tuple(int(r[k])for k in ('A','B','C'))
            assert r['S']==r['B']
            for p,tim in enumerate('ABC'):
                for j,g in enumerate('rp'):
                    for k,stem in enumerate('ly'):close(rates[p,j,k],float(r[stem+g+tim]))
            close(x[i],float(r['x']))
            for j,col in enumerate(columns):
                close(y[i,j],float(r[col]))
        for j,col in enumerate(columns):
            r=summaries[route,col]
            for k in ['n','positive']:close(inf[k],float(r[k]))
            assert support==(r['adequate']=='True')
            close(point[j],float(r['beta']))
            close(inf['minb'][j],float(r['jack_min']));close(inf['maxb'][j],float(r['jack_max']))
            if support:
                for stat in ('se','lo','hi'):close(inf[stat][j],float(r[stat]))
            else:assert r['se']==r['lo']==r['hi']==''
            if col!='poor':
                if support:close(inf['p'][j],float(r['p']))
                else:assert not r['p']
                probs.append(inf['p'][j] if support else 1.);adj.append(float(r['holm']))
        def confirm(label,sl):
            for j,col in enumerate(columns):
                value=diag[route,label][col]
                if np.isnan(sl[j]):assert not value
                else:close(sl[j],float(value))
        confirm('reverse',refit(c,reverse=True)[2])
        confirm('drift',refit(c,drift=True)[2])
        annual=[]; raw=[]; without=[]; unscaled=[]; raw_y=[]
        for name in iso:
            (a,b,d),w=c[name];gain=(w[1,:,0]-w[0,:,0])/(b-a)
            annual.append(gain[1]);raw.append(gain[1]-gain[0])
            without.append(0 if gain[0]<0 else catch(w[0,:,0],w[1,:,0])/(b-a))
            unscaled.append(catch(w[0,:,0],w[1,:,0])/10)
            raw_y.append((d-b)/10)
        confirm('x_poor',slope(np.array(annual),y))
        confirm('x_signed',slope(np.array(raw),y))
        confirm('x_no_loss',slope(np.array(without),y))
        confirm('unannualized',slope(np.array(unscaled),y*np.array(raw_y)[:,None]))
        sub={i:c[i] for i in iso if len(full[i])>=4}
        for tag in ('separated','matched_shared'):
            xs=[];starts=[];ends=[];spans=[]
            for i in sorted(sub):
                dates=sub[i][0]
                a,b,d=dates
                if tag=='separated':
                    eligible=sorted(full[i]);b,s=eligible[1],eligible[-2]
                    assert a<b<s<d
                else:s=b
                z=full[i]
                xs.append(catch(z[a][:,0],z[b][:,0])/(b-a))
                starts.append(z[s][:,1]);ends.append(z[d][:,1]);spans.append(d-s)
            start,end,span=np.array(starts),np.array(ends),np.array(spans)[:,None]
            logchg=(h(end)-h(start))/span
            ref=invert(h(start)+span*(logchg.sum(axis=0)-logchg)/(len(sub)-1))
            for method,base in [('zero',start),('drift',ref)]:
                v=10*(end-base)/span
                if len(set(xs))>1:confirm(tag+'_'+method,slope(np.array(xs),np.column_stack([v,v[:,0]-v[:,1]])))
    assert checked==set(rows) and len(probs)==8
    idx=np.argsort(probs)
    expected=np.minimum(1,np.maximum.accumulate(np.array(probs)[idx]*np.arange(8,0,-1)))
    np.testing.assert_allclose(expected,np.array(adj)[idx],rtol=0,atol=1e-8)
    print('Verified',len(rows),'country comparisons, jackknife, eight-test correction and timing diagnostics.')

def perturb_endpoints():
    # The score may use its own final survey. The model prediction must not.
    sys.path.insert(0,str(ROOT))
    import pandas as pd
    from competition import benchmark
    frames=[pd.read_csv(ROOT/'cases.csv')]
    secondary=pd.read_csv(ROOT/'other_cases.csv')
    frames.append(secondary[(secondary.model=='main')&secondary.arm.isin(['reverse','rolling'])])
    n=0
    for f in frames:
        for _,v in f.groupby(['route','arm']):
            group=v.reset_index(drop=True)
            for column in ('r','p'):
                key='y'+column+'C'
                base=benchmark(group,column,'main').predicted
                for iso in group.iso3.unique():
                    flag=group.iso3==iso
                    test=group.copy()
                    test.loc[flag,key]=0. if (group.loc[flag,key].mean()>50) else 100.
                    after=benchmark(test,column,'main').predicted
                    np.testing.assert_allclose(base[flag],after[flag],rtol=0,atol=1e-8)
                    n+=flag.sum()
    print('Verified',n,'predictions unchanged when replacing the held-out country’s endpoint outcomes.')

def check_rosters():
    expected=roster_windows()
    rowkey=lambda r:tuple(r[k] for k in ('iso3','age','route','window','a','b','c','d'))
    timing=get(ROOT/'rosters/timing.csv')
    assert len(expected)==len(timing) and set(expected)==set(map(rowkey,timing))
    for row in timing:
        key=rowkey(row)
        for name,value in expected[key][0].items(): close(float(row[name]),value)
    fam=5*sum(r['window']=='main'for r in timing)
    checks=get(ROOT/'rosters/precision.csv')
    assert len(checks)==len(expected)*15
    assert len(set((rowkey(row),row['term']) for row in checks))==len(checks)
    for r in checks:
        k=rowkey(r);term=r['term']
        y=expected[k][0][term];se,df=expected[k][1][term]
        close(y,float(r['estimate']))
        close(se,float(r['se']))
        close(df,float(r['df']))
        bound=t.isf(.025,df)*se
        close(float(r['lo']),y-bound);close(float(r['hi']),y+bound)
        if r['window']=='main' and term in ('r_after','gap_after','accel','odds_after','odds_accel'):
            bound=t.isf(.025/fam,df)*se
            close(float(r['sim_lo']),y-bound);close(float(r['sim_hi']),y+bound)
        else:assert r['sim_lo']==r['sim_hi']==''
    print('Verified',len(timing),'roster windows,',len(checks),'intervals and',fam,'familywise intervals.')

if __name__=='__main__':
    check_rosters()
    check_tables()
    perturb_endpoints()
