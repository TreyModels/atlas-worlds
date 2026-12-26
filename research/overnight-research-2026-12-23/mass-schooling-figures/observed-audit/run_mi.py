"""Fit the completion charts and the displayed economic family using coherent draws and Rubin pooling."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.linalg import qr
from scipy.stats import t
from pooling import pool
from impute import M,YEARS,observations,posterior,draw_paths,validation,save_draws
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
import textbook_audit as tm
raw=Path(sys.argv[1]);rng=np.random.default_rng(8130626)
s=tm.extract(Path(sys.argv[2])/'raw/comparative-transitions-dec26/sdg202611.zip','SDG_DATA_NATIONAL.csv',['CR.1','CR.2','CR.3'])
g=pd.read_csv(next((raw/'historical/anchors').glob('gdp-per-capita-maddison*.csv'))).dropna(subset=['Code'])
e=pd.read_csv(Path.home()/'massification_package/massification-2026-11-20/09_relations/raw/eci_growth_proj_rankings.csv').query('in_rankings==True')
economies={'log_real_gdp_pc':np.log(g.pivot(index='Code',columns='Year',values='GDP per capita').where(lambda v:v>0)),
 'eci_sitc':e.pivot(index='country_iso3_code',columns='year',values='eci_sitc'),
 tm.TAX:tm.wdi(raw,tm.TAX),tm.WAGE:tm.wdi(raw,tm.WAGE)}
def regress(traj,data,econ,maxgap,delta=0):
    rows=[];sx=[];ex=[];filled=[]
    for code,v in traj.items():
        if code not in econ.index:continue
        idx=data[code][0]
        for anchor in range(2000,2015):
            yr=np.array([anchor-5,anchor,anchor+10]);ii=yr-1990
            if ii.min()<idx.min() or ii.max()>idx.max():continue
            mask=~np.isin(ii,idx)
            if any(idx[idx>j].min()-idx[idx<j].max()>maxgap for j in ii[mask]):continue
            u=econ.loc[code].reindex(yr).to_numpy(float)
            if not np.isfinite(u).all():continue
            rows.append((code,anchor));sx.append(np.clip(v[:,ii]+delta*mask,0,100));ex.append(u);filled.append(mask.any())
    group=pd.DataFrame(rows,columns=['code','year'])
    keep=group.groupby('code').code.transform('size').ge(2);d=group[keep]
    if d.code.nunique()<3:return []
    A=np.stack(sx)[keep];E=np.stack(ex)[keep]
    f=pd.get_dummies(d.astype(str),drop_first=True,dtype=float)
    Q,R,piv=qr(np.column_stack([np.ones(len(d)),f]),pivoting=True,mode='economic')
    rank=sum(abs(R.diagonal())>1e-9);Q=Q[:,:rank]
    def residual(v):return v-Q@(Q.T@v)
    ids=pd.factorize(d.code)[0];ng=max(ids)+1;n=len(d)
    S=[residual(A[:,:,j]) for j in range(3)];E=residual(E);result=[]
    for direct in ['s_to_e','e_to_s']:
        bs=[];vs=[];zs=[];vzs=[]
        for m in range(M):
            a,b,c=(v[:,m] for v in S);v,w,h=E.T
            x,y,prior=(b-a,h-w,w-v) if direct=='s_to_e' else (w-v,c-b,b-a)
            C=np.column_stack([a,v,prior]);xy=np.column_stack([x,y]);x,y=(xy-C@np.linalg.lstsq(C,xy,rcond=None)[0]).T
            beta=(x@y)/(x@x);cor=(x@y)/np.sqrt((x@x)*(y@y));u=x/np.linalg.norm(x);v2=y/np.linalg.norm(y)
            k=rank+np.linalg.matrix_rank(C)+1
            adj=ng/(ng-1)*(n-1)/(n-k)
            vs.append(adj*np.sum(np.bincount(ids,weights=x*(y-beta*x)/(x@x))**2));bs.append(beta)
            vzs.append(adj*np.sum(np.bincount(ids,weights=(u*v2-cor*(u*u+v2*v2)/2)/(1-cor**2))**2));zs.append(np.arctanh(cor))
        slope,se,df,fmi,mc=pool(np.array(bs),vs,ng);z,sz,dz,fz,mz=pool(np.array(zs),vzs,ng);width=t.ppf(.975,dz)*sz
        result.append(dict(direction=direct,systems=ng,windows=n,with_imputed_endpoint=int(np.array(filled)[keep].sum()),r=np.tanh(z),
                           low=np.tanh(z-width),high=np.tanh(z+width),low90=np.tanh(z-t.ppf(.95,dz)*sz),
                           high90=np.tanh(z+t.ppf(.95,dz)*sz),r_df=dz,r_se_z=sz,slope=slope,se=se,df=df,p=2*t.sf(abs(slope/se),df),
                           fraction_missing_variance=fmi,mc_se_slope=mc,r_mc_se=(1-np.tanh(z)**2)*mz))
    return result
tests=[];cv=[];desc={};hyp=[]
for st in ['CR.1','CR.2','CR.3']:
    for name,ec in [('chart',None),*economies.items()]:
        if ec is not None:
            vals=ec.reindex(index=s[st].index,columns=YEARS).to_numpy();ec.attrs.update(mean=np.nanmean(vals),sd=np.nanstd(vals))
        data=observations(s[st],ec)
        fit=posterior(data);paths=draw_paths(fit,data,rng)
        save_draws(out/"draws"/f"{st}-{name}.npz",data,paths)
        val=validation(data,np.random.default_rng(25617));val['stage']=st;val['model']=name;cv.append(val)
        for par,weight in zip(*fit):hyp.append(dict(stage=st,model=name,noise_to_innovation=par[0],posterior_weight=weight))
        if ec is None:
            desc[st]=(data,paths);continue
        for gap,shift in [(35,0),(5,0),(10,0),(35,-2),(35,2)]:
            for r in regress(paths,data,ec,gap,shift):
                tests.append(dict(stage=st,economy=name,maxgap=gap,shift=shift,**r))
pd.concat(cv).to_csv(out/'mi_validation.csv.gz',index=False,float_format='%.8g',compression={'method':'gzip','mtime':0})
pd.DataFrame(hyp).to_csv(out/'mi_variance_model.csv',index=False)
res=pd.DataFrame(tests)
# Tertiary GER is an enrolment measure. Append unchanged filtered-data estimates to each family.
ter=pd.read_csv(out/'economic.csv').query("stage=='GER.5T8' and source=='survey_or_unflagged' and timing=='both_baselines'")
more=[]
for gap,shift in res[['maxgap','shift']].drop_duplicates().itertuples(index=False,name=None):
    for u in ter.itertuples():
        more.append(dict(stage=u.stage,economy=u.economy,direction=u.direction,maxgap=gap,shift=shift,systems=u.systems,windows=u.windows,
                         with_imputed_endpoint=0,r=u.estimate,low=u.correlation_low,high=u.correlation_high,low90=u.correlation_90_low,high90=u.correlation_90_high,p=u.p_slope_zero))
res=pd.concat([res,pd.DataFrame(more)],ignore_index=True)
for _,ix in res[res.direction=='s_to_e'].groupby(['maxgap','shift']).groups.items():
    pv=res.loc[ix,'p'].sort_values()
    assert len(pv)==16
    res.loc[pv.index,'holm_16']=(pv*np.arange(16,0,-1)).cummax().clip(upper=1)
res.to_csv(out/'mi_economic.csv',index=False,float_format='%.9g')
old=set(pd.read_csv(out.parent.parent/'seven-systems-dec26/matched_stage_systems.csv').COUNTRY_ID)
chart=[]
for limit in [5,10,35]:
    sets=[]
    for st,(data,paths) in desc.items():
        def eligible(code):
            idx=data[code][0];target=np.array([10,30])
            return idx.min()<=10 and idx.max()>=30 and all(j in idx or idx[idx>j].min()-idx[idx<j].max()<=limit for j in target)
        sets.append({c for c in paths if eligible(c)})
    ids=sorted(set.intersection(old,*sets))
    for st,(data,paths) in desc.items():
        for year in [2000,2020]:
            vals=np.stack([paths[c][:,year-1990] for c in ids],axis=1)
            for cutoff in [50,80,90,95]:
                stat=(vals>=cutoff).sum(axis=1)
                chart.append(dict(maxgap=limit,stage=st,year=year,systems=len(ids),cutoff=cutoff,mean_count=stat.mean(),
                                  imputation_low=np.quantile(stat,.025),imputation_high=np.quantile(stat,.975),
                                  directly_measured=sum(year-1990 in data[c][0] for c in ids)))
pd.DataFrame(chart).to_csv(out/'mi_completion_chart.csv',index=False)
