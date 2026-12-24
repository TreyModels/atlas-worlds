import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import pandas as pd,numpy as np,json
from pathlib import Path
D=Path('/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data');A=Path('/Users/treymenefee/overnight-research-local/historical/anchors');O=Path(__file__).parent
meta=json.load(open(D/'meta.json'));valid={k:v['region'].strip() for k,v in meta.items() if v['region']!='Aggregates'}
cols=['electricity','wage_emp','lsc','sec','ter','prm_cmp','gdppc_log','urban','tax','agri_va','emp_agri','flfp','life_exp','u5mr','gpi_sec','gpi_ter','fertility','mys_total','mys_female'];frames=[]
for c in cols:
 if c.startswith('mys_'):
  file,col=('mean-years-of-schooling-2026-12-24.csv','mf_youth_and_adults__15_64_years__average_years_of_education') if c=='mys_total' else ('average-years-of-schooling-males-vs-females-2026-12-24.csv','mys__sex_female')
  a=pd.read_csv(A/file)[['code','year',col]];a.columns=['code','year',c]
 else:
  a=pd.DataFrame(json.load(open(D/(c+'.json'))),columns=['code','year',c])
  if c=='gdppc_log':a[c]=np.log(a[c].where(a[c]>0))
 a=a[a.code.isin(valid)].drop_duplicates(['code','year']);frames.append(a.set_index(['code','year']))
d=pd.concat(frames,axis=1).reset_index();d=d[(d.year>=1960)&(d.year<=2020)&(d.year%5==0)];d['region']=d.code.map(valid);d=d.sort_values(['code','year'])
prev=d.copy();prev.year+=10;delta=d.merge(prev,on=['code','year'],suffixes=('','_old'));change=delta[['code','year','region']].copy()
for c in cols:change[c]=delta[c]-delta[c+'_old']

def pca(train,test,features):
 med=train[features].median().fillna(0);mu=train[features].fillna(med).mean();sd=train[features].fillna(med).std().replace(0,1);X=((train[features].fillna(med)-mu)/sd).to_numpy();T=((test[features].fillna(med)-mu)/sd).to_numpy();_,s,v=np.linalg.svd(X,full_matrices=False);return v,s*s/(s*s).sum(),X,T,med,mu,sd
out={};features=cols
for name,df in [('levels',d),('changes10',change)]:
 df=df[df[cols].notna().sum(axis=1)>=10];train=df[df.year<=2000];test=df[df.year>2000];v,variance,x,t,_,_,_=pca(train,test,features);orient=1 if v[0,cols.index('life_exp')]>0 else -1;v[0]*=orient;testv,_,_,_,_,_,_=pca(test,test,features);cos=abs(float(v[0]@testv[0]));out[name]={'train_n':len(train),'test_n':len(test),'countries':int(df.code.nunique()),'train_first3_variance':variance[:3].tolist(),'pc1_loadings':dict(zip(cols,v[0].tolist())),'time_holdout_pc1_cosine_separately_scaled':cos,'mean_observed_features_train':float(train[cols].notna().sum(axis=1).mean()),'mean_observed_features_test':float(test[cols].notna().sum(axis=1).mean())}
# Country-held-out contemporaneous fertility prediction from non-fertility features: 3 PCs; no event claims.
f=[c for c in cols if c!='fertility'];eligible=d[(d[f].notna().sum(axis=1)>=10)&d.fertility.notna()].copy();pred=[]
for country in sorted(eligible.code.unique()):
 tr=eligible[eligible.code!=country];te=eligible[eligible.code==country]
 if len(te)==0:continue
 v,var,x,t,*_=pca(tr,te,f);X=np.column_stack([np.ones(len(tr)),x@v[:3].T]);T=np.column_stack([np.ones(len(te)),t@v[:3].T]);b=np.linalg.lstsq(X,tr.fertility,rcond=None)[0];res=te.fertility.to_numpy()-T@b
 for (_,row),e in zip(te.iterrows(),res):pred.append({'code':country,'year':int(row.year),'region':row.region,'residual':float(e),'features_observed':int(row[f].notna().sum())})
r=pd.DataFrame(pred);r['abs_residual']=r.residual.abs();r.sort_values('abs_residual',ascending=False).to_csv(O/'country_holdout_residuals.csv',index=False);out['country_holdout']={'rows':len(r),'countries':int(r.code.nunique()),'top20':r.nlargest(20,'abs_residual').to_dict('records'),'note':'contemporaneous cross-country fertility residual, PCA excludes fertility; not an event, shock or forecast; training includes other countries same year; coverage and sampling drive deviations.'}
# country block bootstrap of top residual frequency above fixed exploratory threshold 2 births/woman
rng=np.random.default_rng(4321);by=r.groupby('code').apply(lambda x:int((x.abs_residual>2).sum()));boot=[int(by.iloc[rng.integers(0,len(by),len(by))].sum()) for _ in range(500)];out['bootstrap']={'threshold_births_per_woman':2,'observed':int((r.abs_residual>2).sum()),'resampling':'500 country-block bootstrap counts; sampling variability only, not a null or multiple-testing correction','p05_p95':np.quantile(boot,[.05,.95]).tolist()};(O/'results.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:{z:v for z,v in a.items() if z not in ['pc1_loadings','top20']} for k,a in out.items()},indent=2))
