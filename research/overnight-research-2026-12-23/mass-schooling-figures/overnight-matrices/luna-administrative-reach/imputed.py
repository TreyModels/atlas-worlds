"""Sensitivity retaining observed start levels and imputing bounded five-year outcome gaps."""
import sys
import numpy as np
import pandas as pd
from scipy.stats import t
from match import out,fig,schools,resources,unit,controls,edges,holm
from reach import urban,gdp
sys.path.insert(0,str(fig/'observed-audit'))
from impute import YEARS,observations,posterior,draw_paths,validation
from pooling import pool
rows=[];valid=[];pair_rows=[]
for service in unit:
    r=resources[service].rename_axis(index='code',columns='year').stack()
    for stage,sw in schools.items():
        if stage=='tertiary':continue
        data=observations(sw,None)
        for code,(idx,z,X,y) in list(data.items()):
            inputs=[(YEARS-2005)/10]
            for series,scale in [(r,max(1.,r.std())),(urban,100),(np.log(gdp[gdp>0]),10)]:
                for lag in [-5,0,5]:
                    v=series.reindex(pd.MultiIndex.from_product([[code],YEARS+lag])).to_numpy(float)/scale
                    inputs.extend([np.nan_to_num(v),np.isnan(v).astype(float)])
            data[code]=(idx,z,np.stack(inputs,axis=1),y)
        rng=np.random.default_rng(39417)
        paths=draw_paths(posterior(data),data,rng)
        cv=validation(data,np.random.default_rng(637118))
        valid.append(cv.assign(stage=stage,service=service))
        d=controls.dropna(subset=[stage,service,'urban','log_income']).copy()
        eligible=[];ys={};imputed={}
        for ix,row in d.iterrows():
            c=row.code;k=int(row.year-1990);key=(c,row.year)
            if c not in data:continue
            ids=data[c][0];target=k+5
            if k not in ids:continue
            if target not in ids:
                pos=np.searchsorted(ids,target)
                if pos==0 or pos==len(ids) or ids[pos]-ids[pos-1]>10:continue
            ys[key]=paths[c][:,target]-row[stage]
            imputed[key]=target not in ids;eligible.append(ix)
        matched=[]
        for yr,g in d.loc[eligible].sort_values(['year','code']).groupby('year'):
            g=g.reset_index(drop=True)
            pairs,_=edges(g,service,[stage],False,True)
            for h,l in pairs:
                high=g.iloc[h];low=g.iloc[l]
                matched.append((high.code,low.code,yr,high[service]-low[service]))
        if not matched:continue
        q=pd.DataFrame(matched,columns=['a','b','year','x'])
        G=len(set(q.a)|set(q.b));n=len(q)
        Y=np.stack([ys[a,year]-ys[b,year] for a,b,year,x in matched])
        B=Y.sum(0)/q.x.sum();scores=(Y-q.x.to_numpy()[:,None]*B)/q.x.sum()
        mem=pd.DataFrame(np.vstack([scores,scores]),index=list(q.a)+list(q.b)).groupby(level=0).sum()
        dyads=pd.DataFrame(scores,index=['-'.join(sorted([a,b])) for a,b,yr,x in matched]).groupby(level=0).sum()
        V=((mem**2).sum(0)-(dyads**2).sum(0)).to_numpy()*G/(G-1)
        pos=(V>0).all()
        row=dict(service=service,stage=stage,pairs=n,systems=G,variance_positive=pos,
                 pairs_with_imputed_end=sum(imputed[a,yr] or imputed[b,yr] for a,b,yr,x in matched))
        if pos:
            b,se,df,fmi,mc=pool(B,V,G)
            w=t.ppf(.975,df)*se
            row.update(estimate=unit[service]*b,low=unit[service]*(b-w),high=unit[service]*(b+w),p=2*t.sf(abs(b/se),df),fmi=fmi)
        rows.append(row);pair_rows.append(q.assign(stage=stage,service=service))
d=pd.DataFrame(rows);d['holm_nine']=holm(d.p,9);d.to_csv(out/'imputed_match.csv',index=False)
pd.concat(pair_rows).to_csv(out/'imputed_pairs.csv.gz',index=False,compression={'method':'gzip','mtime':0})
v=pd.concat(valid);v.to_csv(out/'imputation_validation.csv.gz',index=False,compression={'method':'gzip','mtime':0})
v=v[v.span<=10].copy();v['cover']=v.truth.between(v.lo90,v.hi90);v['error']=(v.truth-v.pred).abs();v['linear_error']=(v.truth-v.linear).abs()
v.groupby(['service','stage']).agg(systems=('code','nunique'),cells=('year','size'),coverage90=('cover','mean'),
                                   mae=('error','mean'),linear_mae=('linear_error','mean')).to_csv(out/'imputation_summary.csv')
