"""All country histories are clustered by country. Regression estimates concern timing and prediction."""
from pathlib import Path
import numpy as np,pandas as pd,hashlib
from scipy.stats import t
from scipy.special import logit
from statsmodels.stats.multitest import multipletests
import statsmodels.api as sm
from linearmodels.panel import PanelOLS
root=Path(__file__).resolve().parent
R=root.parent if (root.parent/'did-economy').exists() else Path('/Users/treymenefee/code/atlas-wt-massmech-dec30/research/MASSMECH')
o=root/'fifteen' if root!=R/'did-fifteen' else root
o.mkdir(exist_ok=True)
results=[];support=[];sources={};matched=[];windows=[]
def read(file):
    f=R/file
    sources[file]=hashlib.sha256(f.read_bytes()).hexdigest()
    return pd.read_csv(f,low_memory=False)
def index(d):
    assert d[['code','year']].notna().all().all()
    assert not d.duplicated(['code','year']).any()
    return d.set_index(['code','year']).sort_index()
def at(v,offset):
    idx=v.index
    keys=pd.MultiIndex.from_arrays([idx.get_level_values(0),idx.get_level_values(1)+offset],names=idx.names)
    return v.reindex(keys).set_axis(idx)
def change(v,start,end):return at(v,end)-at(v,start)
def log(v):return 100*np.log(v.where(v>0))
def add(test,name,mode,b,se,n,m,df=None):
    if n<2 or not np.isfinite(se) or se<=0:return
    df=n-1 if df is None else df
    q=t.ppf(.975,df)
    results.append(dict(test=test,name=name,mode=mode,n=n,windows=m,estimate=b,se=se,lo=b-q*se,hi=b+q*se,p=2*t.sf(abs(b/se),df)))
def panel(test,name,x,y,pre,controls=None,extra=None):
    z=pd.DataFrame(dict(x=x,y=y,pre=pre,**(controls or {}),**(extra or {}))).replace([np.inf,-np.inf],np.nan).dropna()
    z=z[z.groupby(level=0).y.transform('size')>=2]
    n=z.index.get_level_values(0).nunique()
    support.append(dict(test=test,name=name,n=n,windows=len(z),kind='panel'))
    if n<10:return
    u=z.reset_index()
    windows.extend(dict(test=test,name=name,code=c,year=yr) for c,yr in z.index)
    for mode in ['main','earlier','trend']:
        yvar='pre' if mode=='earlier' else 'y'
        xs=['x']+list((controls or {}).keys())+list((extra or {}).keys())+([] if mode=='earlier' else ['pre'])
        X=z[xs]
        if mode=='trend':
            a=pd.get_dummies(u.code,dtype=float).mul(u.year-u.groupby('code').year.transform('mean'),axis=0).iloc[:,1:]
            a.columns=['trend_'+c for c in a.columns]
            X=pd.concat([X,a.set_axis(z.index)],axis=1)
        try:
            mod=PanelOLS(z[yvar],X,entity_effects=True,time_effects=True,drop_absorbed=True,check_rank=False)
            fit=mod.fit(cov_type='clustered',cluster_entity=True,group_debias=True,auto_df=False,count_effects=False)
            if 'x' in fit.params and fit.df_resid>0:
                add(test,name,mode,fit.params.x,fit.std_errors.x,n,len(z))
                results[-1]['residual_df']=fit.df_resid
                if mode=='trend' and (test==11 or (test==14 and name.startswith('primary survey'))):
                    estimates=[]
                    for c in u.code.unique():
                        mask=z.index.get_level_values(0)!=c
                        xx=X.loc[mask].copy()
                        xx=xx.loc[:,xx.abs().sum()>0]
                        m=PanelOLS(z.loc[mask,yvar],xx,entity_effects=True,time_effects=True,drop_absorbed=True,check_rank=False)
                        q=m.fit(cov_type='clustered',cluster_entity=True,group_debias=True,auto_df=False,count_effects=False)
                        estimates.append(dict(test=test,name=name,excluded=c,beta=q.params.x,df=q.df_resid))
                    pd.DataFrame(estimates).to_csv(o/('leave_'+name.replace(' ','_')+'.csv'),index=False)
        except (ValueError,ZeroDivisionError,np.linalg.LinAlgError) as e:
            support.append(dict(test=test,name=name,n=n,windows=len(z),kind=mode+' failed '+str(e)[:70]))
