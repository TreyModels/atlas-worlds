"""DHS timing comparisons from safe published survey aggregates only."""
from pathlib import Path
import argparse
import hashlib
from itertools import product
import numpy as np
import pandas as pd
from scipy.stats import t
from scipy.linalg import block_diag

HERE=Path(__file__).resolve().parent
ROUTES=['primary_secondary','secondary_higher']
AGES=['25-34','30-39']
TESTS=['r_after','gap_after','accel','odds_after','odds_accel']
LOGIT=lambda v:np.log(v/(100-v))
EXPIT=lambda z:100/(1+np.exp(-z))


def exposure(a,b):
    initial=a.p_gap
    poorer=b.p_bottom-a.p_bottom
    richer=b.p_top-a.p_top
    closed=initial-b.p_gap
    assert abs(closed-(poorer-richer))<3e-8
    x=np.array([initial,poorer,closed])
    k=lambda v:max(0,min(v))
    se=np.array([a.p_se,np.hypot(a.p_se_bottom,b.p_se_bottom),np.hypot(a.p_se,b.p_se)])
    error=t.ppf(1-.025/3,min(a.df,b.df))*se
    return dict(k=k(x),k_lo=k(x-error),k_hi=k(x+error),initial_gap=initial,
                poor_gain=poorer,rich_gain=richer,gap_closed=closed,
                closure_from_rich_loss=max(0,min(initial,closed))-k(x),x=k(x)/(b.year-a.year))


def rates(positions,prior_years,later_years,q):
    a,b,c,d=q.reshape(-1,2)[positions]
    before=10/prior_years
    after=10/later_years
    u=(b-a)*before
    v=(d-c)*after
    m=(LOGIT(b)-LOGIT(a))*before
    n=(LOGIT(d)-LOGIT(c))*after
    predicted=EXPIT(LOGIT(c[0])+LOGIT(d[1])-LOGIT(c[1]))
    hz=v/(100-c)
    return dict(r_before=u[0],poor_before=u[1],gap_before=u[0]-u[1],
                r_after=v[0],poor_after=v[1],gap_after=v[0]-v[1],accel=v[0]-u[0],
                odds_before=m[0]-m[1],odds_after=n[0]-n[1],odds_accel=n[0]-m[0],
                benchmark_rich=predicted,excess_rich=after*(d[0]-predicted),
                headroom_rich=hz[0],headroom_poor=hz[1],headroom_diff=hz[0]-hz[1])


def variance(r):
    a,b=r.q_se_top**2,r.q_se_bottom**2
    cross=(a+b-r.q_se**2)/2
    v=np.array([[a,cross],[cross,b]])
    assert np.linalg.eigvalsh(v).min()>-1e-9
    return v


def contrast(meta,rows,nfamily):
    a,b,c,d=rows
    assert a.year<b.year<=c.year<d.year
    unique=sorted({r.year:r for r in rows}.values(),key=lambda r:r.year)
    pos=[next(i for i,u in enumerate(unique) if u.year==r.year) for r in rows]
    q=np.array([[r.q_top,r.q_bottom] for r in unique]).ravel()
    assert (q>0).all() and (q<100).all()
    cov=block_diag(*(variance(r) for r in unique))
    early,late=b.year-a.year,d.year-c.year
    compute=lambda x:rates(pos,early,late,x)
    v=compute(q)
    def asarray(x):return np.array(list(compute(x).values()))
    g=np.array([asarray(q+1e-18j*z).imag/1e-18 for z in np.eye(len(q))]).T
    h=np.array([(asarray(q+1e-5*z)-asarray(q-1e-5*z))/2e-5 for z in np.eye(len(q))]).T
    assert np.allclose(g,h,atol=1e-6,rtol=1e-6)
    se=np.sqrt(np.diag(g@cov@g.T))
    out=dict(meta,a=a.survey,b=b.survey,c=c.survey,d=d.survey)
    prec=[]
    for name,val,err,grad in zip(v,v.values(),se,g):
        df=min(r.df for r,derivative in zip(unique,grad.reshape(-1,2)) if np.any(abs(derivative)>1e-12))
        margin=t.ppf(.975,df)*err
        extra={}
        if out['window']=='main' and name in TESTS:
            m=t.ppf(1-.025/nfamily,df)*err
            extra.update(sim_lo=val-m,sim_hi=val+m)
        prec.append(dict(out,term=name,estimate=val,se=err,df=df,lo=val-margin,hi=val+margin,**extra))
    ab=exposure(a,b)
    cd=exposure(c,d)
    raw=(v['r_after']>0 and v['gap_after']>0 and v['accel']>0)
    strict=raw and v['odds_after']>0 and v['odds_accel']>0
    assert np.sign(v['odds_after'])==np.sign(v['excess_rich'])
    return dict(out,years_before=early,years_after=late,**ab,**v,
                raw_pattern=int(raw),strict_pattern=int(strict),catch_up=int(ab['k']>0),
                k_later=cd['k'],x_later=cd['x'],k_later_lo=cd['k_lo'],k_later_hi=cd['k_hi'],
                earlier_rich_outpaced=int(v['odds_before']>0),later_catch_up=int(cd['k']>0)),prec


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=HERE)
    args=parser.parse_args()
    assert hashlib.sha256((HERE/'protocol.md').read_bytes()).hexdigest()==(HERE/'protocol.sha256').read_text().split()[0]
    data=pd.read_csv(HERE/'inputs.csv',dtype={'survey':str})
    coverage=[];jobs=[]
    for iso,age,route in product(sorted(data.iso3.unique()),AGES,ROUTES):
        group=data.query('iso3==@iso & age==@age & route==@route').sort_values('year')
        assert group.year.is_unique
        rows=list(group.itertuples(index=False))
        key=dict(iso3=iso,age=age,route=route)
        coverage.append(dict(key,n=len(rows),eligible=' | '.join(row.survey for row in rows),
                             triples=max(0,len(rows)-2),disjoint=max(0,len(rows)-3)))
        if len(rows)<3:continue
        a,d=rows[0],rows[-1]
        b=min(rows[1:-1],key=lambda x:(abs(2*x.year-a.year-d.year),x.year))
        jobs.append((dict(key,window='main'),[a,b,b,d]))
        for a,b,d in zip(rows,rows[1:],rows[2:]):
            jobs.append((dict(key,window='consecutive'),[a,b,b,d]))
        for a,b,c,d in zip(rows,rows[1:],rows[2:],rows[3:]):
            jobs.append((dict(key,window='disjoint'),[a,b,c,d]))
    nfamily=len(TESTS)*sum(m['window']=='main' for m,_ in jobs)
    summaries=[];precision=[]
    for m,rows in jobs:
        result,p=contrast(m,rows,nfamily)
        summaries.append(result)
        precision.extend(p)
    args.out.mkdir(parents=True,exist_ok=True)
    for name,x in [('coverage',coverage),('timing',summaries),('precision',precision)]:
        pd.DataFrame(x).to_csv(args.out/(name+'.csv'),index=False,float_format='%.12g')
    print(len(coverage),'country/age/routes,',len(jobs),'windows,',nfamily,'simultaneous contrasts.')


if __name__=='__main__':main()
