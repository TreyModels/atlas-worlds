"""ILOSTAT bulk matrix. Run fetch.py first or concurrently. One compute worker."""
import os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:
    os.environ[key]='1'
from pathlib import Path
import time, zlib, json, warnings
from zipfile import ZipFile
import numpy as np
import pandas as pd
from scipy.stats import t as student
from fetch import cache, catalogue, here, reason

archive=here.parents[1]/'overnight-research-2026-12-23/mass-schooling-figures'
years=np.arange(1990,2025)
starts=np.arange(3,24,5)
draws=20
def bridge(a,rng,bounds):
    """Conditional Brownian paths, pooled country increments on the analysis scale."""
    out=np.repeat(a[:,:,None],draws,axis=2)
    i,j=np.where(np.isfinite(a))
    same=i[1:]==i[:-1]
    left,right,c=i[:-1][same],j[1:][same],i[1:][same]
    l=j[:-1][same]; gap=right-l
    short=gap<=5
    if not short.any():return out
    noise=(a[c,right]-a[c,l])/np.sqrt(gap)
    sd=np.std(noise[short])
    for width in range(2,6):
        ok=gap==width
        if not ok.any():continue
        ci,lo,hi=c[ok],l[ok],right[ok]
        w=np.arange(1,width)[None,:,None]/width
        eps=rng.normal(0,sd,(len(ci),width,draws)).cumsum(axis=1)
        val=a[ci,lo,None,None]*(1-w)+a[ci,hi,None,None]*w+eps[:,:-1]-w*eps[:,-1:]
        out[ci[:,None],lo[:,None]+np.arange(1,width)]=np.clip(val,*bounds)
    return out

def school_data():
    path=archive/'observed-audit/draws'
    hist={s:np.load(path/(s+'-chart.npz')) for s in ('CR.1','CR.2','CR.3')}
    raw=Path.home()/'overnight-research-local/comparative-transitions-dec26/sdg202611.zip'
    with ZipFile(raw) as z:
        parts=[x.query('INDICATOR_ID=="GER.5T8" and MAGNITUDE.isna() and QUALIFIER.isna()',engine='python')
               for x in pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=200000,low_memory=False)]
    ter=pd.concat(parts).pivot(index='COUNTRY_ID',columns='YEAR',values='VALUE')
    codes=sorted(set(ter.index).union(*(set(v['codes']) for v in hist.values())))
    schools={}
    for name,h in hist.items():
        assert np.array_equal(h['years'],years)
        a=np.full((len(codes),35,draws),np.nan)
        obs=np.full(a.shape[:2],np.nan)
        for ix,k in enumerate(h['codes']):
            ci=codes.index(k); js=np.flatnonzero(h['reported'][ix]);v=h['values'][ix][:,::5]
            obs[ci,js]=v[js,0];a[ci,js]=v[js]
            for l,r in zip(js[:-1],js[1:]):
                if r-l<=10:a[ci,l:r+1]=v[l:r+1]
        schools[name]=(obs[:,:,None],a)
    a=ter.reindex(index=codes,columns=years).to_numpy(float)
    schools['GER.5T8']=(a[:,:,None],bridge(a,np.random.default_rng(723),(0,np.inf)))
    return codes,schools

def changes(a):
    return a[:,starts+5]-a[:,starts],a[:,starts+11]-a[:,starts+6]