def mean_test(test,name,mode,values):
    a=values.dropna().groupby(level=0).mean()
    support.append(dict(test=test,name=name,n=len(a),windows=len(values.dropna()),kind=mode))
    if len(a)>=5:add(test,name,mode,a.mean(),a.sem(),len(a),len(values.dropna()))
def match(test,name,z,cal,metrics,once=False):
    v=z.dropna(subset=['treated']+list(cal)+list(metrics)).reset_index()
    if once:v=pd.concat([v[v.treated==1].sort_values('year').drop_duplicates('code'),v[v.treated==0]])
    a=v[v.treated==1];b=v[v.treated==0]
    pairs=[]
    for year,g in a.groupby('year'):
        h=b[b.year==year]
        if h.empty:continue
        distance=np.abs(g[list(cal)].to_numpy()[:,None,:]-h[list(cal)].to_numpy()[None,:,:])/list(cal.values())
        score=(distance**2).sum(axis=2)
        score[distance.max(axis=2)>1]=np.inf
        for i,j in enumerate(score.argmin(axis=1)):
            if np.isfinite(score[i,j]):pairs.append((g.iloc[i],h.iloc[j]))
    n=len(set(i.code for i,j in pairs))
    m=len(set(j.code for i,j in pairs))
    support.append(dict(test=test,name=name,n=n,windows=len(pairs),kind='matched; controls '+str(m)+'; eligible '+str(a.code.nunique())))
    if not pairs:return
    p=pd.DataFrame([dict(test=test,name=name,code=i.code,control=j.code,year=i.year,**{k:i[k] for k in list(cal)+list(metrics)},**{'c_'+k:j[k] for k in list(cal)+list(metrics)}) for i,j in pairs])
    p['weight']=1/n/p.groupby('code').code.transform('size')
    matched.append(p)
    for k in metrics:
        dif=p[k]-p['c_'+k]
        b=(p.weight*dif).sum()
        score=(p.weight*(dif-b)).groupby(p.code).sum()
        score=score.add((p.weight*(dif-b)).groupby(p.control).sum(),fill_value=0)
        se=np.sqrt((score**2).sum()*len(score)/(len(score)-1)) if len(score)>1 else np.nan
        if min(n,m)>=5:add(test,name,k,b,se,n,len(p),min(n,m)-1)
d=index(pd.read_csv(o/'national.csv.gz'))
stages=['primary','lower','upper']
s=index(read('four-tests/03/inputs/source.csv.gz'))
i=log(s.primary_age*s.primary_intake/100)
r=log(s.lower_roll)
for label,x,y in [('forward',i,r),('reverse',r,i)]:
    controls=dict(start_x=at(x,-3),start_y=at(y,-3),pa=change(log(s.primary_age),-3,0),la=change(log(s.lower_age),-3,0))
    ok=at(y,4).notna()&at(y,1).notna()&at(y,3).notna()&y.notna()
    for offset in [0,1]:
        panel(1,label+(' gap' if offset else ' shared'),change(x,-3,0).where(ok)/10,change(y,offset,offset+3),change(y,-6,-3),controls)
g=read('progression-dec30/cohorts/cohort_grades.csv')
assert not g.duplicated(['country','variant','grade']).any()
g['fixed']=g.earlier_roll*(g.later_intake/g.earlier_intake-1)
g['residual']=g.later_roll-g.earlier_roll-g.fixed
assert np.allclose(g.fixed,g.expected,atol=1)
g.to_csv(o/'grades.csv',index=False)
g.groupby(['country','variant'])[['observed','fixed','residual']].sum().reset_index().to_csv(o/'grade_totals.csv',index=False)
a=read('progression-dec30/cohorts/grades.csv')
parts=[]
for country,h in a.groupby('country'):
    h=h.sort_values('school_year')
    parts.append(dict(country=country,**(h.iloc[-1,2:]-h.iloc[0,2:]).to_dict()))
