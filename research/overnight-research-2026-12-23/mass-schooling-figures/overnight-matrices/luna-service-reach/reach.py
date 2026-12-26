"""Initial service coverage and five-year schooling gains on comparable country baselines."""
from pathlib import Path
import itertools
import json
from zipfile import ZipFile
import hashlib
import numpy as np
import pandas as pd
from scipy.linalg import qr
from scipy.stats import t as student
from scipy.spatial.distance import cdist

out=Path(__file__).resolve().parent
fig=out.parents[1]
raw=Path.home()/'overnight-research-local'
mirror=Path.home()/'deepseek-local/atlas-discovery/data/source_panel'
files=[]
def wdi(name):
    path=raw/'school-infrastructure'/(name+'.json')
    files.append(path)
    meta,records=json.loads(path.read_bytes())
    assert int(meta['sourceid'])==2 and int(meta['pages'])==1
    return pd.DataFrame([(r['countryiso3code'],int(r['date']),float(r['value'])) for r in records
                         if r['countryiso3code'] and r['value'] is not None],columns=['code','year',name]).set_index(['code','year'])[name]
indicators={'electricity':wdi('EG.ELC.ACCS.ZS'),'dtp3':wdi('SH.IMM.IDPT')}
assert all(v.between(0,100).all() for v in indicators.values())
meta=json.loads((mirror/'meta.json').read_bytes())
region={c:d['region'].strip() for c,d in meta.items() if d['region'].strip()!='Aggregates'}
gdpfile=next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))
files.extend([gdpfile,mirror/'meta.json',mirror/'urban.json'])
gdp=pd.read_csv(gdpfile).dropna(subset=['Code']).rename(columns={'Code':'code','Year':'year'}).set_index(['code','year'])['GDP per capita']
urban=pd.DataFrame(json.loads((mirror/'urban.json').read_bytes()),columns=['code','year','urban']).set_index(['code','year']).urban
controls=pd.concat([np.log(gdp[gdp>0]).rename('log_income'),urban]+[v.rename(k) for k,v in indicators.items()],axis=1).reset_index()
controls['region']=controls.code.map(region)
controls=controls[controls.region.notna() & controls.year.between(1990,2019)].copy()
schools={}
for i in (1,2,3):
    f=fig/f'observed-audit/draws/CR.{i}-chart.npz';files.append(f)
    a=np.load(f)
    schools[f'CR{i}']=pd.DataFrame(np.where(a['reported'],a['values'][:,:,0],np.nan),index=a['codes'],columns=a['years'])
f=raw/'comparative-transitions-dec26/sdg202611.zip';files.append(f)
with ZipFile(f) as z:
    chunks=pd.read_csv(z.open('SDG_DATA_NATIONAL.csv'),chunksize=200000,low_memory=False)
    tab=pd.concat([c[(c.INDICATOR_ID=='GER.5T8')&c.MAGNITUDE.isna()&c.QUALIFIER.isna()] for c in chunks])
schools['tertiary']=tab.pivot(index='COUNTRY_ID',columns='YEAR',values='VALUE')
for name,wide in schools.items():
    a=wide.rename_axis(index='code',columns='year').stack().rename(name).reset_index()
    b=a.copy();b.year-=5;b=b.rename(columns={name:name+'_later'})
    controls=controls.merge(a,on=['code','year'],how='left').merge(b,on=['code','year'],how='left')
results=[];logs=[];roster=[];balances=[]
def holm(p,n):
    p=p.dropna().sort_values()
    return pd.Series(np.minimum(1,np.maximum.accumulate(p.to_numpy()*(n-np.arange(len(p))))),index=p.index)

def edges(g,service,stages,region_match,ceiling_band):
    scales=np.r_[.25,10,np.repeat(5.,len(stages))]
    cov=g[['log_income','urban',*stages]].to_numpy()/scales
    good=cdist(cov,cov,metric='chebyshev')<=1
    d=g[service].to_numpy()
    good &= (d[:,None]-d[None,:])>=10
    if region_match:
        regs=g.region.to_numpy()
        good &= regs[:,None]==regs[None,:]
    if ceiling_band:
        for stage in stages:
            if stage!='tertiary':
                near=g[stage].to_numpy()>=90
                good &= near[:,None]==near[None,:]
    hi,lo=np.where(good)
    distance=((cov[hi]-cov[lo])**2).sum(1)
    order=np.lexsort((lo,hi,distance))
    used=set();selected=[]
    for k in order:
        x,y=hi[k],lo[k]
        if x not in used and y not in used:
            used.update((x,y));selected.append((x,y))
    return selected,len(set(g.code.iloc[np.r_[hi,lo]]))
def dyadic_fit(pairs,stage,service,spec,variables):
    n=len(pairs)
    if not n:
        results.append(dict(stage=stage,service=service,spec=spec,method="matched",records=0,systems=0))
        return
    q=pd.DataFrame(pairs);x=q['delta_'+service].to_numpy()
    y=q['change_'+stage].to_numpy();g=len(set(q.high)|set(q.low))
    result=dict(stage=stage,service=service,spec=spec,method='matched',records=n,systems=g,
                median_service_gap=np.median(x))
    results.append(result)
    if g<10 or n<10:return
    b=y.sum()/x.sum()
    influence=(y-b*x)/x.sum()
    members=pd.concat([pd.DataFrame({'code':q.high,'score':influence}),pd.DataFrame({'code':q.low,'score':influence})])
    by_country=members.groupby('code').score.sum()
    by_dyad=pd.Series(influence,index=[tuple(sorted((a,b))) for a,b in zip(q.high,q.low)]).groupby(level=0).sum()
    v=(by_country@by_country-by_dyad@by_dyad)*g/(g-1)
    if v<=0:return
    se=np.sqrt(v);width=student.ppf(.975,g-1)*se
    result.update(estimate=10*b,lo=10*(b-width),hi=10*(b+width),p=2*student.sf(abs(b/se),g-1))
    for k in variables:
        balances.append(dict(stage=stage,service=service,spec=spec,field=k,mean_difference=q['delta_'+k].mean(),
                             mean_absolute_difference=q['delta_'+k].abs().mean(),max_abs=q['delta_'+k].abs().max()))
