"""Exploratory country/year multiway CR1 sensitivity for focal matched outcomes.

Same exact projected design as grid.py, with country + decade FE or country
intercepts and trends + decade FE. Country-year intersections are HC0; each
sandwich component gets its own cluster-count and rank degrees-of-freedom
factor. Nonpositive multiway variances are reported undefined.
"""
import json,collections
from pathlib import Path
import numpy as np
from scipy.stats import t
P=Path(__file__).resolve().parent
src=(P/'grid.py').read_text().split('start=time.time();limit=')[0];ns={'__file__':str(P/'grid.py')};exec(compile(src,'grid_prefix','exec'),ns);g=ns['g']
def fit(row,trend):
 iso=row['iso'];year=row['year'].astype(float);dec=row['dec'];n=len(iso);G=len(np.unique(iso));times=np.unique(year);T=len(times);ng=int(iso.max())+1
 if n<60 or G<8 or T<8:return None,'small_sample'
 cols=['y','x','inc','urb'];a=np.column_stack([row[k] for k in cols]);cnt=np.bincount(iso,minlength=ng)
 def demean(z):return z-np.bincount(iso,weights=z,minlength=ng)[iso]/cnt[iso]
 if trend:
  mu=np.bincount(iso,weights=year,minlength=ng)/np.maximum(cnt,1);tc=year-mu[iso];den=np.bincount(iso,weights=tc*tc,minlength=ng)
  def proj(z):return demean(z)-np.bincount(iso,weights=z*tc,minlength=ng)[iso]/np.maximum(den[iso],1e-20)*tc
  base=G+int((den>1e-15).sum())
 else:proj=demean;base=G
 a=np.column_stack([proj(a[:,j]) for j in range(a.shape[1])]);D=np.column_stack([proj((dec==d).astype(float)) for d in np.unique(dec)]);base+=int(np.linalg.matrix_rank(D,tol=1e-9*np.sqrt(n)));a-=D@np.linalg.lstsq(D,a,rcond=None)[0];Y=a[:,0];X=a[:,1:];rank=base+int(np.linalg.matrix_rank(X));main=X[:,0];other=X[:,1:];unique=main-other@np.linalg.lstsq(other,main,rcond=None)[0]
 if np.linalg.norm(unique)<=1e-9*max(np.linalg.norm(row['x']),1):return None,'nonidentifiable'
 if n<=rank:return None,'no_residual_df'
 beta=np.linalg.lstsq(X,Y,rcond=None)[0];u=Y-X@beta;bread=np.linalg.pinv(X.T@X);scores=X*u[:,None]
 def meat(labels):
  _,inv=np.unique(labels,return_inverse=True);s=np.zeros((inv.max()+1,X.shape[1]));np.add.at(s,inv,scores);return s.T@s
 common=(n-1)/(n-rank);vc=bread@meat(iso)@bread*common*G/(G-1);vt=bread@meat(year)@bread*common*T/(T-1)
 # A single observation per country-year is expected; group the actual intersections nonetheless.
 _,inter=np.unique(np.column_stack([iso,year]),axis=0,return_inverse=True);H=len(np.unique(inter));vi=bread@meat(inter)@bread*common*H/(H-1);v=vc+vt-vi;se_c=np.sqrt(max(0,vc[0,0]));raw=float(v[0,0]);se2=np.sqrt(raw) if raw>0 else np.nan
 # Wider time clusters probe within-decade dependence, but only a handful of
 # decades are available, so report this as unstable sensitivity, not proof.
 K=len(np.unique(dec));_,interdec=np.unique(np.column_stack([iso,dec]),axis=0,return_inverse=True);J=len(np.unique(interdec));vdec=vc+bread@meat(dec)@bread*common*K/(K-1)-bread@meat(interdec)@bread*common*J/(J-1);dvar=float(vdec[0,0]);dse=np.sqrt(dvar) if dvar>0 else np.nan
 return {'decades':K,'country_decade_se':float(dse) if np.isfinite(dse) else None,'country_decade_p_min_df':float(2*t.sf(abs(beta[0]/dse),min(G-1,K-1))) if np.isfinite(dse) else None,'country_decade_variance':dvar,'beta':float(beta[0]),'country_se':float(se_c),'country_p':float(2*t.sf(abs(beta[0]/se_c),G-1)) if se_c>0 else None,'two_way_se':float(se2) if np.isfinite(se2) else None,'two_way_p_min_df':float(2*t.sf(abs(beta[0]/se2),min(G-1,T-1))) if np.isfinite(se2) else None,'two_way_variance':raw,'n':n,'countries':G,'years':T,'rank':rank},'complete' if raw>0 else 'nonpositive_two_way_variance'
if __name__=='__main__':
 predictors=['sec','lsc','prm_cmp','ter','gpi_sec','gpi_ter','mys_total','mys_female']
 results=[]
 for x in predictors:
  row=g['build_rows']('fertility',x,0,'C')
  if row is None:results.append({'x':x,'status':'insufficient_base_rows'});continue
  levels=np.array([g['MEAS']['fertility'][(g['PANEL'][iso],int(yr))] for iso,yr in zip(row['iso'],row['year'])]);level={**row,'y':levels}
  for outcome,data in [('level',level),('decade_change',row)]:
   for trend in [False,True]:
    try:r,s=fit(data,trend)
    except Exception as e:r=None;s='exception_'+type(e).__name__
    results.append({'x':x,'outcome':outcome,'country_trend':trend,'status':s,'result':r})

 # Exploratory family of the 32 displayed country/year tests.
 for field in ('country_p','two_way_p_min_df','country_decade_p_min_df'):
  vals=np.array([r['result'][field] if r['result'] is not None and r['result'][field] is not None else np.nan for r in results]);ix=np.flatnonzero(np.isfinite(vals));order=ix[np.argsort(vals[ix])];m=len(order)
  for name,factor in [('BH',1),('BY',sum(1/i for i in range(1,m+1)))]:
   q=np.full(len(vals),np.nan);q[order]=np.minimum(1,np.minimum.accumulate((vals[order]*m*factor/np.arange(1,m+1))[::-1])[::-1])
   for i,r in enumerate(results):r[field+'_'+name]=float(q[i]) if np.isfinite(q[i]) else None
 out={'method':'Joint country intercepts, optional country trends, decade fixed effects, income and urban controls; country/year/intersection CR1 inclusion-exclusion. Minimum-cluster df t is sensitivity, not a finite-sample guarantee.','results':results}
 (P/'two_way_cluster.json').write_text(json.dumps(out,indent=2)+'\n');print(collections.Counter(r['status'] for r in results))