pd.DataFrame(parts).to_csv(o/'grade_changes.csv',index=False)
support.append(dict(test=2,name='grade accounting',n=g.country.nunique(),windows=len(g),kind='descriptive'))
for st in stages:
    gross=d[st+'_gross']
    first=change(gross,-6,-3)>2
    recent=change(gross,-3,0)
    eligible=first&((recent.abs()<=1)|(recent>2))
    z=pd.DataFrame(dict(treated=(recent.abs()<=1).astype(float).where(eligible),start=at(gross,-3),income=at(d.gdp_pc,-3),prior=change(gross,-6,-3)))
    for k in ['teachers','pupils']:
        v=d[st+'_'+k]
        z[k+'_earlier']=change(v,-9,-6)
        z[k+'_prior']=change(v,-6,-3)
        z[k+'_during']=change(v,-3,0)
        z[k+'_after']=change(v,0,3)
        z[k+'_did']=z[k+'_after']-z[k+'_prior']
        z[k+'_pretrend']=z[k+'_prior']-z[k+'_earlier']
    metrics=[k for k in z if '_' in k]
    match(3,st,z,dict(start=10,income=40,prior=5),metrics,once=True)
    match(3,st+' all pauses',z,dict(start=10,income=40,prior=5),metrics)
c=read('council-dec30/birth_clock/calendar.csv').query('stage==1')
v=read('council-dec30/birth_clock/histories.csv').query('stage==1 and verified==1 and verified_offset==0')
b=read('eight-studies/04/data/births.csv').rename(columns={'year':'birthyear'})
c=c[c.code.isin(v.code)].copy()
c['birthyear']=c.year-c.entry-1
c=index(c.merge(b,on=['code','birthyear'],validate='m:1'))
birth=log(c.Births).reindex(d.index)
ages=c.entry.reindex(d.index)
x=change(birth,-3,0).where(ages==at(ages,-3))/10
for k in ['teachers','pupils']:
    y=d['primary_'+k]
    for offset in [-3,0]:
        panel(4,k+(' before entry' if offset==-3 else ' after entry'),x,change(y,offset,offset+3),change(y,-6,-3),dict(initial=at(y,-6),cohort=at(birth,-3)))
panel(4,'cohort and primary-age count',x,change(d.primary_age,-3,0),change(d.primary_age,-6,-3),dict(initial=at(d.primary_age,-6)))
# 5. Completion and fertility in both directions
for st in stages:
    for lag in [5,10]:
        for label,x,y in [('school first',d[st+'_completion'],d.fertility),('fertility first',d.fertility,d[st+'_completion'])]:
            scale=10 if label=='school first' else 1
            panel(5,f'{st} {label} lag {lag}',change(x,-3,0)/scale,change(y,lag,lag+3),change(y,-6,-3),dict(initial_x=at(x,-3),initial_y=at(y,-3),income=at(d.gdp_pc,-3)))
