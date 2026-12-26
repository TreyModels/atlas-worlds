"""Test four resource measures before and after school changes on the same records."""
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile
import numpy as np
import pandas as pd
from scipy.linalg import qr
from scipy.stats import t as student

out = Path(__file__).resolve().parent
fig = out.parents[1]
sys.path.insert(0,str(fig/'observed-audit'))
import impute
from pooling import pool
raw = Path.home()/'overnight-research-local'
urbanfile = Path.home()/'deepseek-local/atlas-discovery/data/source_panel/urban.json'
rng=np.random.default_rng(120227)
years=impute.YEARS
indicators={}
urban=pd.DataFrame(json.loads(urbanfile.read_text()),columns=['code','year','v'])
indicators['urban_share']=urban.pivot(index='code',columns='year',values='v')
rates=pd.read_csv(raw/'global-goals-dec26/informal.csv.gz',low_memory=False)
rates=rates[rates.sex.eq('SEX_T') & rates.classif1.eq('ECO_SECTOR_TOTAL') &
            rates.source.str.startswith(('BA:','BB:')) & rates.obs_status.isna() & rates.obs_value.between(0,100)].copy()
rates=rates[rates.time.isin(years)]
rates['formal']=100-rates.obs_value
sources=rates.groupby(['ref_area','source']).time.nunique().rename('years').reset_index()
chosen=sources.sort_values(['ref_area','years','source'],ascending=[True,False,True]).drop_duplicates('ref_area')
indicators['formal_share']=rates.merge(chosen,on=['ref_area','source']).pivot(index='ref_area',columns='time',values='formal')
chosen.to_csv(out/'formal_sources.csv',index=False)
sec=pd.read_csv(fig/'sector_panel.csv.gz').query("level=='secondary' and age>0").copy()
for name in ['public','private']:
    sec[name+'_rate']=100*sec[name]/sec.age
    indicators[name+'_rate']=sec.pivot(index='code',columns='year',values=name+'_rate')
lower=pd.read_csv(fig/'sector_panel.csv.gz').query("level=='lower' and age>0").copy()
lower['staff_rate']=1000*lower.teachers/lower.age
indicators['public_teachers_per_1000_lower_age']=lower.pivot(index='code',columns='year',values='staff_rate')
series={}
for i in (1,2,3):
    a=np.load(fig/f'observed-audit/draws/CR.{i}-chart.npz')
    series[f'CR.{i}']=pd.DataFrame(np.where(a['reported'],a['values'][:,:,0],np.nan),index=a['codes'],columns=years)
with ZipFile(raw/'comparative-transitions-dec26/sdg202611.zip') as z:
    chunks=pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=200000,low_memory=False)
    tab=pd.concat([c[(c.INDICATOR_ID=='GER.5T8') & c.MAGNITUDE.isna() & c.QUALIFIER.isna()] for c in chunks])
series['GER.5T8']=tab.pivot(index='COUNTRY_ID',columns='YEAR',values='VALUE')
rows=[]; validations=[]
def fit(school,other,stage,indicator,sample,gap):
    times=np.arange(len(years)-10-gap)
    ee=[times,times+5,times+5+gap,times+10+gap]
    mask=np.logical_and.reduce([np.isfinite(arr[:,k,0]) for arr in (school,other) for k in ee])
    while True:
        new=mask & (mask.sum(1)>=2)[:,None] & (mask.sum(0)>=2)[None,:]
        if np.array_equal(mask,new):break
        mask=new
    countries,tt=np.where(mask)
    G=len(np.unique(countries));N=len(tt)
    q=None
    if G>=10:
        fixed=pd.get_dummies(pd.DataFrame({'c':countries,'t':tt}).astype(str),dtype=float)
        q,r,_=qr(fixed.to_numpy(),pivoting=True,mode='economic')
        q=q[:,:np.sum(abs(r.diagonal())>1e-8)]
    for direction,X,Y in [('school_first',school,other),('resource_first',other,school)]:
        record=dict(stage=stage,indicator=indicator,sample=sample,gap=gap,direction=direction,systems=G,windows=N)
        rows.append(record)
        if q is None or N<=q.shape[1]+2: continue
        x=X[countries,tt+5]-X[countries,tt]
        y=Y[countries,tt+10+gap]-Y[countries,tt+5+gap]
        x-=q@(q.T@x);y-=q@(q.T@y)
        x/=np.linalg.norm(x,axis=0);y/=np.linalg.norm(y,axis=0)
        r=(x*y).sum(0)
        u=(x*y-r*(x*x+y*y)/2)/(1-r*r)
        score=np.add.reduceat(u,np.r_[0,np.where(np.diff(countries))[0]+1],axis=0)
        var=(score**2).sum(0)*(N-1)/(N-q.shape[1]-1)*G/(G-1)
        if len(r)>1:
            est,se,df,missing,mc=pool(np.arctanh(r),var,G)
        else:
            est,se,df,missing,mc=np.arctanh(r[0]),var[0]**.5,G-1,0,0
        w=student.ppf(.975,df)*se
        record.update(r=np.tanh(est),lo=np.tanh(est-w),hi=np.tanh(est+w),p=2*student.sf(abs(est/se),df),
                      fmi=missing,mc_z=mc)
