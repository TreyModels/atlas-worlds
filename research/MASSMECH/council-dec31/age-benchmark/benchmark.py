"""From research/MASSMECH, construct age-specific histories without a pause restriction."""
from pathlib import Path
import numpy as np
import sys, zipfile
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
base=Path(__file__).resolve().parent
november='--november' in sys.argv
out=base/'november' if november else base
out.mkdir(exist_ok=True)
src=base.parent/'age-attendance'
v=pd.read_csv(src/'source.csv.gz',keep_default_na=False)
values=v.pivot(index=['code','year'],columns='item',values='value').sort_index()
s=pd.read_csv('did-economy/structure.csv').set_index(['code','year','stage']).sort_index()
if november:
    raw=Path.home()/'overnight-research-local/entry-validation/opri-tail'
    items=['NERT.2.CP','OFST.2.CP','SAP.2','999975','999976','NERT.3.CP','OFST.3.CP','SAP.3','999977','999978']
    with zipfile.ZipFile(raw) as z:
        data=[]
        for m in pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),chunksize=200000,dtype=str,keep_default_na=False):
            data.append(m[m.INDICATOR_ID.isin(items)&m.YEAR.astype(int).between(1998,2024)])
    archive=pd.concat(data)
    values=archive.assign(VALUE=pd.to_numeric(archive.VALUE),YEAR=archive.YEAR.astype(int)).pivot(index=['COUNTRY_ID','YEAR'],columns='INDICATOR_ID',values='VALUE')
    values.index.names=['code','year']
    s=pd.concat([values[[entry,duration]].rename(columns={entry:'entry',duration:'duration'}).assign(stage=stage) for stage,entry,duration in [('lower','999975','999976'),('upper','999977','999978')]]).set_index('stage',append=True)
assert values.index.is_unique and s.index.is_unique
h=pd.read_csv(src/'histories.csv.gz').query("stage=='upper' and pause==1 and main")
assert len(h)==112 and h.code.nunique()==58
target=h[['code','t','net0','after_net']].rename(columns={'net0':'actual0','after_net':'actual_gain'})
def histories(stage,j):
    a=values.reset_index()[['code','year']].rename(columns={'year':'t'})
    rates=values[f'NERT.{j}.CP']
    ratio=100*values[f'OFST.{j}.CP']/values[f'SAP.{j}']
    rates=rates.where(rates.between(0,100)&(rates+ratio-100).abs().le(.01))
    def at(ser,k):
        return ser.reindex(pd.MultiIndex.from_arrays([a.code,a.t+k])).to_numpy()
    for k in [-6,-3,0,3]:
        a[f'net{k}']=at(rates,k)
    a['prior']=a.net0-a['net-3']
    a['earlier']=a['net-3']-a['net-6']
    a['gain']=a.net3-a.net0
    z=s.xs(stage,level='stage')
    a['stable']=True
    a['short']=True
    for k in range(-6,4):
        for col in ['entry','duration']:
            eq=(at(z[col],k)==at(z[col],0))&np.isfinite(at(z[col],0))
            a['stable'] &= eq
            if k>=-3:a['short'] &= eq
    a['short'] &= a[['net0','prior','gain']].notna().all(axis=1)
    a['stable'] &= a.short&a.earlier.notna()
    a['stage']=stage
    a['target']=a.set_index(['code','t']).index.isin(target.set_index(['code','t']).index)
    return a[a.short]
panel=pd.concat([histories('lower',2),histories('upper',3)],ignore_index=True)
panel.to_csv(out/'histories.csv.gz',index=False,compression={'method':'gzip','mtime':0})
assert not panel.duplicated(['code','t','stage']).any()
u=panel.query('target and stable and stage=="upper"').merge(target,on=['code','t'],validate='1:1')
if not november:
    assert len(u)==112 and np.allclose(u.net0,u.actual0) and np.allclose(u.gain,u.actual_gain)
print(panel.groupby(['stage','stable','target']).agg(n=('code','nunique'),m=('t','size')))
print(panel.query('stable and not target').groupby('stage').agg(n=('code','nunique'),m=('t','size')))
def select(data,mode):
    a=data[data.target].reset_index(drop=True)
    b=data[~data.code.isin(target.code)].reset_index(drop=True) if mode!='other' else data.reset_index(drop=True)
    tolerances={'net0':3 if mode=='tight' else 5,'t':3}
    if mode!='level':tolerances['prior']=5
    if mode not in ['level','short']:tolerances['earlier']=5
    distance=np.zeros((len(a),len(b)))
    valid=a.code.to_numpy()[:,None]!=b.code.to_numpy()[None,:]
    for field,limit in tolerances.items():
        x=(a[field].to_numpy()[:,None]-b[field].to_numpy()[None,:])/limit
        valid &= abs(x)<=1
        distance+=x*x
    missing=np.full((len(a),len(a)),1000.)
    cost=np.column_stack([np.where(valid,distance,2000.),missing])
    i,j=linear_sum_assignment(cost)
    eligible=j<len(b)
    q=a.iloc[i[eligible]].reset_index(drop=True)
    c=b.iloc[j[eligible]].reset_index(drop=True)
    assert not c.duplicated(['code','t']).any() and (q.code!=c.code).all()
    r=pd.concat([q,c[['code','t','net0','prior','earlier','gain']].add_prefix('ctrl_')],axis=1)
    r['mode']=mode
    r['pred']=r.ctrl_gain
    r['resid']=r.gain-r.pred
    r['above']=100*(r.resid>0)
    r['distance']=distance[i[eligible],j[eligible]]
    return r