sex=pd.read_csv(o/'female_input.csv')
sex_support=sex.groupby('level').agg(systems=('code','nunique'),first=('year','min'),last=('year','max'),rows=('female','count')).reset_index()
sex_support.to_csv(o/'female_coverage.csv',index=False)
female=sex.pivot(index=['code','level'],columns='year',values='female')
female['female_gain']=female[2020]-female[2000]
female['fertility_gain']=change(d.fertility,0,20).xs(2000,level='year').reindex(female.index.get_level_values(0)).to_numpy()
female.reset_index().to_csv(o/'female_endpoints.csv',index=False)
# 6. Out-of-period prediction
w=read('diagnostics-dec29/windows.csv.gz').query("key=='tax_CR.MOD.2'").copy()
w=w[w.groupby('code').year.transform('size')>=2].dropna(subset=['income'])
w['high']=w.income>=w.income.median()
w=w[w.groupby(['code','high']).year.transform('size')>=2]
assert len(w)==1070 and w.code.nunique()==92
w['y']=w.s2-w.s1
w['x']=w.e1-w.e0
w['prior']=w.s1-w.s0
w['inter']=w.x*(w.income-w.income.median())
train=w[w.year<=2003]
future=w[w.year>=2014]
assert train.year.max()+10<future.year.min()
def forecast6(a,b,mode):
    common=a.code.unique()
    f=b[b.code.isin(common)].copy()
    f=f[f.code.isin(a.groupby('code').size().loc[lambda x:x>=2].index)]
    cols=['s0','e0','prior','income','x']

    for key in ['base','interaction']:
        features=cols+(['inter'] if key=='interaction' else [])
        X=pd.concat([a[features],pd.get_dummies(a.code,dtype=float)],axis=1)
        if mode=='trend':
            X=pd.concat([X,pd.get_dummies(a.code,dtype=float).mul(a.year-2000,axis=0).add_prefix('trend_')],axis=1)
        U=pd.concat([f[features],pd.get_dummies(f.code,dtype=float)],axis=1).reindex(columns=X.columns,fill_value=0).astype(float)
        if mode=='trend':
            U.loc[:,U.columns.str.startswith('trend_')]=pd.get_dummies(f.code,dtype=float).mul(f.year-2000,axis=0).add_prefix('trend_').reindex(columns=U.columns[U.columns.str.startswith('trend_')],fill_value=0)
        f[key]=U.to_numpy()@np.linalg.lstsq(X.to_numpy(),a.y,rcond=None)[0]
    f['gain']=(f.y-f.base)**2-(f.y-f.interaction)**2
    f['model']=mode
    mean_test(6,'disjoint periods',mode,f.set_index('code').gain)
    return f
f=pd.concat([forecast6(train,future,k) for k in ['levels','trend']])
f.to_csv(o/'tax_forecasts.csv',index=False)
support.append(dict(test=6,name='earlier training',n=train.code.nunique(),windows=len(train),kind='training 2000-03'))
support.append(dict(test=6,name='future',n=future.code.nunique(),windows=len(future),kind='2014'))
# 7. General budget, allocation, real revenue proxy
ef=index(read('council-dec30/growth/input.csv'))
ef=ef.reindex(d.index)
gov=log(ef.b_total_expend/ef.deflator_wdi)-d.population
edu=log(ef.b_educ/ef.deflator_wdi)-d.population
share=log(ef.b_educ/ef.b_total_expend)
revenue=log(d.tax_share)+d.gdp_pc
dom=log((ef.b_educ-ef.b_educ_foreign)/ef.deflator_wdi)-d.population
assert np.allclose((edu-gov-share).dropna(),0,atol=1e-7)
z=pd.DataFrame(dict(budget=change(gov,-3,0),allocation=change(share,-3,0),education=change(edu,-3,0),revenue=change(revenue,-3,0))).dropna()
z.reset_index().to_csv(o/'budget.csv',index=False)
# Separate 3-year payments in the national accounts, without imposing overlap with aid data
acct=pd.DataFrame(dict(foreign=change(ef.b_educ_foreign/ef.deflator_wdi,-3,0),domestic=change(dom,-3,0),prior=change(dom,-6,-3),later=change(dom,0,3),budget=change(gov,-3,0),initial=at(dom,-3))).dropna(subset=['foreign','domestic'])
acct.reset_index().to_csv(o/'accounts.csv',index=False)
acct['treated']=np.select([acct.foreign<0,acct.foreign==0],[1,0],np.nan)
match(8,'national receipts',acct,dict(initial=100,budget=30,prior=30),['domestic','later'])
for k,v in [('budget',gov),('share',share),('education',edu)]:
    panel(7,'revenue to '+k,change(revenue,-3,0)/10,change(v,0,3),change(v,-6,-3),dict(start=at(v,-3),tax=at(revenue,-3)))
for st in stages:
    for k in ['teachers','pupils']:
        y=d[st+'_'+k]
        for label,x,z in [('budget',gov,share),('allocation',share,gov)]:
            panel(7,st+' '+k+' '+label,change(x,-3,0)/10,change(y,0,3),change(y,-6,-3),dict(initial=at(y,-3),pop=change(d[st+'_age'],-3,0),other=change(z,-3,0)/10))
