"""Run from the MASSMECH root. All comparisons use aligned observations by school system."""
from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import t
from statsmodels.stats.multitest import multipletests

out=Path(__file__).resolve().parent
d=pd.read_csv('matrix-dec31/panel.csv.gz').set_index(['country','year']).sort_index()
assert d.index.is_unique
p=pd.read_csv('did-dec31/pause_windows.csv').rename(columns={'t':'year'}).set_index(['code','year','stage'])
assert p.index.is_unique
calendar=pd.read_csv('council-dec30/birth_clock/calendar.csv')
h=pd.read_csv('council-dec30/birth_clock/histories.csv').query('verified==1 and verified_offset==0')
c=calendar.merge(h[['code','stage']],on=['code','stage'],validate='m:1')
assert c.groupby(['code','stage']).size().eq(20).all()
assert c.groupby(['code','stage'])[['entry','duration']].nunique().eq(1).all().all()
b=pd.read_csv('eight-studies/04/data/births.csv').set_index(['code','year']).Births*1000
assert b.index.is_unique

def shift(v,j):return v.groupby(level=0).shift(-j)

def estimate(train,test,keys):
    a=train[keys]
    mu=a.mean()
    scale=a.std(ddof=0).replace(0,1)
    x=((a-mu)/scale).to_numpy()
    y=train.y-train.y.mean()
    coef=np.linalg.solve(x.T@x+np.eye(len(keys)),x.T@y)
    return train.y.mean()+((test[keys]-mu)/scale).to_numpy()@coef

def stock(code,t,entry,duration,offset):
    age=int(entry)+offset
    before=set(range(t-age-int(duration)+1,t-age+1))
    after={y+3 for y in before}
    assert max(after)<t
    def total(years):return sum(b.loc[code,y] for y in years)
    start=total(before)
    end=total(after)
    enter=total(after-before)
    leave=total(before-after)
    assert np.isclose(end-start,enter-leave)
    return start,end,enter,leave,max(after)

def compare(w,new,old):
    a=pd.DataFrame({'code':w.code,'new':(w.y-w[new])**2,'old':(w.y-w[old])**2}).groupby('code').mean()
    x=a.old-a.new
    n=len(x)
    diff=x.mean()
    q=t.ppf(.975,n-1)*x.sem()
    leave=100*(1-(a.new.sum()-a.new)/(a.old.sum()-a.old))
    return dict(new=new,old=old,systems=n,windows=len(w),improved=(x>0).sum(),base_mse=a.old.mean(),new_mse=a.new.mean(),improvement=100*diff/a.old.mean(),difference=diff,lo=diff-q,hi=diff+q,p=2*t.sf(abs(diff/x.sem()),n-1),leave_min=leave.min(),leave_max=leave.max())

