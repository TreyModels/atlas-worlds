"""Compare pupil counts, teacher growth, ownership and credentials."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'windows.csv.gz')
outcomes=[]
estimates=[]
checks=[]
predictions=[]
def means(z,name,fields):
    x=z.dropna(subset=fields)
    if x.empty:return
    g=x.groupby('code')[fields].mean()
    v=g.mean()
    outcomes.append(dict(edition=x.edition.iloc[0],stage=x.stage.iloc[0],group=name,n=len(g),windows=len(x),**v.to_dict()))
def fit(z,tag,y,controls,terms,scale=1):
    x=z.dropna(subset=[y,*controls,*terms]).copy()
    n=x.code.nunique()
    if n<8:return
    a=sm.add_constant(x[controls+terms])
    w=1/x.groupby('code').year.transform('size')
    f=sm.WLS(x[y],a,weights=w).fit(cov_type='cluster',cov_kwds={'groups':x.code},use_t=True)
    for key in terms:
        value=f.params[key]*scale
        se=f.bse[key]*scale
        lim=t.ppf(.975,n-1)*se
        estimates.append(dict(edition=x.edition.iloc[0],stage=x.stage.iloc[0],sample=tag,outcome=y,term=key,systems=n,windows=len(x),estimate=value,lo=value-lim,hi=value+lim,p=2*t.sf(abs(value/se),n-1)))
def score(z,tag,y):
    fields=['year','ptr0','net0','gross0','log_age','log_roll','log_age_count']
    x=z.dropna(subset=fields+[y]).copy()
    v=np.column_stack([np.ones(len(x)),x[fields].to_numpy()])
    truth=x[y].to_numpy()
    def predicted(cols):
        estimates=np.zeros(len(x))
        for country in x.code.unique():
            test=x.code.eq(country).to_numpy()
            weights=(1/x[~test].groupby('code').year.transform('size')).to_numpy()**.5
            a=v[:,cols]
            b=np.linalg.lstsq(a[~test]*weights[:,None],truth[~test]*weights,rcond=None)[0]
            estimates[test]=a[test]@b
        return estimates
    a={'base':[0,1,2,3,4,5],'level':[0,1,2,3,4,5,6],'any':[0,1,2,3,4,5,7],'both':[0,1,2,3,4,5,6,7]}
    p=pd.DataFrame({k:predicted(v) for k,v in a.items()})
    p['observed']=truth
    p['country']=x.code.to_numpy()
    p['year']=x.year.to_numpy()
    predictions.append(p.assign(edition=x.edition.iloc[0],stage=x.stage.iloc[0],sample=tag,outcome=y))
    loss=p[list(a)].sub(truth,axis=0).pow(2).groupby(p.country).mean()
    for k in ['level','any','base']:
        diff=loss[k]-loss.both
        n=len(loss)
        ci=t.ppf(.975,n-1)*diff.sem()
        checks.append(dict(edition=x.edition.iloc[0],stage=x.stage.iloc[0],sample=tag,outcome=y,benchmark=k,n=n,windows=len(x),mse=loss[k].mean(),both=loss.both.mean(),gain=100*diff.mean()/loss[k].mean(),lo=diff.mean()-ci,hi=diff.mean()+ci,wins=(diff>0).sum()))
direct=['log_roll','log_age_count','log_staff','log_ptr','teacher_grows','ptr_down','count_age_count','count_roll','count_staff','dnet','dgross']
for (ed,stage),z in d.groupby(['edition','stage']):
    samples={'all':z,'common':z[z.both],'clean':z[z.clean],'flat':z[z.age_flat],'normal':z[~z.extreme],'flat normal':z[z.age_flat&~z.extreme],'pause':z[z.pause],'original':z[z.original],'years':z[z.years]}
    controls=['year','ptr0','net0','gross0','log_age']
    for tag,g in samples.items():
        if not len(g):continue
        means(g,tag,direct)
        means(g[g.gain],tag+' gain',direct)
        means(g[g.flat_net],tag+' stable',direct)
        means(g[g.rise&g.any_grows],tag+' both grow',direct)
        means(g[g.rise&~g.any_grows],tag+' roll only',direct)
        means(g[~g.rise&g.any_grows],tag+' only age count grows',direct)
        fit(g,tag,'log_staff',controls,['log_roll','log_age_count'],10)
        fit(g,tag,'log_ptr',controls,['log_roll','log_age_count'],10)
        if tag in ['all','clean','normal','common']:
            score(g,tag,'log_staff')
        for group,m in [('all',g),('gain',g[g.gain]),('both grow',g[g.rise&g.any_grows]),('roll only',g[g.rise&~g.any_grows])]:
            x=m[m.ownership]
            means(x,tag+' '+group+' institutions',['count_roll','count_private_count','count_public_count','dprivate','log_staff','log_ptr','dnet','count_age_count'])
            means(m[m.verified_prof],tag+' '+group+' credentials',['log_staff','log_roll','log_ptr','log_qualified_count','dprof','qualified_grows','prof_lower','count_staff','count_qualified','count_unqualified'])
    if stage=='lower':means(z[z.years],'repeaters',direct+['prepeat','pnonrepeat'])
    for tag,g in [('timing',z[z.stable_timing]),('timing normal',z[z.stable_timing&~z.extreme])]:
        for y in ['log_staff_before','log_staff','log_staff_after']:
            fit(g,tag,y,controls,['log_roll','log_age_count'],10)
        fit(g,tag+' adjusted','log_staff_after',controls+['log_staff_before','log_staff','log_roll_before','log_any_before'],['log_roll','log_age_count'],10)
        score(g,tag,'log_staff_after')
    for tag,g in [('institutions',z[z.ownership]),('institutions clean',z[z.ownership_clean]),('credentials',z[z.verified_prof])]:
        if len(g)==0:continue
        for y in ['dprivate','count_private_count','count_public_count'] if tag.startswith('institutions') else ['dprof','log_qualified_count']:
            fit(g,tag,y,controls,['log_roll','log_age_count'],10)
r=pd.DataFrame(outcomes)
r.to_csv(out/'means.csv',index=False)
e=pd.DataFrame(estimates)
keep=e.edition.eq('nov')&e['sample'].eq('all')&e.outcome.eq('log_staff')
e.loc[keep,'holm']=multipletests(e.loc[keep,'p'],method='holm')[1]
e.to_csv(out/'estimates.csv',index=False)
pd.DataFrame(checks).to_csv(out/'scores.csv',index=False)
pd.concat(predictions,ignore_index=True).to_csv(out/'predictions.csv.gz',index=False,compression={'method':'gzip','mtime':0})
print(e.loc[keep,['stage','term','systems','windows','estimate','lo','hi','holm']].round(3).to_string(index=False))
print(pd.DataFrame(checks).query("edition=='nov' and sample=='all'")[['stage','benchmark','gain','wins','n']].round(2).to_string(index=False))
