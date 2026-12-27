"""Pairwise change matrix with symmetric support and two-way fixed effects."""
from pathlib import Path
from itertools import combinations,product
from zipfile import ZipFile
import numpy as np
import pandas as pd
import subprocess
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--extended", type=Path, help="Directory with additional country-year outcomes and outputs")
args = parser.parse_args()

here=Path(__file__).resolve().parent
draws=here.parents[1]/'observed-audit/draws'
raw=Path.home()/'overnight-research-local'
years=np.arange(1990,2025)
codes=sorted(set.union(*(set(np.load(f)['codes']) for f in draws.glob('*-chart.npz'))))
def aligned(table):
    return table.reindex(index=codes,columns=years).to_numpy(float)[:,:,None]
def wdi(key):
    with ZipFile(raw/'global-goals-dec26'/f'{key}.zip') as z:
        table=pd.read_csv(z.open(next(k for k in z.namelist() if k.startswith('API_'))),skiprows=4).set_index('Country Code')
    return aligned(table.filter(regex=r'^\d{4}$').rename(columns=int))
g=pd.read_csv(next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))).dropna(subset='Code')
eci=pd.read_csv(Path.home()/'massification_package/massification-2026-11-20/09_relations/raw/eci_growth_proj_rankings.csv').query('in_rankings==True')
econ={'log_real_gdp_pc':np.log(aligned(g.pivot(index='Code',columns='Year',values='GDP per capita'))),
      'eci_sitc':aligned(eci.pivot(index='country_iso3_code',columns='year',values='eci_sitc')),
      'GC.TAX.TOTL.GD.ZS':wdi('GC.TAX.TOTL.GD.ZS'),'SL.EMP.WORK.ZS':wdi('SL.EMP.WORK.ZS')}
for key in ['GC.TAX.TOTL.GD.ZS','SL.EMP.WORK.ZS']:
    a=econ[key]
    a[(a<0)|(a>100)]=np.nan
with ZipFile(raw/'comparative-transitions-dec26/sdg202611.zip') as z:
    chunks=pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=200000,low_memory=False)
    tertiary=pd.concat([c[(c.INDICATOR_ID=='GER.5T8')&c.MAGNITUDE.isna()&c.QUALIFIER.isna()] for c in chunks])
ter=aligned(tertiary.pivot(index='COUNTRY_ID',columns='YEAR',values='VALUE'))
def school(stage,key):
    a=np.load(draws/f'{stage}-{key}.npz')
    vals=np.full((len(codes),len(years),100),np.nan)
    observed=np.zeros(vals.shape[:2],bool)
    for i,c in enumerate(a['codes']):
        ci=codes.index(c)
        ix=np.flatnonzero(a['reported'][i])
        observed[ci,ix]=True
        vals[ci,ix]=a['values'][i,ix]
        for l,r in zip(ix[:-1],ix[1:]):
            if r-l<=10: vals[ci,l:r+1]=a['values'][i,l:r+1]
    return vals,np.where(observed[:,:,None],vals[:,:,:1],np.nan)
rows=[]
def run(a,b,label_a,label_b,sample):
    for gap in ([-5,0,5,10,15,20] if args.extended else [-5,0,5]):
        # -5 denotes concurrent changes; the following start equals the previous start.
        t=np.arange(len(years)-10-gap)
        later=t+5+gap
        endpoints=np.unique([0,5,5+gap,10+gap])
        eligible=np.logical_and.reduce([np.isfinite(v[:,t+j,0]) for v in (a,b) for j in endpoints])
        while True:
            updated=eligible & (eligible.sum(1)>=2)[:,None] & (eligible.sum(0)>=2)[None,:]
            if np.array_equal(updated,eligible):break
            eligible=updated
        cidx,tidx=np.where(eligible)
        groups,group=np.unique(cidx,return_inverse=True)
        n=len(cidx); G=len(groups)
        specs=[(a,b,label_a,label_b)] if gap==-5 else [(a,b,label_a,label_b),(b,a,label_b,label_a)]
        q=None
        if G>=10:
            fixed=pd.get_dummies(pd.DataFrame(dict(code=cidx,year=tidx)).astype(str),dtype=float)
            u,s,_=np.linalg.svd(fixed.to_numpy(),full_matrices=False)
            q=u[:,s>1e-8]
        for x,y,lx,ly in specs:
            item=dict(early=lx,late=ly,gap=gap,sample=sample,systems=G,windows=n)
            rows.append(item)
            if q is None or n<=q.shape[1]+2:continue
            X=x[cidx,tidx+5]-x[cidx,tidx]
            Y=y[cidx,later[tidx]+5]-y[cidx,later[tidx]]
            X=X-q@(q.T@X);Y=Y-q@(q.T@Y)
            X/=np.linalg.norm(X,axis=0);Y/=np.linalg.norm(Y,axis=0)
            r=(X*Y).sum(0)
            influence=(X*Y-r*(X*X+Y*Y)/2)/(1-r*r)
            scores=np.add.reduceat(influence,np.flatnonzero(np.r_[True,np.diff(group)!=0]),axis=0)
            U=(scores**2).sum(0).mean()*G/(G-1)*(n-1)/(n-q.shape[1]-1)
            z=np.arctanh(r);M=len(z);B=z.var(ddof=1) if M>1 else 0
            V=U+(1+1/M)*B
            frac=(1+1/M)*B/V
            df=G-1 if M==1 else 1/(frac**2/(M-1)+1/((G-1)*G/(G+2)*(1-frac)))
            item.update(z=z.mean(),se=np.sqrt(V),df=df,draws=M,r=np.tanh(z.mean()))
if args.extended:
    extra = pd.read_csv(args.extended/'outcomes.csv')
    econ = {'eci_sitc': econ['eci_sitc']}
    for key, frame in extra.groupby('outcome'):
        econ[key] = aligned(frame.pivot(index='code', columns='year', values='value'))
for key,e in econ.items():
    for stage in ('CR.1','CR.2','CR.3'):
        imp,obs=school(stage,key if key=="eci_sitc" or not args.extended else "chart")
        for label,s in [('imputed',imp),('reported',obs)]:
            run(s,e,stage,key,label)
    run(ter,e,'GER.5T8',key,'unflagged')
for a,b in ([] if args.extended else combinations(econ,2)):
    run(econ[a],econ[b],a,b,'source')
d=pd.DataFrame(rows)
dest = args.extended or here
d.to_csv(dest/'matrix.csv',index=False)
subprocess.run(['Rscript',str(here/'intervals.R'),str(dest/'matrix.csv')],check=True)