def estimate(x,y,country,anchor):
    x=x.copy();y=y.copy()
    for i in np.unique(anchor):
        ix=anchor==i;x[ix]-=x[ix].mean(0);y[ix]-=y[ix].mean(0)
    xn=np.linalg.norm(x,axis=0);yn=np.linalg.norm(y,axis=0)
    if np.any(xn<1e-10) or np.any(yn<1e-10):return {}
    x/=xn;y/=yn
    r=(x*y).sum(0).clip(-.999999,.999999)
    psi=(x*y-r*(x*x+y*y)/2)/(1-r*r)
    cuts=np.flatnonzero(np.r_[True,np.diff(country)!=0])
    G=len(cuts);M=len(r);n=len(country)
    U=(np.add.reduceat(psi,cuts,axis=0)**2).sum(0).mean()*G/(G-1)*(n-1)/(n-len(set(anchor))-1)
    z=np.arctanh(r);B=(1+1/M)*z.var(ddof=1) if M>1 else 0
    V=U+B
    if V<=0:return {}
    df=min(G-1,(M-1)*(V/B)**2) if B>0 else G-1
    se=np.sqrt(V);lo,hi=np.tanh(z.mean()+np.array([-1,1])*student.ppf(.975,df)*se)
    return dict(r=np.tanh(z.mean()),lo=lo,hi=hi,p=2*student.sf(abs(z.mean()/se),df),fmi=B/V)

def extract(path,row,real=False):
    keep={'time','source','ref_area','obs_value','obs_status','sex','classif1','classif2','classif3','classif4','classif5'}
    d=pd.read_csv(path,usecols=lambda k:k in keep,low_memory=False)
    keys=[k for k in d if k=='sex' or k.startswith('classif')]
    d=d[d.ref_area.isin(codes)&d.time.isin(years)&d.obs_value.notna()].copy()
    if 'obs_status' in d:d=d[~d.obs_status.isin(['B','U','I:BREAK'])]
    attrib=row.unit_measure
    for k in keys:d[k]=d[k].fillna('')
    # Do not use an exchange-rate conversion as a deflator.
    if real:
        with (cache/'cpi.json').open() as file:
            records=json.load(file)[1]
        cpi=pd.DataFrame([(r['countryiso3code'],int(r['date']),r['value']) for r in records if r['value'] and r['value']>0],columns=['ref_area','time','cpi'])
        d=d.merge(cpi,on=['ref_area','time'],validate='many_to_one')
        d=d[d.obs_value>0].copy()
        d['obs_value']=np.log(d.obs_value/d.cpi)
        d['transform']='real_CPI';keys.append('transform');bounds=(-np.inf,np.inf)
    elif attrib in ('LC','CR') or (attrib=='PP' and 'constant' not in row['indicator.label'].lower()):
        edu=next((k for k in keys if d[k].str.contains('EDU_',regex=False).any()),None)
        if not edu:return [],'nominal currency; no matched education comparison'
        sub=d[d[edu].str.endswith(('_ADV','_INT','_ADVANCED','_INTERMEDIATE'))].copy()
        sub['level']=np.where(sub[edu].str.endswith(('_ADV','_ADVANCED')),'adv','int')
        keys.remove(edu)
        idx=['ref_area','source','time']+keys
        sub=sub.drop_duplicates(idx+['level'],keep=False)
        wide=sub.pivot(index=idx,columns='level',values='obs_value')
        if not {'adv','int'}.issubset(wide):return [],'no comparable education wage categories'
        d=np.log(wide.adv.where(wide.adv>0)/wide['int'].where(wide['int']>0)).dropna().rename('obs_value').reset_index()
        d['contrast']='log advanced/intermediate';keys.append('contrast');bounds=(-np.inf,np.inf)
    elif attrib in ('PS','CS','WP','IN','PP'):
        d=d[d.obs_value>=0].copy();d['obs_value']=np.log1p(d.obs_value);bounds=(0,np.inf)
    else:bounds=(0,100) if attrib=='PT' and not (d.obs_value.lt(0)|d.obs_value.gt(100)).any() else (-np.inf,np.inf)
    if not keys:d['stratum']='total';keys=['stratum']
    groups=[]
    for label,g in d.groupby(keys,observed=True,sort=False):
        label='|'.join(map(str,label)) if isinstance(label,tuple) else str(label)
        if g.ref_area.nunique()<10 or g.time.max()-g.time.min()<11:
            groups.append((label,None,bounds));continue
        g=g.drop_duplicates(['ref_area','source','time'],keep=False)
        if g.empty:groups.append((label,None,bounds));continue
        n=g.groupby(['ref_area','source']).size().rename('n').reset_index().sort_values(['n','source'],ascending=[False,True])
        best=n.drop_duplicates('ref_area')[['ref_area','source']]
        a=g.merge(best).pivot(index='ref_area',columns='time',values='obs_value').reindex(index=codes,columns=years).to_numpy(float)
        groups.append((label,a,bounds))
    return groups,'screened'