# 8. Aid changes and domestic expenditure
a=index(read('council-dec30/primary_aid/national.csv').rename(columns={'t':'year'}))
a['aid_change']=log(a.aid1)-log(a.aid0)
a['treated']=np.select([a.aid_change<100*np.log(.95),a.aid_change.between(100*np.log(.95),100*np.log(1.05))],[1,0],np.nan)
a['baseline']=log(a.staff_before1)-log(a.population_before1)
a['cohort']=log(a.population_before1)-log(a.population_before0)
a['size']=log(a.aid0)
a['income']=at(d.gdp_pc,-1).reindex(a.index)
a['budget']=change(edu,-4,-1).reindex(a.index)
a['prior']=log(a.staff_before1)-log(a.staff_before0)
a['domestic_before']=change(dom,-4,-1).reindex(a.index)
a['domestic_after']=change(dom,2,5).reindex(a.index)
a['foreign_change']=change(log(ef.b_educ_foreign/ef.deflator_wdi),-1,0).reindex(a.index)
for k in ['staff','pupils']:
    for period in ['before','after']:
        a[k+'_'+period]=log(a[k+'_'+period+'1'])-log(a[k+'_'+period+'0'])
    a[k+'_did']=a[k+'_after']-a[k+'_before']
a.reset_index().to_csv(o/'aid.csv',index=False)
cal=dict(baseline=70,cohort=12,size=150,income=65,prior=25)
match(8,'aid and staffing',a,cal,['staff_before','staff_after','staff_did','pupils_before','pupils_after','pupils_did'])
match(8,'aid and payments',a,dict(**cal,budget=35),['domestic_before','domestic_after'])
match(8,'aid with budget',a,dict(**cal,budget=35),['staff_before','staff_after','staff_did'])
# 9. Within-country level switches
v=read('spending-offsets/balanced_accounts.csv').query("sample=='panel' and measure=='oecd'")
v=v.pivot(index=['code','start'],columns='stage',values=['dg','dh'])
v.index=v.index.set_names(['code','year'])
switches=[]
for left,right in [('primary','secondary'),('primary','tertiary'),('secondary','tertiary')]:
    g=v.dg[left]-v.dg[right]
    h=v.dh[left]-v.dh[right]
    sign=np.sign(g)
    keep=(v.dg[left]*v.dg[right]<0)&(at(v.dg[left],-3)*at(v.dg[right],-3)<0)&(sign==-np.sign(at(g,-3)))
    x=pd.DataFrame(dict(direction=sign,government=g,household=h,prior=at(h,-3),earlier=at(h,-6),change=(at(h,-3)-h)*sign,placebo=(at(h,-6)-at(h,-3))*sign))
    x=x[keep].dropna(subset=['change'])
    x['levels']=left+' vs '+right
    switches.append(x)
    mean_test(9,x.levels.iloc[0] if len(x) else left+' vs '+right,'switch',x.change)
sw=pd.concat(switches)
sw.reset_index().to_csv(o/'switches.csv',index=False)
mean_test(9,'all switches','switch',sw.change)
mean_test(9,'all switches','earlier',sw.placebo)
# 10. Prime-aged occupation gap and feasible range
z=read('progression-dec30/labour/occupation_panel.csv').rename(columns={'iso':'code'})
z=z.query('level in [2,3] and prime_ok==True').copy()
z['national']=100*z.primeL34/z.primeTOTAL
z=z.pivot(index=['code','source','year'],columns='level',values=['L34','L34_lo','L34_hi','prime_spread','national'])
z.columns=[a+str(b) for a,b in z.columns]
z=z.reset_index()
z['gap']=z.L343-z.L342
z['lo']=z.L34_lo3-z.L34_hi2
z['hi']=z.L34_hi3-z.L34_lo2
z['spread']=z.prime_spread3
z['mix']=z.national3
z=z.dropna(subset=['lo','hi','gap','spread','mix'])
assert not z.duplicated(['code','year','source']).any()
def pairs(z,lag):
    x=z.copy()
    x.year+=lag
    return z.merge(x,on=['code','source','year'],suffixes=('','_old'),validate='1:1')
