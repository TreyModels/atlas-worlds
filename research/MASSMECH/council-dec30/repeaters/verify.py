"""Independent decimal calculations on the public aggregate rows, plus optional replay."""
from prepare import D,check,PLAN,prepare
from decimal import Decimal as Q
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
import math,csv,gzip,argparse,tempfile
import numpy as np

def read(name):
    with (D/'results'/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def near(v,w):
    assert math.isclose(float(v),float(w),rel_tol=1e-11,abs_tol=1e-10),(v,w)
def valid(r,k,estimate=False):
    x=r[k];m=r[k+'_m'];q=r[k+'_q']
    if not x or (m and not (m=='NIL' and Q(x)==0)):return None
    if q and not (estimate and q in {'NAT_EST','UIS_EST'}):return None
    return Q(x)
def complete(years):
    for var in ['duration','entry']:
        vals={valid(y,var) for y in years}
        if len(vals)>1 or None in vals or min(vals)<=0:return False
    return True
def test_pair(a,b,estimate):
    for year in (a,b):
        r=valid(year,'R',estimate);t=valid(year,'T',estimate);p=valid(year,'A',estimate)
        if None in [r,t,p] or min(t,p)<=0 or not 0<=r<=t:return False
    return True
def label(v):return 'rise' if v>=3 else 'fall' if v<=-3 else 'pause'
def sign(v):return 'increase' if v>0 else 'decrease' if v<0 else 'unchanged'
def verify():
    check(D/'PLAN.md',PLAN)
    if (D/'SHA256SUMS').exists():
        for line in (D/'SHA256SUMS').read_text().splitlines():
            h,p=line.split('  ',1);check(D/p,h)
    with gzip.open(D/'primary.csv.gz','rt') as f:
        rows=defaultdict(dict)
        for v in csv.DictReader(f):rows[v['code']][int(v['year'])]=v
    assert len(rows)==217 and all(len(series)==27 for series in rows.values())
    def indexed(name):
        a=read(name);out={(v['code'],int(v['origin'])):v for v in a}
        assert len(out)==len(a)
        return out
    wide=indexed('periods');index=indexed('eligibility')
    assert len(index)==217*20
    answer={}
    for c,series in sorted(rows.items()):
        for t in range(2002,2022):
            key=(c,t);subset=[series[j] for j in range(t,t+4)]
            a,b=subset[0],subset[-1]
            strict=complete(subset) and test_pair(a,b,False)
            extended=complete(subset) and test_pair(a,b,True)
            assert int(index[key]['eligible'])==strict
            assert int(index[key]['with_estimates'])==extended==(key in wide)
            if not extended: continue
            z=wide[key]
            t0,r0,p0=[Q(a[f]) for f in ['T','R','A']]
            t1,r1,p1=[Q(b[f]) for f in ['T','R','A']]
            u0=t0-r0;u1=t1-r1
            dt=t1-t0;dr=r1-r0;du=u1-u0
            assert dt==du+dr and dt==Q(z['dT']) and dr==Q(z['dR']) and du==Q(z['dN'])
            assert Q(z['N0'])==u0 and Q(z['N3'])==u1 and sign(dt)==z['roll']
            # Compute both paths explicitly. First change pupils, then change population, and vice versa.
            def path(y0,y1):
                return 100*(y1/p1-y0/p0),50*((y1/p1-y0/p1)+(y1/p0-y0/p0)),50*((y1/p1-y1/p0)+(y0/p1-y0/p0))
            R,rc,ra=path(r0,r1);N,nc,na=path(u0,u1);T,tc,ta=path(t0,t1)
            for v,f in [(T,'delta_ratio_T'),(R,'delta_ratio_R'),(N,'delta_ratio_N'),(rc,'R_count_pp'),(nc,'N_count_pp'),(ra+na,'age_pp')]:
                near(v,z[f])
            near(tc,rc+nc);near(T,rc+nc+ta);near(T,R+N)
            assert label(T)==z['ratio_state'] and sign(T)==z['ratio_sign']
            assert (T*dt<0)==int(z['opposite_sign'])
            # Derive classes from signs of non-repeater and total changes, independently of the threshold arithmetic.
            category='unchanged total' if dt==0 else 'full or more' if du*dt<=0 else 'partial' if dr*dt>0 else 'opposite or zero'
            assert category==z['component']
            s0=valid(a,'staff');s1=valid(b,'staff')
            staff=bool(s0 and s1 and min(s0,s1)>0)
            if staff:
                near(z['dStaff'],s1-s0);near(z['staff_log_growth'],100*(math.log(s1)-math.log(s0)))
            else:assert z['dStaff']==z['staff_log_growth']==''
            prior='unknown'
            if complete([series[j] for j in range(t-4,t+4)]):
                vals=[valid(series[yr],k) for yr in (t-4,t-1) for k in ('T','A')]
                if None not in vals and min(vals)>0:
                    prior=label(100*(vals[2]/vals[3]-vals[0]/vals[1]))
            assert prior==z['prior_state']
            checks={'eligible':strict,'with_estimates':True,'bounded':strict and abs(T)<=20 and t0*100<=130*p0 and t1*100<=130*p1,
                    'before2020':strict and t<2017,'below90':strict and 100*t0<90*p0,'spaced':strict and t in range(2002,2021,3)}
            assert all(bool(int(z[n]))==flag for n,flag in checks.items())
            answer[key]=dict(sets=checks,direction=sign(dt),category=category,staff=staff,prior=prior,next=label(T),sign=sign(T),region=a['region'])
    tests=read('shares');nchecked=0
    for record in read('samples'):
        name=record['sample']
        sample={key:r for key,r in answer.items() if r['sets'][name]}
        assert len(sample)==int(record['periods'])
        assert int(record['systems'])==len({c for c,t in sample})
        assert sum(row['staff'] for row in sample.values())==int(record['staff'])
        assert sum(row['prior']!='unknown' for row in sample.values())==int(record['prior'])
        for row in [r for r in tests if r['sample']==name]:
            kind=row['direction'];scope=row['scope'];event=row['category']
            selected={k:r for k,r in sample.items() if (kind=='all' or r['direction']==kind) and (scope=='all' or r['region']==scope)}
            def match(r):
                if event=='different signs':return r['direction']!=r['sign']
                if event=='strictly opposite signs':return {r['direction'],r['sign']}=={'increase','decrease'}
                return r['direction' if kind=='all' else 'category']==event
            flags=defaultdict(list)
            for (c,t),v in selected.items():flags[c].append(int(match(v)))
            rates=[100*mean(flags[c]) for c in sorted(flags)]
            assert int(row['systems'])==len(flags) and int(row['periods'])==len(selected)
            assert int(row['events'])==sum(sum(u) for u in flags.values())
            assert int(row['event_systems'])==sum(any(u) for u in flags.values())
            if rates:near(row['equal_system_pct'],mean(rates))
            if len(rates)<12:assert row['low']==row['high']==''
            elif kind in ['increase','decrease'] and event=='full or more':
                draws=np.random.default_rng(301230).choice(rates,(10000,len(rates)),replace=True).mean(axis=1)
                near(row['low'],np.percentile(draws,2.5));near(row['high'],np.percentile(draws,97.5));nchecked+=1
        for row in [r for r in read('transitions') if r['sample']==name]:
            prior=[q for q in sample.values() if q['prior']==row['direction']]
            assert len(prior)==int(row['periods']) and sum(q['next']==row['category'] for q in prior)==int(row['events'])
        for row in [r for r in read('signs') if r['sample']==name]:
            assert int(row['periods'])==sum(q['direction']==row['roll'] and q['sign']==row['ratio_sign'] for q in sample.values())
    print('Verified',len(index),'eligibility records,',len(answer),'period identities,',len(tests),'proportions and',nchecked,'intervals.')
def replay(archive,panel):
    from run import run
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        root=Path(tmp)
        if archive:
            prepare(archive,panel,root/'primary.csv.gz')
            assert (root/'primary.csv.gz').read_bytes()==(D/'primary.csv.gz').read_bytes()
            print('Extract matches.')
        run(root/'results')
        names=sorted(f.name for f in (root/'results').glob('*.csv'))
        assert names==sorted(f.name for f in (D/'results').glob('*.csv'))
        for name in names:assert (D/'results'/name).read_bytes()==(root/'results'/name).read_bytes(),name
        print('Byte-identical replay of',len(names),'tables.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--replay',action='store_true')
    p.add_argument('--archive',type=Path);p.add_argument('--panel',type=Path)
    args=p.parse_args()
    if bool(args.archive)!=bool(args.panel):p.error('--archive and --panel must be specified together')
    verify()
    if args.replay or args.archive:replay(args.archive,args.panel)
