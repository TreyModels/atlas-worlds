from pathlib import Path
import numpy as np
import pandas as pd
panel = pd.read_csv('inputs/source.csv.gz').set_index(['code','year'])
columns = ['primary_intake','lower_roll','primary_age','lower_age']
panel = np.log(panel[columns].where(panel[columns] > 0))
assert panel.index.is_unique
folds = {c:i%5 for i,c in enumerate(sorted(panel.index.get_level_values('code').unique()))}
targets = {'1_to_6':(1,6), '0_to_3':(0,3), '0_to_1':(0,1), '0_to_6':(0,6)}
baseline = ['level','trend','age']

def at(series, offset):
    code, year = series.index.to_frame(index=False).to_numpy().T
    return pd.Series(series.to_numpy(), index=pd.MultiIndex.from_arrays([code,year-offset],names=['code','year']))

def predict(train, test, cols):
    center = train[cols].mean()
    scale = train[cols].std(ddof=0).replace(0, 1)
    x = ((train[cols]-center)/scale).to_numpy()
    y = train.target
    beta = np.linalg.solve(x.T @ x + np.eye(len(cols)), x.T @ (y-y.mean()))
    return y.mean()+((test[cols]-center)/scale).to_numpy() @ beta

def forecast(src, dst, start, end):
    age = panel['primary_age' if dst!='lower_roll' else 'lower_age']
    frame = pd.DataFrame(dict(level=panel[dst],trend=panel[dst]-at(panel[dst],-5),
                              age=age-at(age,-5),source=panel[src]-at(panel[src],-5),
                              target=at(panel[dst],end)-at(panel[dst],start))).dropna().reset_index()
    frame['fold'] = frame.code.map(folds)
    pieces = []
    for (year, fold), test in frame.groupby(['year','fold']):
        train = frame[(frame.year+end<=year)&(frame.fold!=fold)]
        if train.code.nunique()<30:
            continue
        part = test[['code','year','fold','target']].copy()
        for name,cols in [('base',baseline),('added',baseline+['source'])]:
            part[name+'_forecast'] = predict(train,test,cols)
            part[name] = (part.target-part[name+'_forecast'])**2
        pieces.append(part)
    return pd.concat(pieces).set_index(['code','year']).sort_index()
# Forecast functions adapted from MASSMECH surplus-motor/timing/check.py
panel['intake_n']=panel.primary_intake+panel.primary_age-np.log(100)
print(panel.count(),panel.reset_index().code.nunique())
scores=pd.read_csv('inputs/scores.csv')
rows=[]
def summarize(d,tag):
    g=d.groupby('code')[['naive','base','added','base_abs','added_abs','naive_abs','base_pct','added_pct']].mean()
    w=g.mean()
    def change(a,b):return (b/a-1)*100
    rng=np.random.default_rng(20261229)
    take=rng.integers(0,len(g),size=(20000,len(g)))
    def sample(k):return g[k].to_numpy()[take].mean(axis=1)
    low,hi=np.quantile(change(sample('base'),sample('added')),[.025/12,1-.025/12])
    alo,ahi=np.quantile(sample('added_abs')-sample('base_abs'),[.025,.975])
    rows.append(dict(spec=tag,n=len(g),origins=len(d),earliest=d.reset_index().year.min(),latest=d.reset_index().year.max(),wins=sum(g.added<g.base),pct=change(w.base,w.added),lo=low,hi=hi,abs_lo=alo,abs_hi=ahi,**w))
results={}
for label,src in [('ratio','primary_intake'),('count','intake_n')]:
 for direction,s,dst in [('forward',src,'lower_roll'),('reverse','lower_roll',src)]:
    for h in (1,2,5,16):
        a,b=(1,6) if h==16 else (0,h)
        d=forecast(s,dst,a,b)
        d['naive']=d.target**2
        for key in ['naive','base','added']:
            pred=d[key+'_forecast'] if key!='naive' else d.target*0
            d[key+'_abs']=(np.exp(pred)-np.exp(d.target)).abs()*np.exp(at(panel[dst],a).reindex(d.index))
            d[key+'_pct']=100*np.abs(np.expm1(pred-d.target))
        if label=='ratio' and h in (1,16):
            old=scores.query("sample=='available' and horizon==@hor",local_dict={'hor':str(a)+'_to_'+str(b)})
            old=old[old.direction.str.startswith(s)].iloc[0]
            assert np.isclose(d.groupby('code').added.mean().mean(),old.added)
        results[label,direction,h]=d
        if h==16: summarize(d,label+' '+direction+' old')
for direction in ['forward','reverse']:
    common=None
    for (k,order,h),d in results.items():
        if order==direction and h!=16:
            common=d.index if common is None else common.intersection(d.index)
    for (k,order,h),d in results.items():
        if order==direction and h!=16:
            for name,dt in [('all',d),('matched',d.loc[common])]:
                summarize(dt,f'{k} {order} {h} {name}')
                if name=='matched' and order=='forward' and k=='count':
                    dt.to_csv('matched-'+str(h)+'.csv')
out=pd.DataFrame(rows).set_index('spec')
# Absolute pupil losses are not origin-valid when the target starts one year ahead.
out.loc[out.index.str.endswith('old'),['abs_lo','abs_hi','base_abs','added_abs','naive_abs']]=np.nan
out.to_csv('estimates.csv')
print(out.round(3).to_string())
# Additional benchmark. Freeze the same training and test support as for count.
dem=[]
for h in (1,2,5):
    base=results['count','forward',h]
    common_index=pd.read_csv('matched-'+str(h)+'.csv').set_index(['code','year']).index
    # Restrict demographic fit to same available intake support.
    frame=pd.DataFrame(dict(level=panel.lower_roll,trend=panel.lower_roll-at(panel.lower_roll,-5),
        age=panel.lower_age-at(panel.lower_age,-5),source=panel.intake_n-at(panel.intake_n,-5),
        demo=panel.primary_age-at(panel.primary_age,-5),
        target=at(panel.lower_roll,h)-panel.lower_roll)).dropna().reset_index()
    frame['fold']=frame.code.map(folds)
    pieces=[]
    for (year,fold),test in frame.groupby(['year','fold']):
        train=frame[(frame.year+h<=year)&(frame.fold!=fold)]
        if train.code.nunique()<30: continue
        part=test[['code','year']].copy()
        for k,cols in {'demo':['demo'],'count':['source'],'both':['demo','source']}.items():
            part[k]=(test.target-predict(train,test,baseline+cols))**2
        pieces.append(part)
    a=pd.concat(pieces).set_index(['code','year']).sort_index()
    assert np.allclose(a['count'],base.added)
    for sample,z in [('all',a),('matched',a.loc[common_index])]:
        g=z.groupby('code').mean()
        ix=np.random.default_rng(777).integers(0,len(g),size=(20000,len(g)))
        for k in ['both','count']:
            delta=100*(g[k].mean()/g.demo.mean()-1)
            boot=100*(g[k].to_numpy()[ix].mean(axis=1)/g.demo.to_numpy()[ix].mean(axis=1)-1)
            lo,hi=np.quantile(boot,[.025/12,1-.025/12])
            dem.append([h,sample,k,len(g),sum(g[k]<g.demo),delta,lo,hi,g.demo.mean(),g[k].mean()])
de=pd.DataFrame(dem,columns='years sample model systems improved change low high demo_mse mse'.split())
de.to_csv('demography.csv',index=False)
print(de.round(4).to_string())
