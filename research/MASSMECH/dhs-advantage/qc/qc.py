"""Independent reconstruction using published group-level estimates only."""
from pathlib import Path
from itertools import product
from math import comb, log, exp
from fractions import Fraction
from collections import defaultdict
from statistics import NormalDist, median
import sys, hashlib, csv
import numpy as np
from scipy.stats import t

ROOT=Path(__file__).resolve().parents[1]
PRIOR=Path(sys.argv[1]).expanduser() if len(sys.argv)>1 else ROOT.parent
FILES={
    'dhs-wealth-transitions/surveys.csv':'565925c2e7f7ae2e1502b11d23bf34d480dcbbe7ebbe6c77760c5d4e310517f6',
    'dhs-wealth-transitions/endpoints.csv':'6d0d0b67b539422caf58914ce68b5d200c8800553905c802ffe2860524315e66',
    'dhs-saturation/inputs.csv':'cefb23ceb3a2211b656ca9d5d83f2c20e7f2fa65c3c0dd87f417aa111df571b2'}
def data(path):
    with path.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))
def old(path):
    src=PRIOR/path
    assert hashlib.sha256(src.read_bytes()).hexdigest()==FILES[path],path
    return data(src)
def close(x,y,tol=2e-6):
    np.testing.assert_allclose(x,y,atol=tol,rtol=0)
def holm(values):
    order=np.argsort(values)
    n=len(values)
    restored=np.empty(n)
    restored[order]=np.clip(np.maximum.accumulate(np.asarray(values)[order]*np.arange(n,0,-1)),0,1)
    return restored

def roster_cases():
    # Annual public table. Derive conditional q from the two cumulative shares.
    # A suppressed conditional result is never reconstructed.
    raw={(r['iso3'],r['age'],int(r['year']),r['metric']):r for r in old('dhs-wealth-transitions/surveys.csv')}
    dates={}
    for r in old('dhs-wealth-transitions/endpoints.csv'):
        if r['analysis']!='endpoints':continue
        iso,age,pair=r['iso3'],r['age'],r['pair']
        start,end=int(r['lower_first']),int(r['lower_last'])
        assert start==int(r['upper_first']) and end==int(r['upper_last'])
        dates['main',iso,age,pair]=start,end
        if iso=='IDN':dates['IDN_2007',iso,age,pair]=2007,end
    results={}
    for key,(start,end) in dates.items():
        _,iso,age,pair=key
        p,y=pair.split('_');q=y+'_given_'+p
        if any((iso,age,d,m) not in raw for m,d in product([p,q,y],[start,end])):continue
        vals=[]
        for date,g in product([start,end],['top','bottom']):
            earlier=float(raw[iso,age,date,p][g])/100
            conditional=float(raw[iso,age,date,q][g])/100
            nxt=float(raw[iso,age,date,y][g])/100
            close(earlier*conditional,nxt,3e-10)
            vals.extend([earlier,nxt/earlier])
        results[key]=(start,end,np.array(vals))
    return results,raw

def decompose(z):
    # z order is (p_top,q_top,p_bottom,q_bottom) at the two dates in order.
    p,q=z.reshape(2,2,2).transpose(2,0,1)
    y=p*q
    def delta(x):return x[1]-x[0]
    def gap(x):return x[...,0]-x[...,1]
    def avg(x):return (x[...,0]+x[...,1])/2
    ret=dict(earlier_gap=gap(delta(p)),conditional_gap=gap(delta(q)),next_gap=gap(delta(y)))
    ret.update(earlier_first=gap(delta(p)*q[0]),earlier_last=gap(delta(p)*q[1]),
               conditional_first=gap(p[0]*delta(q)),conditional_last=gap(p[1]*delta(q)))
    ret['earlier']=(ret['earlier_first']+ret['earlier_last'])/2
    ret['conditional']=(ret['conditional_first']+ret['conditional_last'])/2
    # Cross-group split of each component. Group means are simple midpoints.
    ret['earlier_mean_term']=avg(delta(p))*gap((q[1]+q[0])/2)
    ret['conditional_mean_term']=avg(delta(q))*gap((p[1]+p[0])/2)
    ret['earlier_gap_term']=ret['earlier']-ret['earlier_mean_term']
    ret['conditional_gap_term']=ret['conditional']-ret['conditional_mean_term']
    return {k:100*v for k,v in ret.items()}

