"""Run from the MASSMECH root. Predict enrolment after a pause using prior completion and projected cohorts."""
from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import t
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
out=Path(__file__).resolve().parent
hist=pd.read_csv('matrix-dec31/histories.csv',low_memory=False).query("stage=='upper'").copy()
assert not hist.duplicated(['code','t']).any()
s=pd.read_csv('did-economy/structure.csv').query("stage=='upper'").set_index(['code','year']).sort_index()
c=pd.read_csv('matrix-dec31/completion.csv').query("stage=='lower'").set_index(['code','year'])
u=pd.read_csv('matrix-dec31/panel.csv.gz').set_index(['country','year'])
b=pd.read_csv('eight-studies/04/data/births.csv').set_index(['code','year']).Births
v=pd.read_csv('council-dec30/birth_clock/histories.csv').query('stage==3 and verified==1 and verified_offset==0')
assert s.index.is_unique and c.index.is_unique and u.index.is_unique and b.index.is_unique
def at(x,j):
    return x.reindex(pd.MultiIndex.from_arrays([hist.code,hist.t+j])).to_numpy()
def log(x):return 100*np.log(np.where(x>0,x,np.nan))
h=hist[['code','t','treated','clean','before','change','future','prior_roll','middle_roll','post_roll','prior_age','middle_age','post_age','prior_excess','middle_excess','post_excess','baseline']].copy()
for k in ['entry','duration']:h[k]=at(s[k],0)
h['stable']=True
for j in range(-6,4):
    for k in ['entry','duration']:h['stable'] &= h[k]==at(s[k],j)
h['verified']=h.code.isin(v.code)
h['gross0']=h.baseline+h.change
h['prev_completion']=at(c.modelled,-3)
h['C']=log(at(c.modelled,0))-log(at(c.modelled,-3))
h['Cprev']=log(at(c.modelled,-3))-log(at(c.modelled,-6))
h['Cpost']=log(at(c.modelled,3))-log(at(c.modelled,0))
h['Cearly']=log(at(c.modelled,-6))-log(at(c.modelled,-9))
h['Cgap']=log(at(c.modelled,-1))-log(at(c.modelled,-4))
h['Cgap_prev']=log(at(c.modelled,-4))-log(at(c.modelled,-7))
h['Cgap_base']=at(c.modelled,-4)
h['reported']=np.isfinite(at(c.reported,-3))&np.isfinite(at(c.reported,0))
h['Lage']=at(u.lower_age,0)-at(u.lower_age,-3)
h['earlyrate']=at(u.upper_gross,-6)-at(u.upper_gross,-9)
h['earlyage']=at(u.upper_age,-6)-at(u.upper_age,-9)
h['grew']=100*(h.post_roll>0)
h['first']=h.t==h.groupby(['code','treated']).t.transform('min')
for k,offset in [('A',1),('alt',0)]:
    predictors=[]
    for r in h.itertuples():
        if not r.stable or r.code not in b.index.get_level_values(0):predictors.append(np.nan);continue
        latest=int(r.t-r.entry-offset)
        assert latest+3<r.t
        years=range(latest-int(r.duration)+1,latest+1)
        old=b.reindex([(r.code,y) for y in years]).sum(min_count=len(years))
        new=b.reindex([(r.code,y+3) for y in years]).sum(min_count=len(years))
        predictors.append(100*np.log(new/old))
    h[k]=predictors
h['pool']=h.C+h.A
h['lower_pool']=h.C+h.Lage
h['resident_pool']=h.C+h.post_age
h['year']=h.t-h.t.mean()
h['prior_baseline']=h.baseline-h.before
h=h.replace([np.inf,-np.inf],np.nan)
cols=['C','Cprev','Cpost','prev_completion','baseline','before','middle_age','prior_age','A','alt','post_roll','post_excess','post_age','future']
h=h.dropna(subset=cols).copy()
assert np.allclose(h.post_roll,h.post_age+h.post_excess)
assert np.allclose(h.C,hist.middle_same_year.reindex(h.index))
h.to_csv(out/'histories.csv',index=False)
results=[]
support=[]
def fit(a,name,model,x,y,ctl):
    d=a[[x,y,*ctl,'code','t']].dropna().copy()
    n=d.code.nunique()
    support.append(dict(sample=name,model=model,x=x,y=y,n=n,windows=len(d)))
    if n<15:return
    X=sm.add_constant(d[[x,*ctl]])
    if model=='calendar':
        X=pd.concat([X.drop(columns='year'),pd.get_dummies(d.t,dtype=float,drop_first=True)],axis=1)
    if model=='within':
        X=pd.concat([X,pd.get_dummies(d.code,dtype=float,drop_first=True)],axis=1)
    if np.linalg.matrix_rank(X.to_numpy())<len(X.columns):return
    f=sm.WLS(d[y],X,weights=1/d.groupby('code').t.transform('size')).fit(cov_type='cluster',cov_kwds={'groups':d.code},use_t=True)
    b=f.params[x]
    se=f.bse[x]
    crit=t.ppf(.975,n-1)*se
    results.append(dict(sample=name,model=model,x=x,y=y,n=n,windows=len(d),estimate=b,lo=b-crit,hi=b+crit,p=2*t.sf(abs(b/se),n-1)))
