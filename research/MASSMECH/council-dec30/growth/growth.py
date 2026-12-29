"""Descriptive public accounts growth, with equal system weights and a time-order check."""
from prepare import ROOT, PANEL, PLAN_HASH, PANEL_HASH, checked, argparse, Path, pd, np
from collections import defaultdict
from functools import lru_cache

INPUT_HASH='b444869c6d0f9ad64baeb001dcd60d433c07c90ca10b70a17d7b191fc602e499'
ROUNDS=10000
SEED=3012030
EPS=1e-4  # percentage points of initial expenditure
PRICES=('wdi','implicit','weo')
SECTORS={'education':'b_educ','government':'b_total_expend'}
STAGES=('primary','lower','upper','tertiary')
MEASURES=('roll','staff','age','ratio')

def write(df,path):
    pd.DataFrame(df).to_csv(path,index=False,float_format='%.12g')

@lru_cache(maxsize=8)
def draws(n):
    return np.random.default_rng(SEED).integers(n,size=(ROUNDS,n),dtype=np.int32)

def interval(v):
    v=v[np.isfinite(v)]
    if not len(v):
        return np.nan,np.nan
    return tuple(np.quantile(v,[.025,.975]))

def describe(values,method='mean'):
    v=np.asarray(values,dtype=float)
    if not len(v): return np.nan,np.nan,np.nan
    stat=np.mean if method=='mean' else np.median
    return (stat(v),*(interval(stat(v[draws(len(v))],axis=1)) if len(v)>=12 else [np.nan,np.nan]))

def save_ci(row,key,values,method='mean'):
    row[key],row[key+'_lo'],row[key+'_hi']=describe(values,method)

def annual():
    checked(ROOT/'PLAN.md',PLAN_HASH)
    checked(ROOT/'input.csv',INPUT_HASH)
    a=pd.read_csv(ROOT/'input.csv',float_precision='round_trip').sort_values(['code','year'])
    a['stp']=a.code.eq('STP')
    a['wdi']=a.deflator_wdi
    a['weo']=a.NGDP_D
    a['implicit']=100*a.gdp_current_lcu_wdi/a.gdp_constant_lcu_wdi
    a['budget_gdp']=a.b_total_expend/a.gdp_current_lcu_wdi
    assert a.budget_gdp.gt(0).all()
    prior=a.groupby('code').shift()
    paired=a.year.sub(prior.year).eq(1)
    for field in ('budget_gdp','exchrate_wdi','wdi','implicit'):
        a[field+'_factor']=(a[field]/prior[field]).where(paired)
    a['flag']=paired & ~a.budget_gdp_factor.between(.5,2)
    a['exchange_warning']=a.exchrate_wdi_factor.notna()&~a.exchrate_wdi_factor.between(.5,2)
    a['subnational_change']=paired & (a.b_subnat_spend_educ.notna()!=prior.b_subnat_spend_educ.notna())
    for p in PRICES:
        a[p]=a[p].where(a[p].gt(0)&np.isfinite(a[p]))
    return a

def histories(a,span):
    out=[]
    rows={(r.code,r.year):r for r in a.itertuples(index=False)}
    for c in sorted(set(a.code)):
        for start in range(2009,2023-span):
            r=[rows.get((c,y)) for y in range(start,start+span+1)]
            base=dict(code=c,start=start,end=start+span,stp=c=='STP',
                      missing_years=' '.join(str(start+i) for i,x in enumerate(r) if x is None),
                      flag_years=' '.join(str(x.year) for x in r[1:] if x and x.flag))
            for p in PRICES:
                base[p+'_gap']=' '.join(str(x.year) for x in r if x and not np.isfinite(getattr(x,p)))
            out.append(base)
    return pd.DataFrame(out)

def sign(v):
    return 0 if abs(v)<EPS else int(np.sign(v))

def offset(f,r):
    s=sign(f)
    if s==0: return 'foreign_flat'
    if s*sign(r)>=0: return 'same_or_flat'
    v=s*sign(f+r)
    return {0:'full',1:'partial',-1:'more_than_full'}[v]