p=pairs(z,3)
p['dx']=p.spread-p.spread_old
p['dy']=p.gap-p.gap_old
p['lower']=p.lo-p.hi_old
p['upper']=p.hi-p.lo_old
p['mix_change']=p.mix-p.mix_old
p['prior']=p.merge(z.assign(year=z.year+6),on=['code','source','year'],how='left',validate='1:1',suffixes=('','_earlier')).gap_earlier
p['pre']=p.gap_old-p.prior
p.to_csv(o/'occupation.csv',index=False)
p=index(p)
panel(10,'occupation gap',p.dx/10,p.dy,p.pre,dict(mix=p.mix_change,initial=p.gap_old,spread=p.spread_old))
mean_test(10,'all-age gap in rising cases','same dates',p.loc[p.dx>0,'dy'])
mean_test(10,'all-age gap in rising cases','earlier',p.loc[p.dx>0,'pre'])
# Constant opportunities and positive selection. The implied high-skill rate among
# leavers uses the initial lower-only population and the fall in its share.

# Ordinary occupational shares are conditional on employment. Test the selection
# arithmetic on the working-age denominator, using the two education margins.
marg=read('progression-dec30/labour/occupation_panel.csv').rename(columns={'iso':'code'}).query('level==2 and prime_ok==True')
marg=marg[['code','year','source','prime_pop','prime_spread','L34_lo','L34_hi','prime_emp']]
sel=pairs(marg,3)
sel['retained']=sel.prime_spread/sel.prime_spread_old
sel=sel.query('retained>0 and retained<1').copy()
for m in ['','_old']:
    for v in ['lo','hi']:
        sel[v+m]=sel['L34_'+v+m]*sel['prime_emp'+m]/sel['prime_pop'+m]
sel['needed_lo']=(sel.lo_old-sel.retained*sel.hi)/(1-sel.retained)
sel['needed_hi']=(sel.hi_old-sel.retained*sel.lo)/(1-sel.retained)
sel.to_csv(o/'selection.csv',index=False)

# 11. Expected salaried earnings, same dates for both components
l=read('progression-dec30/labour/labour_panel.csv').rename(columns={'iso':'code'})
pr=read('progression-dec30/labour/age_panel.csv').query("age=='Y25-54'").rename(columns={'iso':'code'})
for j in [1,2]:
    k=j+1
    a=l[['code','source','year','spread'+str(k)]].copy()
    a['access']=log(l[f'paid_{k}'])-log(l[f'paid_{j}'])
    a['pay']=100*(l[f'real_{k}']-l[f'real_{j}'])
    a['expected']=a.access+a.pay
    a['spread']=a['spread'+str(k)]
    a=a.dropna()
    p=pairs(a,3)
    for metric in ['access','pay','expected']:
        mean_test(11,f'{j} to {k} {metric}','rising, same dates',(p[metric]-p[metric+'_old']).where(p.spread>p.spread_old).set_axis(p.code))
    p=p.merge(a.assign(year=a.year+6),on=['code','year','source'],suffixes=('','_earlier'),how='left',validate='1:1')
    p=index(p)
    for metric in ['access','pay','expected']:
        mean_test(11,f'{j} to {k} {metric}','earlier, same dates',(p[metric+'_old']-p[metric+'_earlier']).where(p.spread>p.spread_old))
        panel(11,f'{j} to {k} {metric}',(p.spread-p.spread_old)/10,p[metric]-p[metric+'_old'],p[metric+'_old']-p[metric+'_earlier'],dict(start=p[metric+'_old'],spread=p.spread_old))
    a=pr[['code','year','source','spread'+str(k)]].copy()
    a['gap']=pr[f'informalrate{j}']-pr[f'informalrate{k}']
    a['spread']=a['spread'+str(k)]
    p=pairs(a.dropna(),3)
    p=p.merge(a.assign(year=a.year+6),on=['code','year','source'],suffixes=('','_earlier'),how='left',validate='1:1')
    p=index(p)
    panel(11,f'{j} to {k} prime informal',(p.spread-p.spread_old)/10,p.gap-p.gap_old,p.gap_old-p.gap_earlier,dict(start=p.gap_old,spread=p.spread_old))