for indicator,other in indicators.items():
    for stage,school in series.items():
        ids=sorted(set(other.index)&set(school.index)&set(series['CR.3'].index.union(series['CR.1'].index).union(series['CR.2'].index)))
        s=school.reindex(index=ids,columns=years)
        e=other.reindex(index=ids,columns=years)
        arr=s.to_numpy(float)[:,:,None]
        ec=e.to_numpy(float)[:,:,None]
        for gap in [1,5]:fit(arr,ec,stage,indicator,'reported',gap)
        if stage.startswith('GER'):continue
        e.attrs.update(mean=np.nanmean(ec),sd=np.nanstd(ec))
        data=impute.observations(s,e)
        paths=impute.draw_paths(impute.posterior(data),data,rng)
        v=np.full((len(ids),len(years),impute.M),np.nan)
        for code,path in paths.items():
            i=ids.index(code);ix=data[code][0]
            v[i,ix]=path[:,ix].T
            for l,r in zip(ix[:-1],ix[1:]):
                if r-l<=10:v[i,l:r+1]=path[:,l:r+1].T
        valid=impute.validation(data,np.random.default_rng(8617))
        valid['stage']=stage;valid['indicator']=indicator;validations.append(valid)
        for gap in [1,5]:fit(v,ec,stage,indicator,'imputed_school',gap)
# Apply the same common-support timing rule to the two sector series directly.
for target in ['public_rate','public_teachers_per_1000_lower_age']:
    ids=sorted(set(indicators['private_rate'].index)&set(indicators[target].index))
    a=indicators['private_rate'].reindex(index=ids,columns=years).to_numpy(float)[:,:,None]
    b=indicators[target].reindex(index=ids,columns=years).to_numpy(float)[:,:,None]
    for gap in [1,5]:
        fit(a,b,'private_rate',target,'reported',gap)
        rows[-2]['direction']='private_first'
        rows[-1]['direction']='public_first'
d=pd.DataFrame(rows)
p=d.p.dropna().sort_values()
d.loc[p.index,'holm']=np.minimum(1,np.maximum.accumulate(p.values*(len(d)-np.arange(len(p)))))
d.to_csv(out/'results.csv',index=False)
vv=pd.concat(validations,ignore_index=True)
vv.to_csv(out/'validation.csv.gz',index=False,compression={'method':'gzip','mtime':0})
v=vv.query('span<=10').copy()
v['covered']=v.truth.between(v.lo90,v.hi90);v['abs_error']=(v.truth-v.pred).abs();v['linear_error']=(v.truth-v.linear).abs()
v.groupby(['stage','indicator']).agg(countries=('code','nunique'),cells=('year','size'),coverage90=('covered','mean'),
                                     mae=('abs_error','mean'),linear_mae=('linear_error','mean')).to_csv(out/'validation_summary.csv')
pd.DataFrame([(str(p.name),hashlib.sha256(p.read_bytes()).hexdigest()) for p in [
    urbanfile,raw/'global-goals-dec26/informal.csv.gz',fig/'sector_panel.csv.gz',
    raw/'comparative-transitions-dec26/sdg202611.zip']],columns=['file','sha256']).to_csv(out/'source_hashes.csv',index=False)
