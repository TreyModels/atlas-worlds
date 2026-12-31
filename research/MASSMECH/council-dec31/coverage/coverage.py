"""Run from MASSMECH root. Reconstruct the eligibility ladder for school-age birth comparisons."""
from pathlib import Path
import numpy as np,pandas as pd
import statsmodels.api as sm
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
out=Path(__file__).resolve().parent
h=pd.read_csv('did-dec31/pause_windows.csv').query('treated and stage!="tertiary"').copy()
d=pd.read_csv('matrix-dec31/panel.csv.gz').set_index(['country','year']).sort_index()
p=pd.read_csv('trajectories/data/panel.csv.gz').set_index(['code','year','stage']).sort_index()
s=pd.read_csv('did-economy/structure.csv').set_index(['code','year','stage']).sort_index()
income=pd.read_csv('did-economy/income.csv').set_index('iso_code').income_group
v=pd.read_csv('council-dec30/birth_clock/histories.csv').set_index(['code','stage'])
b=pd.read_csv('eight-studies/04/data/births.csv').set_index(['code','year']).Births
assert d.index.is_unique and p.index.is_unique and s.index.is_unique and v.index.is_unique and b.index.is_unique
assert not h.duplicated(['code','stage','t']).any()
groups=[]
for stage,j in [('primary',1),('lower',2),('upper',3)]:
    x=h[h.stage==stage].copy()
    def at(series,gap):
        return series.reindex(pd.MultiIndex.from_arrays([x.code,x.t+gap])).to_numpy()
    a=p.xs(stage,level='stage')
    z=s.xs(stage,level='stage')
    x['income']=x.code.map(income)
    x['maturity']=pd.cut(x.baseline+x.change,[-np.inf,50,80,np.inf],labels=['below 50','50 to 79','80 or more'],right=False)
    x['verified_code']=x.code.isin(v.query('stage==@j and verified==1 and verified_offset==0').index.get_level_values(0))
    x['calendar']=x.t.between(2006,2016)
    x['excess']=x.roll-x.age
    x['gross0']=x.baseline+x.change
    x['gross3']=x.gross0+x.future
    x['entry']=at(z.entry,0)
    x['duration']=at(z.duration,0)
    x['age_early']=at(d[stage+'_age'],-3)-at(d[stage+'_age'],-6)
    x['age_prior']=at(d[stage+'_age'],0)-at(d[stage+'_age'],-3)
    x['roll_early']=at(d[stage+'_pupils'],-3)-at(d[stage+'_pupils'],-6)
    x['roll_prior']=at(d[stage+'_pupils'],0)-at(d[stage+'_pupils'],-3)
    x['rate_early']=100*np.log(x.baseline/(x.baseline-x.before))
    x['roll0']=at(a.roll,0)
    x['roll3']=at(a.roll,3)
    x['age0']=at(a.age,0)
    x['age3']=at(a.age,3)
    x['private0']=at(d[stage+'_private'],0)/100
    x['private3']=at(d[stage+'_private'],3)/100
    x['private_count']=100*(x.roll3*x.private3-x.roll0*x.private0)/x.age0
    x['other_count']=100*(x.roll3*(1-x.private3)-x.roll0*(1-x.private0))/x.age0
    x['count_change']=100*(x.roll3-x.roll0)/x.age0
    x['private_share']=100*(x.private3-x.private0)
    x['prior_complete']=True
    for j0 in [-6,-3,0,3]:
        for k in ['pupils','age','gross']:
            x['prior_complete'] &= np.isfinite(at(d[stage+'_'+k],j0))
    x['stable']=True
    for j0 in range(-6,4):
        for k in ['entry','duration']:
            x['stable'] &= (at(z[k],j0)==x[k])
    x['eligible']=x.calendar&x.prior_complete&x.stable
    x['verified']=x.eligible&x.verified_code
    x['roll_jump']=np.nan
    for j0 in [1,2,3]:
        leap=100*np.log(at(a.roll,j0)/at(a.roll,j0-1))
        x['roll_jump']=np.fmax(x.roll_jump,abs(leap))
    x['jump_review']=x.roll_jump>100*np.log(1.25)
    x['birth_change']=np.nan
    for row in x[x.verified].itertuples():
        latest=int(row.t-row.entry-1)
        years=list(range(latest-int(row.duration)+1,latest+1))
        a0=sum(b.loc[row.code,k] for k in years)
        a1=sum(b.loc[row.code,k+3] for k in years)
        x.loc[row.Index,'birth_change']=100*np.log(a1/a0)
    for variable in ['survey','completion']:
        for lag in [0,4]:
            x[variable+str(lag)]=at(d[stage+'_'+variable],lag+3)-at(d[stage+'_'+variable],lag)
    x['feeder']=at(d['lower_completion' if stage=='upper' else 'primary_completion'],0)
    x['feeder_group']=pd.cut(x.feeder,[-np.inf,50,80,np.inf],labels=['below 50','50 to 79','80 or more'],right=False)
    x['age_direction']=np.where(x.age>0,'rising','flat or falling')
    x['up']=100*(x.roll>0)
    shares=x.private_count.notna()
    assert np.allclose((x.private_count+x.other_count)[shares],x.count_change[shares])
    assert np.allclose(100*np.log(x.gross3/x.gross0),x.excess)
    groups.append(x)