# 12. The original aggregate survey rules
path=Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv'
agg=o/'quintiles.csv'
if agg.exists():q=pd.read_csv(agg)
else:
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
    codes=['comp_prim_1524','comp_lowsec_1524']
    raw=pd.read_csv(path,encoding='latin1',usecols=['survey','iso_code','year','wealth','category']+[c+s for c in codes for s in ['_m','_no']],low_memory=False)
    raw=raw.query("category=='Wealth' and survey in ['DHS','MICS']").copy()
    raw['q']=raw.wealth.str[-1].astype(int)
    raw=raw.drop_duplicates(['survey','iso_code','year','q'],keep=False)
    values=[]
    for (code,year,program),g in raw.groupby(['iso_code','year','survey']):
        g=g.set_index('q').reindex(range(1,6))
        p=g[[c+'_m' for c in codes]].to_numpy().T
        n=g[[c+'_no' for c in codes]].to_numpy().T
        if not np.isfinite(p).all() or not np.all(n>=50):continue
        v=logit((p*n+.5)/(n+1))
        values.append([code,year,program[0],*v.flatten()])
    q=pd.DataFrame(values,columns=['code','year','program']+[f'{s}{i}' for s in ['p','l'] for i in range(1,6)])
    q=q.sort_values(['code','year','program']).drop_duplicates(['code','year'])
    q.to_csv(agg,index=False)
q=q.sort_values(['code','year'])
ref=read('competition-dec30/combined_dates.csv').rename(columns={'iso':'code'})
assert set(map(tuple,q[['code','year','program']].values))==set(map(tuple,ref.values))
def survey_windows(g,disjoint):
    g=g.reset_index(drop=True)
    lag=3 if disjoint else 2
    for i in range(len(g)-lag):
        a,b,c,e=g.iloc[i],g.iloc[i+1],g.iloc[i+lag-1],g.iloc[i+lag]
        x=np.array([b[f'p{k}']-a[f'p{k}'] for k in range(1,6)])/(b.year-a.year)
        y=np.array([e[f'l{k}']-c[f'l{k}'] for k in range(1,6)])/(e.year-c.year)
        prev=np.array([b[f'l{k}']-a[f'l{k}'] for k in range(1,6)])/(b.year-a.year)
        yield dict(code=a.code,year=a.year,catch=x[:3].mean()-x[4],switch1=int(a.program!=b.program),switch2=int(c.program!=e.program),t1=b.year-a.year,t2=e.year-c.year,**{f'Q{k+1}':y[k] for k in range(5)},**{f'pre{k+1}':prev[k] for k in range(5)},**{f'start{k+1}':c[f'l{k+1}'] for k in range(5)},**{f'base{k+1}':a[f'l{k+1}'] for k in range(5)})
for disjoint in [False,True]:
    a=pd.DataFrame([row for _,g in q.groupby('code') for row in survey_windows(g,disjoint)])
    label='disjoint' if disjoint else 'shared'
    a.to_csv(o/f'quintiles_{label}.csv',index=False)
    for qn in [1,5]:
        for mode,prefix in [('main','Q'),('earlier','pre')]:
            y=(a[prefix+'3']+a[prefix+'4'])/2-a[prefix+str(qn)]
            base='start' if mode=='main' else 'base'
            level=(a[base+'3']+a[base+'4'])/2-a[base+str(qn)]
            X=sm.add_constant(pd.DataFrame(dict(x=a.catch,level=level,year=a.year,s1=a.switch1,s2=a.switch2,t1=a.t1,t2=a.t2)))
            m=sm.WLS(y,X,weights=1/a.groupby('code').year.transform('size')).fit(cov_type='cluster',cov_kwds={'groups':a.code},use_t=True)
            add(12,label+' middle vs Q'+str(qn),mode,m.params.x,m.bse.x,a.code.nunique(),len(a))
    support.append(dict(test=12,name=label,n=a.code.nunique(),windows=len(a),kind='survey windows'))
