"""Check a first sustained rise in the reconstructed Grade 1 roll. Run from the MASSMECH root."""
from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
out=Path(__file__).resolve().parent
d=pd.read_csv('matrix-dec31/panel.csv.gz').set_index(['country','year']).sort_index().copy()
g=pd.read_csv(out.parent/'alignment'/'grade-series.csv.gz').set_index(['country','year'])
r=pd.read_csv('matrix-dec31/uis.csv').query('INDICATOR_ID=="21500"').set_index(['COUNTRY_ID','YEAR']).VALUE
s=pd.read_csv('matrix-dec31/structure.csv').query('stage=="primary"').set_index(['code','year'])
x=pd.read_csv('four-tests/03/inputs/source.csv.gz').set_index(['code','year'])
def lag(v,j):return v.groupby(level=0).shift(-j)
def log(v):return 100*np.log(v.where(v>0))
def diff(v,a,b):return lag(v,b)-lag(v,a)
d['size']=g.primary_grade1_size
d['first']=np.exp(d['size']/100)-r.reindex(d.index)
d['aggregate']=np.exp(d.primary_nonrepeat/100)
d['other']=log(d['aggregate']-d['first'])
d['entry']=s.entry
d['length']=s.duration
d['entrants']=log(x.primary_age*x.primary_intake/100).reindex(d.index)
assert d.index.is_unique and g.index.is_unique
valid=pd.Series(True,index=d.index)
for j in range(0,4):
    valid &= lag(d.entry,j).eq(d.entry)&lag(d.length,j).eq(d.length)
d['size_change']=diff(d['size'],0,3).where(valid)
d['prior']=diff(d['size'],-3,0).where(lag(valid,-3))
d['future']=diff(d['size'],3,6).where(lag(valid,3))
d['base']=d.primary_nonrepeat
d['early']=diff(d.base,-6,-3)
d['before']=diff(d.base,-3,0).where(lag(valid,-3))
d['after']=diff(d.base,3,6).where(lag(valid,3))
d['nonrepeaters_g1']=log(d['first'])
d['other_members']=d['aggregate']-d['first']
bad=d[(d.other_members<=0)|(d['first']<=0)]
print('invalid',len(bad),'complete totals',d.other_members.count())
d['other']=d['other'].where(d['first']>0)
d['nonrepeaters_g1']=d['nonrepeaters_g1'].where(d.other_members>0)
rows=[]
pairs=[]
support=[]
def fit(z,spec,k,kind,unit):
    z=z.dropna(subset=['arm','y']).copy()
    z=z[z.groupby('year').arm.transform('nunique')==2]
    e=z[z.arm==1].copy()
    c=z[z.arm==0].copy()
    n=e.country.nunique()
    m=c.country.nunique()
    support.append(dict(spec=spec,outcome=k,kind=kind,treated=n,controls=m,events=len(e),comparisons=len(c)))
    if min(n,m)<5:return
    e['weight']=1/n/e.groupby('country').country.transform('size')
    c['weight']=c.year.map(e.groupby('year').weight.sum())/c.groupby('year').country.transform('size')
    assert np.isclose(e.weight.sum(),1)&np.isclose(c.weight.sum(),1)
    effect=e.y@e.weight-c.y@c.weight
    ref=c.groupby('year').y.mean()
    e['score']=e.weight*(e.y-e.year.map(ref)-effect)
    c['score']=-c.weight*(c.y-c.year.map(ref))
    cluster=pd.concat([e,c]).groupby('country').score.sum()
    se=np.sqrt((cluster**2).sum()*len(cluster)/(len(cluster)-1))
    df=min(n,m)-1
    p=2*t.sf(abs(effect/se),df) if se>1e-10 and min(n,m)>=8 else np.nan
    half=t.ppf(.975,df)*se
    # Reweight and rebuild the calendar comparison for each omission.
    loo=[]
    for omit in cluster.index:
        v=z[z.country!=omit]
        v=v[v.groupby('year').arm.transform('nunique')==2]
        a=v[v.arm==1]
        b=v[v.arm==0]
        if a.empty or b.empty:continue
        y=a.y-a.year.map(b.groupby('year').y.mean())
        loo.append(y.groupby(a.country).mean().mean())
    rows.append(dict(spec=spec,outcome=k,kind=kind,unit=unit,treated=n,controls=m,events=len(e),comparisons=len(c),effect=effect,lo=effect-half,hi=effect+half,p=p,loo_min=min(loo),loo_max=max(loo)))
    pairs.append(pd.concat([e,c]).assign(spec=spec,outcome=k,kind=kind))
for mode in ['sustained','first']:
    event=d.size_change.gt(5)
    if mode=='sustained':event &= d.future.gt(0)
    seen=event.groupby(level=0).cummax().groupby(level=0).shift(1,fill_value=False)
    t0=event&~seen&d.prior.le(5)
    c0=d.size_change.le(0)&~seen&d.prior.le(5)
    if mode=='sustained':c0 &=d.future.notna()
    flag=pd.Series(np.select([t0,c0],[1,0],np.nan),index=d.index)
    if mode=='sustained':
        z=pd.DataFrame(dict(arm=flag,y=d.after,early=d.early,pre=d.before,mid=diff(d.base,0,3).where(valid))).dropna(subset=['arm','pre','mid','y']).reset_index()
        fit(z,'original','total','later','log points')
        fit(z.assign(y=z.pre),'original','total','prior','log points')
        fit(z.assign(y=z.y-z.pre),'original','total','change in growth','log points')
    for label,begin,end in [('original dates',3,6),('disjoint',4,7),('after detection',7,10)]:
        if mode=='first' and label=='after detection':continue
        stable=pd.Series(True,index=d.index)
        for j in range(-6,end+1):
            stable &= lag(d.entry,j).eq(d.entry)&lag(d.length,j).eq(d.length)
        v=pd.DataFrame(dict(arm=flag))
        for k in ['base','other','nonrepeaters_g1','entrants','primary_age']:
            for j,b in [(-6,'early'),(-3,'prior'),(begin,'later')]:
                v[k+'_'+b]=diff(d[k],j,j+3)
        common=[k+'_'+b for k in ['base','other','nonrepeaters_g1','primary_age'] for b in ['early','prior','later']]
        v=v[stable].dropna(subset=['arm']+common).reset_index()
        for k in ['base','other','nonrepeaters_g1','primary_age','entrants']:
            a=v.dropna(subset=[k+'_'+b for b in ['early','prior','later']]).copy()
            a=a[['country','year','arm',k+'_early',k+'_prior',k+'_later']]
            for z,y in [('earlier',a[k+'_early']),('prior',a[k+'_prior']),('later',a[k+'_later']),('earlier difference',a[k+'_prior']-a[k+'_early']),('change in growth',a[k+'_later']-a[k+'_prior'])]:
                fit(a.assign(y=y),mode+' '+label,k,z,'log points')
r=pd.DataFrame(rows)
r['holm']=multipletests(r.p.fillna(1),method='holm')[1]
r.to_csv(out/'results.csv',index=False)
pd.DataFrame(support).to_csv(out/'support.csv',index=False)
pd.concat(pairs).to_csv(out/'windows.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
print(r.query("kind=='later'")[['spec','outcome','treated','controls','effect','lo','hi','holm']].round(3).to_string(index=False))
print(r.query('holm<.05')[['spec','outcome','kind','effect','holm']].round(4).to_string(index=False))
print('tests',len(r),r.p.count())