def identities(parts):
    close(parts['earlier_first']+parts['conditional_last'],parts['next_gap'],1e-10)
    close(parts['earlier_last']+parts['conditional_first'],parts['next_gap'],1e-10)
    close(parts['earlier']+parts['conditional'],parts['next_gap'],1e-10)
    close(sum(x for k,x in parts.items() if k.endswith('_term')),parts['next_gap'],1e-10)

ROST=ROOT/'rosters'
def from_cov(s,prior):
    m=np.zeros((4,4))
    for i in range(4):
        for j in range(i,4): m[j,i]=m[i,j]=float(s['cov_'+str(i)+str(j)])
    assert np.min(np.linalg.eigvalsh(m))>=-1e-14
    v=np.array([float(s[k])for k in ['p_top','q_top','p_bottom','q_bottom']])
    p,q,r,w=v
    a,b=s['pair'].split('_'); c=b+'_given_'+a
    for metric,g in [(a,[1,0,-1,0]),(b,[q,p,-w,-r]),(c,[0,1,0,-1])]:
        key=s['iso3'],s['age'],int(s['survey'][:4]),metric
        oldgap=prior[key]
        close(float(oldgap['se']),100*np.sqrt(np.array(g)@m@g))
        assert int(oldgap['df'])==int(s['df'])
    return v,m,int(s['df'])

def check_rosters():
    estimates,raw=roster_cases()
    waves={(s['iso3'],s['age'],s['pair'],int(s['survey'][:4])):from_cov(s,raw) for s in data(ROST/'covariance.csv')}
    final={};orders={};swaps=0
    for key,(start,end,y) in estimates.items():
        spec,iso,age,pair=key
        u,s0,df0=waves[iso,age,pair,start]
        v,s1,df1=waves[iso,age,pair,end]
        x=np.r_[u,v]
        close(x,y,3e-8)
        cov=np.zeros((8,8));cov[:4,:4]=s0;cov[4:,4:]=s1
        terms=decompose(x); identities(terms)
        # Each term is affine in each single coordinate, holding all others
        # fixed. The difference between setting one coordinate to 1 and to 0
        # gives its exact derivative. These are basis evaluations, not fitted
        # populations or candidate interventions.
        grads=[]
        for i in range(len(x)):
            z=x.copy();z[i]=0
            zero=decompose(z);z[i]=1
            one=decompose(z)
            grads.append({k:one[k]-zero[k] for k in one})
        df=min(df0,df1)
        for part in ('earlier','conditional'):
            swaps+=int(terms[part+'_first']*terms[part+'_last']<0)
        for name,point in terms.items():
            if name.endswith(('_first','_last')):
                orders[key,name]=point
                continue
            g=np.array([h[name] for h in grads])
            se=np.sqrt(g@cov@g)
            final[key,name]=(point,se,df)
    assert len(final)==9*len(estimates)
    out=data(ROST/'changes.csv')+data(ROST/'components.csv')
    assert len(out)==len(final)
    rowkey=lambda r:(r['spec'],r['iso3'],r['age'],r['pair'])
    assert {(rowkey(r),r['term']) for r in out}==set(final)
    stats=[final[rowkey(r),r['term']] for r in out]
    ps=[2*t.sf(abs(x/s),df)for x,s,df in stats]
    for row,(x,s,df),prob,adjusted in zip(out,stats,ps,holm(ps)):
        c1=t.isf(.025,df)*s
        c2=t.isf(.025/len(final),df)*s
        for stat,required in zip(['estimate','se','df','p','holm','lo','hi','sim_lo','sim_hi'],[x,s,df,prob,adjusted,x-c1,x+c1,x-c2,x+c2]):
            close(float(row[stat]),required)
    order_table=data(ROST/'orders.csv')
    assert len(order_table)==len(estimates)
    for row in order_table:
        for name in ('earlier_first','earlier_last','conditional_first','conditional_last'):
            close(float(row[name]),orders[rowkey(row),name])
    print('Confirmed',len(estimates),'contrasts and',len(final),'estimates with covariance, intervals and Holm adjustment.')
    print('Order-dependent sign changes',swaps,'of',2*len(estimates),'two-part estimates.')

K=['primary','secondary','higher']
def signed(a,b=0,tol=1.e-9):
    if abs(a-b)<tol:return 0
    return 1 if a>b else -1