# 13. Wage growth with falling vs rising farm headcounts
for st in stages:
    v=d[st+'_completion']
    wage=change(d.wage_jobs_est_log,-3,0)
    farm=change(d.farm_jobs_log,-3,0)
    a=pd.DataFrame(dict(treated=(farm<0).astype(float).where((wage>0)&(farm!=0)&farm.notna()),income=at(d.gdp_pc,-3),school=at(v,-3),wage=wage,prior=change(v,-6,-3),earlier=change(v,-9,-6),during=change(v,-3,0),after=change(v,0,3)))
    a['did']=a.after-a.prior
    a['pretrend']=a.prior-a.earlier
    match(13,st,a,dict(income=40,school=10,wage=10),['earlier','prior','pretrend','during','after','did'])
# 14. Services jointly
for st in stages:
    for series in ['completion','survey']:
        y=d[st+'_'+series]
        controls=dict(elec=at(d.electricity,-3),vaccine=at(d.dpt,-3),initial=at(y,-3),income=at(d.gdp_pc,-3),growth=change(d.gdp_pc,-3,0))
        for k,other in [('electricity','dpt'),('dpt','electricity')]:
            panel(14,st+' '+series+' '+k,change(d[k],-3,0)/10,change(y,0,3),change(y,-6,-3),controls,dict(other=change(d[other],-3,0)/10))
        panel(14,st+' '+series+' joint',(change(d.electricity,-3,0)+change(d.dpt,-3,0))/20,change(y,0,3),change(y,-6,-3),controls,dict(difference=(change(d.electricity,-3,0)-change(d.dpt,-3,0))/20))
# 15. Hold out countries and future years.
h=read('injection-dec29/panel.csv').dropna(subset=['x','inc','urban','y','region'])
assert not h.duplicated(['code','year']).any()
h['fold']=h.code.map({code:j%5 for j,code in enumerate(sorted(h.code.unique()))})
h['x']=h.x/10
outputs=[]
for start in [1995,2010]:
    for fold in range(5):
        a=h[(h.year+10<start)&(h.fold!=fold)]
        b=h[(h.year.between(start,start+4))&(h.fold==fold)].copy()
        assert not set(a.code)&set(b.code)
        assert a.year.max()+10<b.year.min()
        for model in ['base','pooled','region']:
            def design(df):
                X=pd.DataFrame(dict(const=1,inc=df.inc,urban=df.urban))
                if model!='base':X['school']=df.x
                if model=='region':
                    X=pd.concat([X,pd.get_dummies(df.region,dtype=float).mul(df.x,axis=0)],axis=1)
                return X
            t0=design(a)
            X=design(b).reindex(columns=t0.columns,fill_value=0)
            b[model]=X.to_numpy()@np.linalg.lstsq(t0.to_numpy(),a.y,rcond=None)[0]
        b['origin']=start
        outputs.append(b)
f=pd.concat(outputs)
f.to_csv(o/'growth_forecasts.csv',index=False)
for start,g in f.groupby('origin'):
    for k,v in [('pooled','base'),('region','base'),('region','pooled')]:
        loss=(g.y-g[v])**2-(g.y-g[k])**2
        mean_test(15,k+' vs '+v,'main' if start==2010 else 'earlier',loss.set_axis(g.code))
r=pd.DataFrame(results)
r['holm']=multipletests(r.p,method='holm')[1]
r.to_csv(o/'results.csv',index=False)
pd.DataFrame(support).to_csv(o/'support.csv',index=False)
pd.DataFrame(windows).to_csv(o/'windows.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
pd.concat(matched).to_csv(o/'pairs.csv',index=False)
pd.DataFrame(list(sources.items()),columns=['input','sha256']).to_csv(o/'inputs.csv',index=False)
print(r.groupby('test').agg(tests=('p','size'),min_p=('p','min'),min_holm=('holm','min')).round(4))
print(r.query('holm<.05')[['test','name','mode','n','estimate','lo','hi','holm']].round(4).to_string(index=False))