base=['prev_completion','baseline','before','Cprev','middle_age','prior_age','year']
for name,a in [('pause',h[h.treated]),('continued',h[~h.treated]),('all',h)]:
    for model in ['main','calendar','within']:
        for y in ['post_roll','post_age','post_excess','future','grew']:
            fit(a,name,model,'C',y,base+['A'])
    for y in ['post_roll','post_excess','future','grew']:
        fit(a,name,'pool','pool',y,base)
        fit(a,name,'resident','C',y,base+['post_age'])
        fit(a,name,'alternate','C',y,base+['alt'])
        fit(a,name,'lower age','lower_pool',y,base)
        fit(a,name,'lower age separate','C',y,base+['Lage'])
        fit(a,name,'one year gap','Cgap',y,['Cgap_base','baseline','before','Cgap_prev','middle_age','prior_age','year','A'])
    for y in ['post_roll','post_age','post_excess','future']:
        fit(a,name,'age component','Lage',y,base+['C'])
        fit(a[a.reported],name,'reported dates','lower_pool',y,base)
        if y=='post_age':
            fit(a,name,'lower age','lower_pool',y,base)
    fit(a,name,'reverse','change','Cpost',base+['C','A'])
    fit(a,name,'reverse prior','before','Cpost',['prev_completion','prior_baseline','C','Cprev','middle_age','prior_age','year','A'])
    fit(a,name,'placebo','C','before',['prior_baseline','Cprev','Cearly','prior_age','earlyage','earlyrate','year','A'])
    for label,z in [('verified',a[a.verified]),('clean',a[a.clean]),('first',a[a['first']])]:
        for y in ['post_roll','future','post_excess']:
            fit(z,name,label,'C',y,base+['A'])
scores=pd.DataFrame(results)
for name in ['pause','continued','all']:
    for model in ['main','calendar','within']:
        rows=scores.query("sample==@name and model==@model").set_index('y')
        if len(rows):assert np.isclose(rows.loc['post_roll','estimate'],rows.loc['post_excess','estimate']+rows.loc['post_age','estimate'])
forecasts=[]
for name,a in [('pause',h[h.treated]),('continued',h[~h.treated]),('all',h)]:
    a=a.copy()
    a['fold']=a.code.map({k:i%5 for i,k in enumerate(sorted(a.code.unique()))})
    f=[]
    for (yr,fold),test in a.groupby(['t','fold']):
        train=a[(a.t+3<yr)&(a.fold!=fold)]
        if train.code.nunique()<15:continue
        assert not set(train.code)&set(test.code)
        assert train.t.max()+3<yr
        z=test.copy()
        z['train_end']=train.t.max()+3
        for target in ['post_roll','future','post_excess']:
            for model,keys in [('base',base+['A']),('added',base+['A','C']),('lower_age',base+['Lage']),('lower_pool',base+['lower_pool']),('both',base+['Lage','C'])]:
                mu=train[keys].mean()
                sd=train[keys].std(ddof=0).replace(0,1)
                X=((train[keys]-mu)/sd).to_numpy()
                y=train[target]
                beta=np.linalg.solve(X.T@X+np.eye(len(keys)),X.T@(y-y.mean()))
                z[model+'_'+target]=y.mean()+((test[keys]-mu)/sd).to_numpy()@beta
        f.append(z)
    if not f:continue
    f=pd.concat(f).assign(sample=name)
    forecasts.append(f)
    for y in ['post_roll','future','post_excess']:
      for benchmark,alternative in [('base','added'),('lower_age','lower_pool'),('lower_age','both'),('added','both')]:
        a=pd.DataFrame(dict(code=f.code,old=(f[y]-f[benchmark+'_'+y])**2,new=(f[y]-f[alternative+'_'+y])**2)).groupby('code').mean()
        n=len(a)
        diff=a.old-a.new
        crit=t.ppf(.975,n-1)*diff.sem()
        results.append(dict(sample=name,model='forecast' if benchmark=='base' else 'forecast '+alternative+' vs '+benchmark,x='C' if benchmark=='base' else alternative,y=y,n=n,windows=len(f),estimate=diff.mean(),lo=diff.mean()-crit,hi=diff.mean()+crit,p=2*t.sf(abs(diff.mean()/diff.sem()),n-1),improved=(diff>0).sum(),improvement=100*diff.mean()/a.old.mean()))
scores=pd.DataFrame(results)
scores['holm']=multipletests(scores.p,method='holm')[1]
scores.to_csv(out/'estimates.csv',index=False)
pd.DataFrame(support).to_csv(out/'support.csv',index=False)
pd.concat(forecasts).to_csv(out/'forecasts.csv',index=False)
print(scores.query("sample=='pause' and model in ['main','forecast','reverse','placebo']")[['model','x','y','n','windows','estimate','lo','hi','holm','improvement']].round(3).to_string(index=False))
print(len(scores),scores.holm.lt(.05).sum())