matches=[]
for stage in ['upper','lower']:
    for mode in ['main','tight','level','short','other']:
        data=panel.query("stage==@stage and (stable or @mode=='short')")
        matches.append(select(data,mode))
matches=pd.concat(matches,ignore_index=True)
matches.to_csv(out/'matches.csv',index=False)
print(matches.groupby(['mode','stage']).agg(windows=('code','size'),systems=('code','nunique'),donors=('ctrl_code','nunique')).to_string())
def fits(d,mode):
    z=d.copy()
    X=pd.DataFrame({'const':1.,'net':z.net0})
    for k in [60,80,95]:X['spline'+str(k)]=(z.net0-k).clip(lower=0)
    if mode!='level':X['prior']=z.prior
    if mode not in ['level','short']:X['earlier']=z.earlier
    X=pd.concat([X,pd.get_dummies(z.t,drop_first=True,dtype=float)],axis=1)
    arr=X.to_numpy()
    y=z.gain.to_numpy()
    pieces=[]
    for code in target.code.unique():
        test=(z.code==code)&z.target
        if not test.any():continue
        learn=z.code!=code
        weights=(1/z[learn].groupby('code').t.transform('size')).to_numpy()**.5
        beta=np.linalg.lstsq(arr[learn]*weights[:,None],y[learn]*weights,rcond=None)[0]
        saved=z[test].copy()
        saved['pred']=arr[test]@beta
        pieces.append(saved)
    q=pd.concat(pieces,ignore_index=True)
    q['mode']='fit_'+mode
    q['resid']=q.gain-q.pred
    q['above']=100*(q.resid>0)
    return q
models=[]
for mode in ['full','level','short','pooled']:
    d=panel if mode=='short' else panel[panel.stable]
    if mode=='pooled':models.append(fits(d,mode))
    else:
        for stage,g in d.groupby('stage'):models.append(fits(g,mode))
models=pd.concat(models,ignore_index=True)
models.to_csv(out/'model.csv',index=False)
def ranks(data):
    rows=[]
    for row in data[data.target].itertuples():
        peers=data[(data.code!=row.code)&(data.t-row.t).abs().le(3)&(data.net0-row.net0).abs().le(5)&(data.prior-row.prior).abs().le(5)&(data.earlier-row.earlier).abs().le(5)]
        if len(peers)==0:continue
        p=peers.groupby('code').gain.mean()
        rows.append(dict(stage=row.stage,code=row.code,t=row.t,net0=row.net0,gain=row.gain,peers=len(p),pred=p.mean(),rank=100*((p<row.gain).sum()+.5*(p==row.gain).sum())/len(p)))
    return pd.DataFrame(rows)
peers=pd.concat([ranks(g) for _,g in panel[panel.stable].groupby('stage')],ignore_index=True)
peers.to_csv(out/'ranks.csv',index=False)
all_results=pd.concat([models,matches],ignore_index=True)
def report(g,mode,stage,subset):
    agg=g.groupby('code')[['gain','pred','resid','above']].mean()
    n=len(agg)
    if n<2:return
    sigma=agg.resid.sem()
    uncertainty=t.ppf(.975,n-1)*sigma
    return dict(mode=mode,stage=stage,subset=subset,systems=n,windows=len(g),**agg.mean().to_dict(),lo=agg.resid.mean()-uncertainty,hi=agg.resid.mean()+uncertainty,p=2*t.sf(abs(agg.resid.mean()/sigma),n-1))
summary=[]
pairs=[]
for mode,g in all_results.groupby('mode'):
    up=g[g.stage=='upper']
    lo=g[g.stage=='lower']
    p=up.merge(lo,on=['code','t'],suffixes=('_U','_L'),validate='1:1')
    p['mode']=mode
    p['net0']=p.net0_U
    for k in ['gain','pred','resid']:
        p[k]=p[k+'_U']-p[k+'_L']
    p['above']=100*(p.resid>0)
    pairs.append(p)
    for group,df in [('upper',up),('lower',lo),('gap',p)]:
        for subset,z in [('all',df),('below 80',df[df.net0<80]),('at least 80',df[df.net0>=80])]:
            row=report(z,mode,group,subset)
            if row:summary.append(row)
pd.concat(pairs,ignore_index=True).to_csv(out/'pairs.csv',index=False)
result=pd.DataFrame(summary)
primary=result['mode'].isin(['main','fit_full'])&result.stage.isin(['upper','gap'])&result.subset.eq('all')
result.loc[primary,'holm']=multipletests(result.loc[primary,'p'],method='holm')[1]
result.to_csv(out/'results.csv',index=False)
print(result.query("subset=='all' and stage in ['upper','gap']")[['mode','stage','systems','windows','gain','pred','resid','lo','hi']].round(2).to_string(index=False))