def periods(a,elig):
    rows={(r.code,r.year):r for r in a.itertuples(index=False)}
    records=[]
    for w in elig[~elig.stp & (elig.missing_years=='')].itertuples():
        x,y=rows[w.code,w.start],rows[w.code,w.end]
        for p in PRICES:
            if getattr(w,p+'_gap'): continue
            i,j=100/getattr(x,p),100/getattr(y,p)
            for sector,field in SECTORS.items():
                T0,T1=getattr(x,field)*i,getattr(y,field)*j
                F0,F1=getattr(x,field+'_foreign')*i,getattr(y,field+'_foreign')*j
                R0,R1=T0-F0,T1-F1
                t,f,r=[100*v/T0 for v in (T1-T0,F1-F0,R1-R0)]
                assert np.isclose(t,f+r,atol=1e-9,rtol=1e-12)
                records.append(dict(code=w.code,start=w.start,end=w.end,sector=sector,price=p,
                    flagged=bool(w.flag_years),weo_complete=not w.weo_gap,
                    T0=T0,T1=T1,F0=F0,F1=F1,R0=R0,R1=R1,total=t,foreign=f,residual=r,
                    t_sign=sign(t),f_sign=sign(f),r_sign=sign(r),offset=offset(f,r),
                    foreign_pct_increase=100*f/t if t>=1 else np.nan))
    return pd.DataFrame(records)

def disjoint(v):
    last=defaultdict(lambda: -1)
    take=[]
    for x in v.sort_values(['code','start']).itertuples():
        if x.start>=last[x.code]:
            take.append(x.Index)
            last[x.code]=x.end
    return v.loc[take]

def subsets(v):
    main=v[~v.flagged]
    yield 'primary',main
    yield 'all',v
    yield 'disjoint',disjoint(main)
    yield 'pre2020',main[main.end<2020]
    yield 'weo_common',main[main.weo_complete]

def counts(df):
    n=df.code.nunique()
    return dict(systems=n,windows=len(df),small=n<12)

def summarize(windows,out):
    parts,ratios,offsets,by_system=[],[],[],[]
    for (sector,price),w in windows.groupby(['sector','price'],sort=False):
        for sample,v in subsets(w):
            key=dict(sector=sector,price=price,sample=sample)
            for k in (5,1,10):
                growing=v[v.total>=k]
                med=growing.groupby('code').foreign_pct_increase.agg(['size','median'])
                for c,m in med.iterrows():
                    by_system.append(dict(**key,threshold=k,code=c,windows=int(m['size']),median_pct=m['median']))
                for minimum in (1,2):
                    q=med[med['size']>=minimum]
                    b=growing[growing.code.isin(q.index)].foreign_pct_increase
                    row=dict(**key,threshold=k,minimum=minimum,systems=len(q),windows=len(b),
                             small=len(q)<12,negative=int((b<0).sum()),over100=int((b>100).sum()),
                             systems_negative=int((q['median']<0).sum()),systems_over100=int((q['median']>100).sum()))
                    save_ci(row,'median_pct',q['median'],'median')
                    for name,j in [('min',0),('q25',.25),('q75',.75),('max',1)]:
                        row[name]=q['median'].quantile(j)
                    ratios.append(row)
            for group,s in [('complete',v),('rise',v[v.t_sign>0]),('flat',v[v.t_sign==0]),('fall',v[v.t_sign<0])]:
                row=dict(**key,group=group,**counts(s))
                for field in ('total','foreign','residual'):
                    z=s.groupby('code')[field]
                    save_ci(row,field,z.mean())
                    row[field+'_median']=z.median().median()
                parts.append(row)
            for direction,d in [('rise',1),('fall',-1),('flat',0)]:
                s=v[v.f_sign==d]
                for cat in (['same_or_flat','partial','full','more_than_full'] if d else ['foreign_flat']):
                    yes=s.offset.eq(cat)
                    row=dict(**key,foreign_direction=direction,offset=cat,**counts(s),
                             events=int(yes.sum()),systems_with_event=s.loc[yes,'code'].nunique())
                    save_ci(row,'equal_system_pct',100*yes.groupby(s.code).mean())
                    offsets.append(row)
    for filename,rows in [('growth_shares',ratios),('system_shares',by_system),('components',parts),('offsets',offsets)]:
        write(rows,out/(filename+'.csv'))

def build(out):
    out.mkdir(exist_ok=True,parents=True)
    a=annual()
    write(a,out/'annual_checks.csv')
    elig=histories(a,3)
    long=histories(a,9)
    write(pd.concat([elig,long]),out/'coverage.csv')
    w=periods(a,elig)
    write(w,out/'windows.csv')
    summarize(w,out)
    return w,long

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=ROOT/'results')
    options=parser.parse_args()
    build(options.out)