a=pd.concat(groups,ignore_index=True)
a.to_csv(out/'cases.csv',index=False)
assert a.query('stage=="upper" and verified').code.nunique()==17
assert a.query('stage=="upper" and verified').shape[0]==30
summary=[]
comparison=[]
leave=[]
def summarize(z,stage,kind,key,fields):
    if len(z)==0:return
    z=z.dropna(subset=fields)
    if len(z)==0:return
    levels=z.groupby('code')[fields].mean()
    summary.append(dict(stage=stage,kind=kind,group=key,n=len(levels),windows=len(z),**levels.mean().to_dict()))
for stage,x in a.groupby('stage'):
    fields=['roll','age','excess','future','up','gross0','before','change']
    for key,z in [('all',x),('calendar',x[x.calendar]),('complete',x[x.calendar&x.prior_complete]),('eligible',x[x.eligible]),('verified',x[x.verified]),('other',x[x.eligible&~x.verified]),('clean',x[x.clean]),('verified clean',x[x.verified&x.clean]),('not verified',x[~x.verified_code]),('verified code',x[x.verified_code])]:
        summarize(z,stage,'sample',key,fields)
    for key,z in [('all',x),('verified',x[x.verified]),('other',x[x.eligible&~x.verified])]:
        summarize(z[~z.jump_review],stage,'without large annual changes',key,fields)
        summarize(z[z.code!='MOZ'],stage,'without Mozambique',key,fields)
        summarize(z[z.code!='MOZ'],stage,'private without Mozambique',key,['private_count','other_count','count_change','private_share','roll','age','excess'])
    for k in ['income','maturity','age_direction','feeder_group']:
        if k=='feeder_group' and stage!='upper':continue
        for label,g in x.groupby(k,observed=True):
            summarize(g,stage,k,label,fields)
            summarize(g[g.verified],stage,k+' verified',label,fields)
    for label,z in [('all',x),('verified',x[x.verified]),('clean',x[x.clean])]:
        summarize(z,stage,'private',label,['private_count','other_count','count_change','private_share','roll','age','excess'])
        for lag in [0,4]:
            summarize(z,stage,'completion '+str(lag),label,['survey'+str(lag),'completion'+str(lag),'roll','age','excess','future'])
    summarize(x[x.verified],stage,'births','verified',['birth_change','roll','age','excess','future'])
    for code in ['MOZ','LBN']:
        summarize(x[x.verified & (x.code!=code)],stage,'births','without '+code,['birth_change','roll','age','excess','future'])
    for key,z in [('all',x),('verified',x[x.verified]),('clean',x[x.clean])]:
        g=z.groupby('code')[['roll','age','excess','future']].mean()
        for code,r in g.iterrows():
            leave.append(dict(stage=stage,sample=key,code=code,**r.to_dict(),**{'loo_'+k:v for k,v in g.drop(code).mean().items()}))
    q=x[x.eligible].copy()
    q['exposure']=q.verified.astype(float)
    q['year']=q.t-q.t.mean()
    for outcome,prior in [('roll','roll_early'),('excess','rate_early')]:
        for spec,ctl in [('unadjusted',[]),('adjusted',['year','gross0','log_income','before','age_early','age_prior']),('earlier',[])]:
            y=prior if spec=='earlier' else outcome
            z=q.dropna(subset=[y,*ctl]).copy()
            n=z.code.nunique()
            nt=z[z.verified].code.nunique()
            nc=z[~z.verified].code.nunique()
            if min(nt,nc)<6:continue
            X=sm.add_constant(z[['exposure',*ctl]])
            fit=sm.WLS(z[y],X,weights=1/z.groupby('code').t.transform('size')).fit(cov_type='cluster',cov_kwds={'groups':z.code},use_t=True)
            beta=fit.params.exposure
            se=fit.bse.exposure
            crit=t.ppf(.975,n-1)*se
            comparison.append(dict(stage=stage,outcome=y,spec=spec,verified=nt,other=nc,windows=len(z),estimate=beta,lo=beta-crit,hi=beta+crit,p=2*t.sf(abs(beta/se),n-1)))
r=pd.DataFrame(comparison)
ok=r.spec!='earlier'
r.loc[ok,'holm']=multipletests(r.loc[ok,'p'],method='holm')[1]
r.to_csv(out/'gaps.csv',index=False)
pd.DataFrame(leave).to_csv(out/'influence.csv',index=False)
smry=pd.DataFrame(summary)
smry.to_csv(out/'summary.csv',index=False)
print(smry.query("stage=='upper' and kind=='sample'")[['group','n','windows','roll','age','excess','future']].round(2).to_string(index=False))
print(r.query("stage=='upper'").round(3).to_string(index=False))