def wave(a,b,c,d):
    # Use a,b for initial top and bottom and c,d for later top and bottom.
    # Exact rational cross-products handle all rounded public zeros.
    a,b,c,d=[Fraction(str(x))/100 for x in (a,b,c,d)]
    z0=a*(1-b); w0=b*(1-a)
    z1=c*(1-d); w1=d*(1-c)
    lhs=z1*w0; rhs=w1*z0
    gap=100*float((c-d)-(a-b))
    if min(lhs,rhs)==0:
        return dict(interior=False,pp=gap,dir=None if lhs==rhs else (1 if lhs>rhs else -1))
    change=log(float(lhs/rhs))
    probit=NormalDist().inv_cdf
    score=lambda u:log(float(u)) if u>0 else float('nan')
    rate=score((c*b)/(a*d))
    inv=score(((1-d)*(1-a))/((1-c)*(1-b)))
    close(change,rate+inv,1e-11)
    return dict(interior=True,pp=gap,dir=signed(change),d=change,
                initial=score(z0/w0),final=score(z1/w1),
                probit=(probit(float(c))-probit(float(d)))-(probit(float(a))-probit(float(b))),
                rates=rate,nonattain=inv)
def groupwise():
    counts={}
    prior=old('dhs-saturation/inputs.csv')
    for r in prior:
        x=[r[k]for k in ('top0','bottom0','top1','bottom1')]
        tr=wave(*x)
        tr['smoothed']=wave(*[.1+.998*float(q)for q in x])['d']
        tr['extreme']=wave(*[r[t] for t in ['q5_0','q1_0','q5_1','q1_1']])
        tr.update(start=int(r['start']),end=int(r['end']),base=x)
        counts[r['iso3'],r['stage']]=tr
    assert len(counts)==99
    return counts
def sign_test(values):
    n=sum(signed(x)!=0 for x in values)
    pos=sum(signed(x)==1 for x in values)
    k=min(pos,n-pos)
    return min(1.,2*sum(comb(n,j)for j in range(k+1))/2**n)
def second_waves(cases):
    path=PRIOR/'dhs-wealth-transitions/wide/cells.csv'
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='df6a56115f2353f224ac163d85d8045d361deff62318a5cb882009b6cfb487d8'
    byiso=defaultdict(lambda:defaultdict(dict))
    for r in data(path):
        c,k=r['iso3'],r['metric']
        if (c,k) not in cases or not r['minimum_count'] or float(r['minimum_count'])<50:continue
        byiso[c][int(r['year'])][k]=r
    matches={}
    for c,w in byiso.items():
        dates=sorted([date for date in w if set(w[date])==set(K)])
        expd=cases[c,'primary']
        assert (dates[0],dates[-1])==(expd['start'],expd['end'])
        if len(dates)<3:continue
        for k in K:
            rz=w[dates[1]][k];rz2=w[dates[-1]][k]
            q=wave(rz['top'],rz['bottom'],rz2['top'],rz2['bottom'])
            q.update(start=dates[1],end=dates[-1])
            matches[c,k]=q
    return matches

