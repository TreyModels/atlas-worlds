"""Run only the fiscal extension in protocol.md. No pay or household measures."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from scipy.stats import binomtest, t as student
D=Path(__file__).resolve().parent
for line in (D/'frozen.sha256').read_text().splitlines():
    h,f=line.split()
    assert hashlib.sha256((D/f).read_bytes()).hexdigest()==h, f
def save(name, x):
    pd.DataFrame(x).to_csv(D/(name+'.csv'),index=False,float_format='%.11g')
stages=['primary','secondary','tertiary','all']
panel=pd.read_csv(D/'fiscal_inputs.csv',keep_default_na=False,na_values={k:[''] for k in ['income','tax_share','real_total','population','age']})
panel['pc']=panel.real_total/panel.population
panel['schoolage']=panel.real_total/panel.age
panel['ratio']=panel.pc/panel.income
panel['R']=panel.tax_share.where(panel.tax_share.between(0,100)&(panel.tax_share>0))*panel.income/100
panel=panel.set_index(['stage','code','year']).sort_index()
tax=panel.loc['all'].copy()
tax['x']=100*np.log(tax.R)
def lag(x,i):
    # Look up calendar years directly, never offset into the next available record.
    return x.reindex(pd.MultiIndex.from_arrays([x.index.get_level_values('code'),x.index.get_level_values('year')+i])).set_axis(x.index)
v=pd.DataFrame({i:lag(tax.x,i) for i in range(-1,7)})
b=(v[-1]+v[0])/2
delta=v[[1,2,3]].sub(b,axis=0)
ok=v[[-1,0,1,2,3]].notna().all(axis=1)
spells=pd.DataFrame({'baseline_log':b,'start_log':v[0],'confirmation_log':v[3],'end_log':v[6],
    'gdp_during':100*(lag(tax.income,3)/tax.income-1),'share_during':100*(lag(tax.tax_share,3)/tax.tax_share-1),
    'stable':delta.abs().le(2).all(axis=1)})
spells['recovered']=(v[6]>=b-2).where(v[6].notna())
for nm,cut in [('main',5),('weak',2),('sharp',10)]:
    spells[nm]=(v[1]-v[0]<=-cut)&delta.le(-cut).all(axis=1)
    spells['low_'+nm]=v[[4,5,6]].sub(b,axis=0).le(-cut).all(axis=1).where(v[[4,5,6]].notna().all(axis=1))
spells=spells[ok].reset_index().rename(columns={'year':'t'}).sort_values(['code','t'])
spells['since2000']=spells.main&(spells.t>=2000)
save('candidates',spells)
def val(c,stage,year,col):
    return panel[col].get((stage,c,year),np.nan)
def pct(a,b):
    return 100*(b/a-1)
rows=[]
for rule in ['main','weak','sharp','since2000']:
    for e in spells[spells[rule]].drop_duplicates('code').itertuples():
        c,t=e.code,e.t
        pool=spells.loc[(spells.code==c)&spells.stable].copy()
        pool['dist']=(pool.confirmation_log-e.confirmation_log).abs()
        pool['years']=(pool.t-t).abs()
        pool=pool[(pool.dist<=5)&pool.years.between(5,10)].sort_values(['dist','years','t'])
        match=pool.iloc[0] if len(pool) else None
        for stage in stages:
            def f(i,col='pc'):
                return val(c,stage,t+i,col)
            def ch(i,j,col='pc'):
                return pct(f(i,col),f(j,col))
            d=dict(rule=rule,code=c,t=t,stage=stage,calendar_observable=t+6<=2024,
                tax_during_log=e.confirmation_log-e.start_log,tax_after_log=e.end_log-e.confirmation_log,
                gdp_during=e.gdp_during,share_during=e.share_during,recovered=e.recovered,
                continued=getattr(e,'low_'+('main' if rule=='since2000' else rule)),
                pre=ch(-3,0),during=ch(0,3),after=ch(3,6),gap=ch(4,7),end=ch(0,6),
                after_minus_pre=ch(3,6)-ch(-3,0),after_age=ch(3,6,'schoolage'),
                after_total=ch(3,6,'real_total'),after_over_gdp=ch(3,6,'ratio'),
                after_unflagged=ch(3,6) if f(3,'flag')==f(6,'flag')=='' else np.nan)
            for i in [0,3,6]:
                d[f'pc_{i}']=f(i)
            for k in (10,15,20):
                d[f'prior_{k}']=ch(-k-3,-k)
            if d['pre']>=5:
                for i in [3,6]:
                    d[f'gain_fraction_{i}']=(f(i)-f(-3))/(f(0)-f(-3))
            if match is not None:
                delta_years=int(match.t)-t
                d.update(stable_t=match.t,log_R_difference=e.confirmation_log-match.confirmation_log,
                    confirmation_pc_difference_pct=pct(f(delta_years+3),f(3)),
                    after_minus_stable=ch(3,6)-ch(delta_years+3,delta_years+6))
            rows.append(d)
events=pd.DataFrame(rows)
save('first',events)
summ=[]
tests=[]
def summary(g,stage,sample,col):
    a=g[col].dropna()
    n=len(a)
    success=(a>=-5).sum()
    ci=binomtest(success,n).proportion_ci() if n else (np.nan,np.nan)
    summ.append(dict(stage=stage,sample=sample,outcome=col,eligible=len(g),n=n,median=a.median(),
                     up=(a>0).sum(),flat=(a==0).sum(),down=(a<0).sum(),retained=success,
                     retained_ci_lo=ci[0],retained_ci_hi=ci[1],
                     bound_lo=success/len(g) if len(g) else np.nan,
                     bound_hi=(success+len(g)-n)/len(g) if len(g) else np.nan))
hists=[]
def describe(stage,sample,a):
    x=a.dropna()
    hists.append(dict(stage=stage,contrast=sample,eligible=len(a),n=len(x),above_zero=(x>0).sum(),
                    median=x.median(),min=x.min(),max=x.max()))
for stage in stages:
    E=events[events.stage==stage]
    g=E[E.rule=='main']
    for col in ['after','during','pre','gap','end','after_unflagged','after_over_gdp']:
        summary(g,stage,'first',col)
    for col in ['after_total','after_age']:
        if col=='after_age' and stage=='all':
            continue
        matched=g[g[col].notna()&g.after.notna()]
        for outcome in [col,'after']:
            summary(matched,stage,'common_'+col,outcome)
    for sample,group in [('within_archive',g[g.calendar_observable]),('contracting',g[g.gdp_during<0]),
                         ('noncontracting',g[g.gdp_during>=0]),('continued',g[g.continued==True]),
                         ('recovered',g[g.recovered==True]),('prior_rise',g[g.pre>=5])]:
        for col in ['after','during','end']:
            summary(group,stage,sample,col)
    for rule in ['weak','sharp','since2000']:
        summary(E[E.rule==rule],stage,rule,'after')
    for k in [10,15,20]:
        group=g[g['prior_'+str(k)]>=5]
        for col in ['during','after']:
            summary(group,stage,'prior_rise_lag_'+str(k),col)
        describe(stage,'earlier_growth_lag_'+str(k),g['prior_'+str(k)])
    for col in ['after_minus_pre','confirmation_pc_difference_pct','after_minus_stable']:
        describe(stage,col,g[col])
    for col in ['gain_fraction_3','gain_fraction_6']:
        describe(stage,col,g.loc[g.pre>=5,col])
    z=g.after.dropna()
    z=z[z!=-5]
    n=len(z)
    tests.append(dict(test='sign',stage=stage,n=n,countries=n,beta=np.nan,se=np.nan,
                      p=binomtest(sum(z>-5),n).pvalue if n>=10 else np.nan))
save('summary',summ)
save('history',hists)
# Estimate the two directions with identical dates even where an outcome is
# technically unnecessary to one of the equations.
windows=[]
models=[]
def trim(x):
    while True:
        keep=(x.groupby('code').year.transform('size')>1)&(x.groupby('year').code.transform('size')>1)
        if keep.all():
            return x
        x=x[keep]
def fit(x,y,reg,key,stage,tag,control):
    n=len(x)
    codes,labels=pd.factorize(x.code)
    G=len(labels)
    d=dict(test=key,stage=stage,n=n,countries=G,beta=np.nan,se=np.nan,p=np.nan,
           design=tag,gdp_adjusted=control)
    if G<20 or n<60:
        return d
    rhs=[reg]+(['income0'] if control else [])
    X=np.column_stack((x[rhs].to_numpy(),np.ones(n),
        pd.get_dummies(x.code,drop_first=True,dtype=float),
        pd.get_dummies(x.year,drop_first=True,dtype=float)))
    Y=x[y].to_numpy()
    k=X.shape[1]
    beta,_,rank,_=np.linalg.lstsq(X,Y,rcond=None)
    if k!=rank or n<=k:
        return d
    # First row of the OLS inverse times X'. Aggregate scores by country.
    q,r=np.linalg.qr(X,mode='reduced')
    phi=q@np.linalg.solve(r.T,np.eye(k)[:,0])
    score=np.bincount(codes,weights=phi*(Y-X@beta))
    se=np.sqrt((score@score)*G/(G-1)*(n-1)/(n-k))
    crit=student.ppf(.975,G-1)
    d.update(beta=beta[0],se=se,lo=beta[0]-crit*se,hi=beta[0]+crit*se,
             p=2*student.sf(abs(beta[0]/se),G-1),k=k)
    return d
for stage in stages:
    p=panel.loc[stage]
    def growth(col,i):
        return 100*np.log(lag(p[col],i+3)/lag(p[col],i))
    a=pd.DataFrame({col+str(i):growth(col,i) for col in ['R','pc'] for i in [0,3,4]})
    a['income0']=growth('income',0)
    a=a.reset_index()
    for tag,later,cols in [('gap',4,['R0','pc0','income0','R4','pc4']),
                           ('gap_common',4,['R0','pc0','income0','R3','pc3','R4','pc4']),
                           ('adjacent_common',3,['R0','pc0','income0','R3','pc3','R4','pc4'])]:
        x=trim(a.dropna(subset=cols))
        windows.append(x[['code','year']].assign(stage=stage,design=tag))
        for y,reg,key in [('pc','R','tax_to_spending'),('R','pc','spending_to_tax')]:
            for control in [True,False]:
                f=fit(x,y+str(later),reg+'0',key,stage,tag,control)
                models.append(f)
                if tag=='gap' and control:
                    tests.append(f)
save('windows',pd.concat(windows))
save('models',models)
test=pd.DataFrame(tests)
assert len(test)==12
v=test.p.fillna(1).to_numpy()
order=np.argsort(v)
holm=np.empty(len(test))
holm[order]=np.minimum(1,np.maximum.accumulate(v[order]*np.arange(12,0,-1)))
test['holm']=holm
save('tests',test)
print(test.to_string(index=False))