def work(row):
    path=cache/(row.id+'.csv.gz')
    groups,status=extract(path,row)
    if row.unit_measure=='LC':
        extra,_=extract(path,row,real=True)
        groups.extend(extra)
        status='screened with CPI-deflated local earnings' 
    res=[]; skips=[];validation=[]
    for label,a,bounds in groups:
        if a is None:skips.append((label,'initial coverage'));continue
        # Determine eligibility before allocating imputation draws.
        ok=np.isfinite(a)
        filled=ok.copy()
        for h in range(2,6):
            both=ok[:,:-h]&ok[:,h:]
            for k in range(1,h):filled[:,k:35-h+k]|=both
        possible=np.logical_and.reduce([filled[:,starts+j] for j in (0,5,6,11)])
        if possible.any(1).sum()<10 or possible.sum()<20:
            skips.append((label,'insufficient labour windows'));continue
        rng=np.random.default_rng(zlib.crc32((row.id+label).encode()))
        mi=bridge(a,rng,bounds)
        # Blind one internal reported value in a random subset of countries.
        mask=ok[:,1:-1]&ok[:,:-2]&ok[:,2:]
        cs=np.flatnonzero(mask.any(1));cs=rng.permutation(cs)[:25]
        if len(cs):
            js=np.array([rng.choice(np.flatnonzero(mask[i]))+1 for i in cs])
            small=a[cs].copy();seq=np.arange(len(cs));truth=small[seq,js].copy();small[seq,js]=np.nan
            pred=bridge(small,rng,bounds)[seq,js];l,h=np.quantile(pred,[.025,.975],axis=1)
            validation.append([label,len(cs),np.mean(abs(pred.mean(1)-truth)),np.mean((truth>=l)&(truth<=h))])
        for mode,arr in [('observed',a[:,:,None]),('imputed',mi)]:
            e,l=changes(arr)
            for stage,(se,sl) in schools[mode].items():
                valid=np.isfinite(e[:,:,0]+l[:,:,0]+se[:,:,0]+sl[:,:,0])
                valid[:,valid.sum(0)<2]=False
                c,t=np.where(valid);G=len(np.unique(c))
                eligible=G>=10 and len(c)>=20 and len(set(t))>=2
                for direction,x,y in [('school_first',se,l),('labour_first',e,sl)]:
                    fit=estimate(x[c,t],y[c,t],c,t) if eligible else {}
                    res.append(dict(stratum=label,mode=mode,stage=stage,direction=direction,systems=G,windows=len(c),**fit))
    return dict(status=status,screened=len(groups),results=res,skipped=skips,validation=validation)

if __name__=='__main__':
    codes,stages=school_data()
    schools={mode:{name:changes(arr[i]) for name,arr in stages.items()} for i,mode in enumerate(['observed','imputed'])}
    out=cache/'shards';out.mkdir(exist_ok=True)
    import gzip
    todo={r.id:r for _,r in catalogue.iterrows() if not reason(r) and not (out/(r.id+'.json.gz')).exists()}
    while todo:
        ready=[k for k in todo if (cache/(k+'.csv.gz')).exists()]
        if not ready:
            if (here/'retrieval.csv').exists():break
            time.sleep(4);continue
        for k in ready:
            result=work(todo.pop(k))
            temp=out/(k+'.tmp')
            with gzip.open(temp,'wt') as f:json.dump(result,f,allow_nan=False)
            temp.replace(out/(k+'.json.gz'))