def check_wide():
    tr=groupwise()
    fresh=data(ROOT/'changes.csv')
    assert len(fresh)==99 and {(r['iso3'],r['stage']) for r in fresh}==set(tr)
    for row in fresh:
        r=tr[row['iso3'],row['stage']]
        close(float(row['absolute_pp']),r['pp'])
        close(float(row['prior_transform']),r['smoothed'])
        assert signed(float(row['actual_minus_model_pp']))==signed(r['smoothed'])
        if r['extreme']['interior']:close(float(row['q5_q1']),r['extreme']['d'])
        else:assert not row['q5_q1']
        if not r['interior']:
            assert not row['d']
            close(float(row['boundary_sign']),r['dir'])
            continue
        annual=r['d']/(r['end']-r['start'])
        for col,num in [('d',r['d']),('factor',exp(r['d'])),('annual',annual),('decade',exp(10*annual)),
                        ('log_or0',r['initial']),('log_or1',r['final']),('probit',r['probit']),
                        ('d_log_attainment',r['rates']),('d_log_nonattainment_inverse',r['nonattain'])]:
            close(float(row[col]),num)
    table={r['stage']:r for r in data(ROOT/'summary.csv')}
    pvals=[]
    for k in K:
        h=[r for (_,stage),r in tr.items() if stage==k]
        vals=[r['d'] for r in h if r['interior']]
        row=table[k]
        n=len(vals);neg=sum(signed(x)<0 for x in vals);pvals.append(sign_test(vals))
        for key,num in [('n',n),('fall',neg),('median_d',median(vals)),('median_factor',exp(median(vals))),
                        ('p',pvals[-1]),('within_factor_125',sum(abs(x)<=log(1.25)for x in vals)),
                        ('fall_bound_min',neg),('fall_bound_max',neg+33-n),
                        ('boundary_fall',sum(r['dir']==-1 for r in h if not r['interior'])),
                        ('wider_fall',sum(r['pp']>0 and r['dir']==-1 for r in h if r['interior']))]:
            close(float(row[key]),num)
    close([float(table[k]['holm'])for k in K],holm(pvals),1e-9)
    later=second_waves(tr)
    rec=data(ROOT/'later_start.csv')
    assert {(r['iso3'],r['stage']) for r in rec}==set(later) and len(rec)==len(later)
    for row in rec:
        key=row['iso3'],row['stage']
        h=later[key]
        assert int(row['second'])==h['start']
        if h['interior'] and tr[key]['interior']:
            close(float(row['later_d']),h['d'])
            close(float(row['first_d']),tr[key]['d'])
            close(float(row['later_annual']),h['d']/(h['end']-h['start']))
    diagnostics=data(ROOT/'sensitivity.csv')
    for row in diagnostics:
        vals=[];annual=[];joint=0
        for (_,stage),h in tr.items():
            if stage!=row['stage']:continue
            cut=row['restriction']; metric=row['metric']
            if cut=='interior' and not h['interior']:continue
            if '_' in cut:
                prefix,lo=cut.split('_'); limits=list(map(float,h['base']))
                if prefix=='baseline':limits=limits[:2]
                if min(limits)<int(lo) or max(limits)>100-int(lo):continue
            if metric=='q5_q1':val=h['extreme'].get('d')
            else:
                name={'prior_transform':'smoothed','d_log_attainment':'rates','d_log_nonattainment_inverse':'nonattain'}.get(metric,metric)
                val=h.get(name)
            if val is None:continue
            vals.append(val);annual.append(val/(h['end']-h['start']))
            joint+=int(signed(h['pp'])>0 and signed(val)<0)
        assert int(row['n'])==len(vals)
        if vals:
            close(float(row['median_change']),median(vals))
            close(float(row['median_annual']),median(annual))
            assert int(row['fall'])==sum(signed(x)<0 for x in vals) and int(row['wider_fall'])==joint
    print('Verified 99 changes, sign probabilities and bounds,',len(rec),'later windows and',len(diagnostics),'sensitivity rows.')
    return tr

def country_draws(tr):
    # Shared resamples preserve country membership and overlapping dates.
    iso=sorted(set(i for i,k in tr))
    take=np.random.Generator(np.random.PCG64(29122028)).integers(0,len(iso),size=(20000,len(iso)))
    d={k:np.array([tr[i,k].get('d',np.nan) for i in iso]) for k in K}
    years=np.array([tr[i,'primary']['end']-tr[i,'primary']['start'] for i in iso])
    for i in iso:
        assert len({(tr[i,k]['start'],tr[i,k]['end']) for k in K})==1
    rec=data(ROOT/'bootstrap.csv')
    for row in rec:
        name,what=row['stage_or_pair'],row['metric']
        if name in K: v=d[name].copy()
        else:
            k,l=name.split('_minus_')
            v=d[k]-d[l]
        if what in ('annual','decade'):v=v/years
        if what=='decade':v=v*10
        assert int(row['n'])==int(np.isfinite(v).sum())
        samples=v[take]
        # Median by sorted order statistics, including even-size samples.
        total=np.isfinite(samples).sum(axis=1)
        assert total.min()>0
        ordered=np.sort(samples,axis=1)
        idx=np.arange(len(ordered))
        vals=(ordered[idx,total//2]+ordered[idx,(total-1)//2])/2
        if what in ('decade','factor'):vals=np.exp(vals)
        close([float(row[k])for k in ('lo','hi')],np.quantile(vals,[.025,.975]))
        batches=np.array([np.quantile(batch,[.025,.975]) for batch in np.split(vals,20)])
        close([float(row[k])for k in ('batch_mcse_lo','batch_mcse_hi')],batches.std(axis=0,ddof=1)/np.sqrt(20))
    print('Replayed',len(rec),'bootstrap summaries and Monte Carlo error checks.')

if __name__=='__main__':
    check_rosters()
    country_draws(check_wide())