cov=[]
scored=[]
full=[]
scores=[]
for stage,k in [('primary',1),('lower',2),('upper',3)]:
    q=c[c.stage==k].set_index(['code','year']).sort_index()
    z=q[['entry','duration','residents']].copy()
    z['age']=np.log(q.residents)
    z['roll']=d[stage+'_pupils']/100
    z['gross']=d[stage+'_gross']
    z['teachers']=d[stage+'_teachers']/100
    z['pause']=p.xs(stage,level='stage').treated
    z['age_prior']=z.age-shift(z.age,-3)
    z['roll_prior']=z.roll-shift(z.roll,-3)
    z['age_change']=shift(z.age,3)-z.age
    for series,offset in [('jan',1),('alt',0)]:
        values=[stock(code,t,row.entry,row.duration,offset) for (code,t),row in z.iterrows()]
        names=[series+'_'+name for name in ['initial','final','in','out','last_birth']]
        z[names]=pd.DataFrame(values,index=z.index)
        z[series]=np.log(z[series+'_final']/z[series+'_initial'])
    for outcome in ['roll']+(['teachers'] if stage=='primary' else []):
        a=z.copy()
        a['y']=shift(a[outcome],3)-a[outcome]
        a['early']=shift(a[outcome],-3)-shift(a[outcome],-6)
        a['prior']=a[outcome]-shift(a[outcome],-3)
        a['stage']=stage
        a['outcome']=outcome
        a['year0']=a.index.get_level_values(1)
        complete=a[[outcome,'age','gross','roll']].notna().all(axis=1)
        valid=complete&shift(complete,-6)&shift(complete,-3)&shift(complete,3)
        a=a[valid].reset_index()
        assert (a.alt_last_birth<a.year).all() and (a.jan_last_birth<a.year).all()
        a['fold']=a.code.map({c:i%5 for i,c in enumerate(sorted(a.code.unique()))})
        full.append(a)
        cov.append(dict(stage=stage,outcome=outcome,sample='eligible',windows=len(a),systems=a.code.nunique(),start=a.year.min(),end=a.year.max()))
        base=['age','roll','age_prior','roll_prior','early']
        if outcome=='teachers':base+=['teachers','prior']
        pieces=[]
        for (year,fold),test in a.groupby(['year','fold']):
            train=a[(a.year+3<year)&(a.fold!=fold)]
            if train.code.nunique()<15:continue
            assert not set(train.code)&set(test.code)
            pred=test.copy()
            pred['end_train']=train.year.max()+3
            pred['base']=estimate(train,test,base)
            pred['jan_model']=estimate(train,test,base+['jan'])
            pred['alt_model']=estimate(train,test,base+['alt'])
            pred['flat']=0
            pieces.append(pred)
        if not pieces:continue
        w=pd.concat(pieces)
        cov.append(dict(stage=stage,outcome=outcome,sample='scored',windows=len(w),systems=w.code.nunique(),start=w.year.min(),end=w.year.max()))
        scored.append(w)
        if w.code.nunique()<10:continue
        for new,old in [('jan_model','base'),('alt_model','base'),('jan_model','alt_model')]:
            scores.append(dict(stage=stage,outcome=outcome,**compare(w,new,old)))
scores=pd.DataFrame(scores)
scores['holm']=multipletests(scores.p,method='holm')[1]
wide=pd.concat(full,ignore_index=True)
f=pd.concat(scored,ignore_index=True)
assert (f.end_train<f.year).all()
assert not f.duplicated(['code','year','stage','outcome']).any()
checks=[]
for (stage,outcome),a in wide.groupby(['stage','outcome']):
    samples=[('all',a)]
    if stage=='primary':samples.append(('age six',a[a.entry==6]))
    if outcome=='roll':samples.append(('after pause',a[a.pause==True]))
    for label,w in samples:
        for k in ['jan','alt','age_change']:
            x=w.copy()
            x['match']=np.sign(w[k]).eq(np.sign(w.y)).astype(float)
            x['err']=(w[k]-w.y)**2
            x['prior_err']=(w[k]-w.early)**2
            x['flat']=w.y**2
            x['early_flat']=w.early**2
            x['count']=np.exp(w.roll)*np.expm1(w.y)
            x['predicted']=np.exp(w.roll)*np.expm1(w[k])
            x['growth']=100*w.y
            x['expected']=100*w[k]
            x['residual']=100*(w.y-w[k])
            stats=x.groupby('code')[['match','err','prior_err','flat','early_flat','growth','expected','residual']].mean().mean()
            checks.append(dict(stage=stage,outcome=outcome,sample=label,measure=k,windows=len(x),systems=x.code.nunique(),flat_count=(x.y==0).sum(),match=100*stats['match'],improvement=100*(1-stats.err/stats.flat),earlier_improvement=100*(1-stats.prior_err/stats.early_flat),growth=stats.growth,expected=stats.expected,residual=stats.residual))
for name,df in [('coverage',pd.DataFrame(cov)),('scores',scores),('forecasts',f),('annual',wide),('checks',pd.DataFrame(checks))]:
    df.to_csv(out/(name+'.csv'),index=False)
print(pd.DataFrame(cov).to_string(index=False))
print(scores[['stage','outcome','new','old','systems','improvement','holm']].round(3).to_string(index=False))
