"""Exploratory diagnostics on aggregate indicators. Run from this directory."""
from pathlib import Path
import hashlib
import numpy as np,pandas as pd
from scipy.stats import t
assert hashlib.sha256(Path('protocol.md').read_bytes()).hexdigest()==Path('protocol.sha256').read_text().split()[0]
K=['code','year']
D=pd.read_csv('aggregate.csv.gz',dtype={'stage':str}).set_index(K)
pay=pd.read_csv('pay.csv.gz',dtype={'source':str}).set_index(['code','source','year'])
ee=pd.read_csv('purchases.csv.gz').set_index(K)
flags={}
for name in ['OPRI','SDG']:
    f=pd.read_csv(name+'_reported.csv.gz',low_memory=False)
    for k,g in f.loc[f.QUALIFIER.notna()].groupby('INDICATOR_ID'):
        flags[k]=g.set_index(['COUNTRY_ID','YEAR']).index
def at(x,k):
    z=x.reset_index()
    z.year-=k
    return z.set_index(x.index.names).iloc[:,0]
def ch(x,a,b):
    return at(x,b)-at(x,a)
def log(x):return 100*np.log(x.where(x>0))
def prem(x,h,lag):
    q=ch(x,lag,lag+h).dropna().rename('swing').reset_index()
    freq=x.groupby(level=['code','source']).count().rename('n').reset_index()
    return q.merge(freq,on=['code','source']).sort_values(['n','source'],ascending=[False,True]).drop_duplicates(K).set_index(K)[['swing','source']]
def common(x,h,gap):
    # require one survey source for both comparisons
    w=pd.concat([ch(x,-h,0),ch(x,gap,gap+h)],axis=1,keys=['xp','xf']).dropna().reset_index()
    freq=x.groupby(level=['code','source']).count().rename('n').reset_index()
    return w.merge(freq,on=['code','source']).sort_values(['n','source'],ascending=[False,True]).drop_duplicates(K).set_index(K)[['xp','xf','source']]
def mult(y):
    return {k:float(v) for k,v in zip(['lo','hi'],y)}
def interval(x):
    x=x.dropna()
    return mult(x.mean()+np.array([-1,1])*t.ppf(.975,len(x)-1)*x.sem()) if len(x)>1 else {}
def clean(x):
    x=x.dropna().copy()
    while len(x):
        n=len(x)
        for k in K: x=x[x.groupby(k).y.transform('size').ge(2)]
        if n==len(x):break
    return x
def fit(df,meta):
    z=clean(df[['x','y']+ctrl].reset_index()).reset_index(drop=True)
    G=z.code.nunique(); N=len(z)
    for adj in (False,True):
        r={**meta,'adj':adj,'systems':G,'windows':N,'first':z.year.min(),'last':z.year.max()}
        slopes.append(r)
        if G<20 or N<60:
            r['status']='insufficient';continue
        Z=pd.get_dummies(z[K].astype(str),dtype=float).values
        if adj:Z=np.column_stack([Z,z[ctrl].values])
        xy=z[['x','y']].to_numpy()
        b,_,rank,_=np.linalg.lstsq(Z,xy,rcond=None)
        a,y=(xy-Z@b).T
        if a@a<1e-14 or N<=rank+1:r['status']='rank';continue
        beta=(a@y)/(a@a)
        s=np.bincount(pd.factorize(z.code)[0],weights=a*(y-beta*a))
        se=np.sqrt(G/(G-1)*(N-1)/(N-rank-1)*(s@s))/(a@a)
        r.update(status='estimated',slope=beta,se=se,p=2*t.sf(abs(beta/se),G-1),
                 **mult(beta+np.array([-1,1])*t.ppf(.975,G-1)*se))