def matched(stages,service,spec,region_match=False,subset=None):
    required=[service,'log_income','urban',*stages,*[s+'_later' for s in stages]]
    eligible=controls.dropna(subset=required).sort_values(['year','code'])
    if subset=='high':eligible=eligible[eligible[stages[0]]>=90]
    if subset=='low':eligible=eligible[eligible[stages[0]]<90]
    if subset=='service_unsaturated':eligible=eligible[eligible[service]<95]
    pairs=[]
    for year,g in eligible.groupby('year'):
        g=g.reset_index(drop=True)
        es,poss=edges(g,service,stages,region_match,True)
        roster.append(dict(year=year,stage='+'.join(stages),service=service,spec=spec,eligible=len(g),
                           has_partner=poss,matched=2*len(es)))
        for hi,lo in es:
            high=g.iloc[hi];low=g.iloc[lo]
            d=dict(high=high.code,low=low.code,year=year,service=service,spec=spec,stage='+'.join(stages))
            for field in [service,'log_income','urban',*stages]:
                d['delta_'+field]=high[field]-low[field]
            for s in stages:
                d['change_'+s]=(high[s+'_later']-high[s])-(low[s+'_later']-low[s])
            pairs.append(d)
    logs.extend(pairs)
    for s in stages:dyadic_fit(pairs,s,service,spec,['log_income','urban',*stages])

def regression(stage,service,holdout_ceiling=False,fe=False):
    cols=[stage,stage+'_later',service,'urban','log_income','year','code','region']
    d=controls[cols].dropna().copy()
    if holdout_ceiling:d=d[(d[stage]<90)&(d[service]<95)]
    if fe:
        while True:
            dd=d[(d.groupby('code').year.transform('size')>1)&(d.groupby('year').code.transform('size')>1)]
            if len(dd)==len(d):break
            d=dd
    g=d.code.nunique();n=len(d)
    label=('country_year' if fe else 'region_year')+('_unsaturated' if holdout_ceiling else '')
    result=dict(stage=stage,service=service,spec=label,method='adjusted_regression',records=n,systems=g)
    results.append(result)
    if g<10:return
    # Flexible piecewise-linear controls. Fixed knots are in substantive units.
    blocks=[np.ones(n)]
    for field,knots in [(stage,[30,60,80,90,95]),('log_income',np.log([3000,10000,30000])),('urban',[25,50,75])]:
        v=d[field].to_numpy()
        blocks.append(v)
        blocks.extend(np.maximum(0,v-k) for k in knots)
    for key in [('code' if fe else 'region'),'year']:
        blocks.extend(pd.get_dummies(d[key].astype(str),dtype=float).to_numpy().T)
    X=np.column_stack(blocks);q,r,_=qr(X,pivoting=True,mode='economic')
    rank=np.sum(np.abs(r.diagonal())>1e-8);q=q[:,:rank]
    a=d[[service,stage+'_later']].to_numpy(dtype=float,copy=True);a[:,1]-=d[stage].to_numpy()
    x,y=(a-q@(q.T@a)).T
    b=x@y/(x@x);scores=pd.Series(x*(y-b*x)/(x@x),index=d.code).groupby(level=0).sum()
    se=np.sqrt(scores@scores*g/(g-1)*(n-1)/(n-rank-1));w=student.ppf(.975,g-1)*se
    result.update(estimate=10*b,lo=10*(b-w),hi=10*(b+w),p=2*student.sf(abs(b/se),g-1),
                  residual_service_sd=np.std(x))
if __name__=="__main__":
    for service in indicators:
        for stage in schools:
            matched([stage],service,'primary_match')
            matched([stage],service,'within_region',region_match=True)
            matched([stage],service,'service_below95',subset='service_unsaturated')
            if stage!='tertiary':
                for cut in ['high','low']:matched([stage],service,'starting_'+cut,subset=cut)
            for fe in [False,True]:
                regression(stage,service,fe=fe)
                if stage!='tertiary':regression(stage,service,True,fe)
        matched(list(schools),service,'all_stage_identical_pairs')
    d=pd.DataFrame(results)
    d['holm_all']=holm(d.p,len(d))
    main=d[d.spec=='primary_match'];d['holm_main8']=holm(main.p,8)
    d.to_csv(out/'results.csv',index=False)
    pd.DataFrame(logs).to_csv(out/'pairs.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    pd.DataFrame(roster).to_csv(out/'overlap.csv',index=False)
    pd.DataFrame(balances).to_csv(out/'balance.csv',index=False)
    pd.DataFrame([(p.name,hashlib.sha256(p.read_bytes()).hexdigest()) for p in files],columns=['filename','sha256']).to_csv(out/'sources.csv',index=False)
