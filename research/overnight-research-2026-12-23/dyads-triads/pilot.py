import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import pandas as pd,numpy as np,json
from pathlib import Path
from scipy import stats
p=Path('/Users/treymenefee/overnight-research-local/historical/anchors');out=Path(__file__).parent
files={'fert':'children-born-per-woman-2026-12-23.csv','school':'mean-years-of-schooling-2026-12-24.csv','income':'gdp-per-capita-maddison-project-database-2026-12-23.csv','life':'life-expectancy-2026-12-23.csv'}
d=None
for key,f in files.items():
 a=pd.read_csv(p/f);a.columns=['entity','code','year',key];a=a[a.code.str.fullmatch('[A-Z]{3}',na=False)][['code','year',key]];a=a.drop_duplicates(['code','year']);d=a if d is None else d.merge(a,on=['code','year'],how='inner')
d=d[(d.year>=1950)&(d.year<=2020)&(d.income>0)].copy();d['income']=np.log(d.income)
lag=d[['code','year','fert','school','income','life']].copy();lag.year+=5;lag=lag.rename(columns={k:k+'_lag' for k in ['fert','school','income','life']});d=d.merge(lag,on=['code','year']).dropna();d=d[d.year%5==0]
results=[]
for third in ['income','life']:
 a=d[['code','year','fert','fert_lag','school_lag',third+'_lag']].dropna();train=a[a.year<=1995];test=a[a.year>=2000];common=set(train.code)&set(test.code);train=train[train.code.isin(common)].copy();test=test[test.code.isin(common)].copy()
 # country fixed intercepts fit on training, applied only to existing countries; common linear time trend extrapolated
 codes=sorted(common);co={c:i for i,c in enumerate(codes)}
 def matrix(t,cols):
  fixed=np.zeros((len(t),len(codes)));fixed[np.arange(len(t)),[co[c] for c in t.code]]=1
  return np.column_stack([fixed,(t.year.to_numpy()-1975)/10]+[t[c].to_numpy() for c in cols])
 cols=['fert_lag','school_lag'];x0=matrix(train,cols);x1=matrix(train,cols+[third+'_lag']);z0=matrix(test,cols);z1=matrix(test,cols+[third+'_lag']);b0=np.linalg.lstsq(x0,train.fert,rcond=None)[0];b1=np.linalg.lstsq(x1,train.fert,rcond=None)[0];e0=test.fert.to_numpy()-z0@b0;e1=test.fert.to_numpy()-z1@b1
 # country-level difference in average squared errors, paired t test, equal-country weight
 tmp=test[['code']].copy();tmp['gain']=e0**2-e1**2;g=tmp.groupby('code').gain.mean();t,pv=stats.ttest_1samp(g,0)
 results.append({'third':third,'train_rows':len(train),'test_rows':len(test),'countries':len(codes),'third_coefficient':b1[-1],'dyad_rmse':float(np.sqrt(np.mean(e0**2))),'triad_rmse':float(np.sqrt(np.mean(e1**2))),'country_equal_mean_mse_gain':g.mean(),'country_p_unadjusted':pv,'better_countries':int((g>0).sum())})
for r in results:r['p_bonferroni_two']=min(1,float(r['country_p_unadjusted'])*2)
(out/'pilot_results.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