def compare(frame,meta):
    f=frame.dropna(subset=['x','y']).copy()
    if not len(f): pairs.append({**meta,'systems':0,'windows':0});return
    f['rising']=f.y.gt(0)
    f['falling']=f.x.lt(0)
    f['nonzero']=f.x.ne(0)
    g=f[f.nonzero].groupby(['code','falling'])[['y','rising']].mean().unstack().reindex(columns=pd.MultiIndex.from_product([['y','rising'],[True,False]])).dropna()
    f['paired']=f.index.get_level_values('code').isin(g.index)&f.nonzero
    detail.append(f[['x','y','paired','source']].reset_index().assign(**meta))
    r={**meta,'systems':len(g),'windows':f.paired.sum(),'all_systems':f.index.get_level_values('code').nunique(),'all_windows':len(f),'pay_ties':sum(~f.nonzero),'outcome_ties':sum(f.paired&f.y.eq(0))}
    for metric in ['rising','y']:
        a=g[metric][True];b=g[metric][False]
        r.update({metric+'_'+k:v for k,v in dict(narrow=a.mean(),widen=b.mean(),difference=(a-b).mean(),**interval(a-b)).items()})
    pairs.append(r)
def check(st,tot,strict,h,gap):
    z=D[D.stage.eq(st)].sort_index().copy()
    if strict:
        for key in [tot,'SAP.'+st,'ETOIP.'+st+'.PR','ETOIP.'+st+'.PU']:
            z.loc[z.index.isin(flags.get(key,[])),['private','public']]=np.nan
        z.loc[z.index.isin(flags.get('XGDP.FSHH.FFNTR',[])),'hhGDP']=np.nan
    for k in ['private','public']:z[k]=100*z[k]/z.age
    z['combined']=z.private+z.public
    z['income']=log(z.income)
    X=pd.DataFrame({c:ch(z[c],-h,0) for c in ctrl})
    meta=dict(stage=st,years=h,gap=gap,unflagged=strict)
    hh=z.hhGDP
    if (h,gap)==(3,1):
        for k in ['private','public']:
            a=ch(hh,-h,0);b=ch(z[k],-h,0)
            q=pd.concat([a,b],axis=1,keys=['effort','places']).dropna()
            q['same_sign']=np.sign(q.effort)==np.sign(q.places)
            non=q.effort.ne(0)&q.places.ne(0)
            s=q[non].groupby(level=0).same_sign.mean()
            sign.append(dict(**meta,outcome=k,windows=len(q),ties=(~non).sum(),systems=len(s),agree=s.mean(),**interval(s)))
            sign_detail.append(q.reset_index().assign(**meta,outcome=k))
            for direction,u,v in [('together',a,b),('effort_first',a,ch(z[k],gap,gap+h)),('sector_first',b,ch(hh,gap,gap+h))]:
                fit(X.assign(x=u,y=v),dict(**meta,question='effort',outcome=k,direction=direction))
    if st not in ['3','5T8']:return
    x=pay['upper' if st=='3' else 'tertiary']
    z['purchases']=log(ee['CP102' if st=='3' else 'CP104']*1e6/z.population)
    x1=prem(x,h,-h);x2=common(x,h,gap)
    for k in ['private','public','combined','purchases','hhGDP']:
        y0=ch(z[k],-h,0);y1=ch(z[k],gap,gap+h)
        compare(x1.rename(columns={'swing':'x'}).join(y1.rename('y')),dict(**meta,outcome=k))
        if (h,gap)==(3,1):
            both=X.join(x2).assign(yp=y0,yf=y1).dropna()
            for direction,u,v in [('pay_first',both.xp,both.yf),('education_first',both.yp,both.xf)]:
                fit(both.assign(x=u,y=v),dict(**meta,question='pay',outcome=k,direction=direction))
ctrl=['income','urban','fertility','wage_emp']
slopes=[];pairs=[];sign=[];sign_detail=[];detail=[]
for st,tot in zip(['1','2','3','5T8'],['20062','20064','20070','25053']):
    for h,gap in [(3,1),(3,0),(5,1),(5,0)]:
        for strict in [False,True]:
            check(st,tot,strict,h,gap)
a=pd.DataFrame(slopes)
for strict in [False,True]:
    r=a[a.adj & a.unflagged.eq(strict)].p.fillna(1).sort_values()
    assert len(r)==44
    a.loc[r.index,'holm44']=np.minimum(1,np.maximum.accumulate(r.values*np.arange(44,0,-1)))
for name,data in [('slopes',a),('comparison',pd.DataFrame(pairs)),('agreement',pd.DataFrame(sign)),('sign_windows',pd.concat(sign_detail)),('comparison_windows',pd.concat(detail))]:
    data.to_csv(name+'.csv',index=False,float_format='%.9g')
