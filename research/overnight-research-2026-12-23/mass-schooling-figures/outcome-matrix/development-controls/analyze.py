"""Paired lead/lag partial correlations with identical support within each comparison."""
from pathlib import Path
from zipfile import ZipFile
import json
import numpy as np
import pandas as pd
from scipy.stats import t as student

here=Path(__file__).resolve().parent
draws=here.parents[1]/'observed-audit/draws'
years=np.arange(1990,2025)
codes=sorted(set.union(*(set(np.load(p)['codes']) for p in draws.glob('*-chart.npz'))))
def aligned(d):
    return d.reindex(index=codes,columns=years).to_numpy(float)
src=Path.home()/'massification_package/massification-2026-11-20/09_relations/raw/eci_growth_proj_rankings.csv'
e=aligned(pd.read_csv(src).query('in_rankings==True').pivot(index='country_iso3_code',columns='year',values='eci_sitc'))
def control(key):
    p=Path.home()/'overnight-research-local/eci-correlates'/(key+'.json')
    rows=[(r['countryiso3code'],int(r['date']),r['value']) for r in json.loads(p.read_bytes())[1] if r['countryiso3code'] in codes]
    return aligned(pd.DataFrame(rows,columns=['c','t','v']).pivot(index='c',columns='t',values='v'))
controls=[control('SP.DYN.TFRT.IN'),np.log(control('NY.GDP.PCAP.KD')),control('SL.EMP.WORK.ZS')]
def prune(m):
    while True:
        s=m & (m.sum(0)>=2) & (m.sum(1)>=2)[:,None]
        if np.array_equal(s,m):return m
        m=s
def school(stage):
    if stage=='tertiary GER':
        p=Path.home()/'overnight-research-local/comparative-transitions-dec26/sdg202611.zip'
        with ZipFile(p) as z:
            chunks=pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=200000,low_memory=False)
            b=pd.concat([g[(g.INDICATOR_ID=='GER.5T8') & g.MAGNITUDE.isna() & g.QUALIFIER.isna()] for g in chunks])
        x=aligned(b.pivot(index='COUNTRY_ID',columns='YEAR',values='VALUE'))
        yield 'source',x[:,:,None],np.isfinite(x)
    else:
        a=np.load(draws/(stage+'-eci_sitc.npz'))
        x=np.full((len(codes),len(years),100),np.nan)
        ix=[codes.index(c) for c in a['codes']]
        x[ix]=a['values']
        rep=np.zeros(x.shape[:2],bool)
        rep[ix]=a['reported']
        yield 'reported',x[:,:,:1],rep
        permit=rep.copy()
        for row in permit:
            obs=np.flatnonzero(row)
            for l,r in zip(obs,obs[1:]):
                if r-l<=10:row[l:r+1]=True
        yield 'imputed',x,permit
results=[];windows=[]
for stage in ['CR.1','CR.2','CR.3','tertiary GER']:
    for source,x,permit in school(stage):
        masks={}
        for h in [10,15,20]:
            t=np.arange(len(years)-h-5)
            ok=np.logical_and.reduce([(permit & np.isfinite(e))[:,t+j] for j in [0,5,h,h+5]])
            for v in controls:ok &= np.isfinite(v[:,t]) & np.isfinite(v[:,t+5])
            masks[h]=prune(ok)
        limit=masks[20].shape[1]
        joint=prune(np.logical_and.reduce([m[:,:limit] for m in masks.values()]))
        for h in masks:
            for scope,mask in [('per horizon',masks[h]),('all horizons',joint)]:
                c,t=np.where(mask);n=len(c);G=len(set(c))
                windows.extend((stage,source,h,scope,codes[i],years[j]) for i,j in zip(c,t))
                fixed=pd.get_dummies(pd.DataFrame({'c':c,'t':t}).astype(str),dtype=float).to_numpy()
                base=np.column_stack([v[c,t] for v in controls])
                change=np.column_stack([v[c,t+5]-v[c,t] for v in controls])
                for model,design in [('baseline',fixed),('initial levels',np.column_stack([fixed,base])),('levels and changes',np.column_stack([fixed,base,change]))]:
                    u,s,_=np.linalg.svd(design,full_matrices=False)
                    Q=u[:,s>1e-8];rank=Q.shape[1]
                    for direct,j,k in [('ECI first',h,0),('school first',0,h)]:
                        row=dict(stage=stage,source=source,h=h,scope=scope,model=model,direction=direct,systems=G,windows=n)
                        results.append(row)
                        if G<10 or n<=rank+2:continue
                        E=e[c,t+k+5]-e[c,t+k];S=x[c,t+j+5]-x[c,t+j]
                        E-=Q@(Q.T@E); S-=Q@(Q.T@S)
                        E=E[:,None]/np.linalg.norm(E); S/=np.linalg.norm(S,axis=0)
                        r=(S*E).sum(0);z=np.arctanh(r)
                        scores=np.add.reduceat((S*E-r*(S*S+E*E)/2)/(1-r*r),np.flatnonzero(np.r_[True,np.diff(c)!=0]),axis=0)
                        U=(scores**2).sum(0).mean()*G/(G-1)*(n-1)/(n-rank-1)
                        M=len(r);B=z.var(ddof=1)*(1+1/M) if M>1 else 0
                        se=np.sqrt(U+B);f=B/(U+B)
                        df=G-1 if M==1 else 1/(f*f/(M-1)+1/((G-1)*G/(G+2)*(1-f)))
                        z=z.mean();w=student.ppf(.975,df)*se
                        row.update(r=np.tanh(z),lo=np.tanh(z-w),hi=np.tanh(z+w),p=2*student.sf(abs(z/se),df))
d=pd.DataFrame(results)
for (scope,model),g in d.groupby(['scope','model']):
    order=g.p.dropna().sort_values()
    d.loc[order.index,'holm']=np.minimum(1,np.maximum.accumulate(order.to_numpy()*(len(g)-np.arange(len(order)))))
d.to_csv(here/'estimates.csv',index=False)
pd.DataFrame(windows,columns=['stage','source','h','scope','code','start']).to_csv(here/'windows.csv.gz',index=False)
