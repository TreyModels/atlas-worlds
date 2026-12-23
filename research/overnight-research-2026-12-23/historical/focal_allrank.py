import os,json,time,sys
from pathlib import Path
import numpy as np
p=Path(__file__).parent
src=(p/'original_battery.py').read_text();src=src[:src.index('# Only the lag-0 tables')]
src=src.replace('DATA = "/root/work/data"',"DATA = '/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data'").replace('RAW = "/root/work/corr_battery"',f'RAW = {str(p)!r}').replace('OUT = "/root/work/corr_battery/out"',f'OUT = {str(p)!r}').replace('LOG = "/root/work/corr_battery/logs"',f'LOG = {str(p)!r}')
a=src.index('MEAS["mys_total"] =');b=src.index('ALLM =',a);src=src[:a]+'MEAS["mys_total"] = {}\nMEAS["mys_female"] = {}\n'+src[b:]
g={};exec(compile(src,'archived_battery_prefix','exec'),g)
g['MEAS']['mys_total']=g['load_csv'](str(p/'anchors/mean-years-of-schooling-2026-12-24.csv'),'mf_youth_and_adults__15_64_years__average_years_of_education')
g['MEAS']['mys_female']=g['load_csv'](str(p/'anchors/average-years-of-schooling-males-vs-females-2026-12-24.csv'),'mys__sex_female')
original_fit=g['fit_row']
def corrected_fit(row,fe,ctrl,mask):
 n=int(mask.sum());iso=row['iso'][mask]
 if n<60 or len(np.unique(iso))<8:return None
 year=row['year'][mask].astype(float);dec=row['dec'][mask];reg=row['reg'][mask];ng=int(iso.max())+1;nd=int(dec.max())+1
 cols=[row['y'][mask],row['x'][mask]]+[row[k][mask] for k in ('inc','urb') if k in ctrl[1]];a=np.column_stack(cols)
 if fe=='country_trend':
  counts=np.bincount(iso,minlength=ng);mean=np.bincount(iso,weights=year,minlength=ng)/np.maximum(counts,1);tc=year-mean[iso];den=np.bincount(iso,weights=tc*tc,minlength=ng)
  def project(z):
   mu=np.bincount(iso,weights=z,minlength=ng)/np.maximum(counts,1);slope=np.bincount(iso,weights=z*tc,minlength=ng)/np.maximum(den,1e-20);return z-mu[iso]-slope[iso]*tc
  a=np.column_stack([project(a[:,j]) for j in range(a.shape[1])]);D=np.column_stack([project((dec==d).astype(float)) for d in np.unique(dec)]);a-=D@np.linalg.lstsq(D,a,rcond=None)[0]
 elif fe=='dec_reg':
  a=np.column_stack([g['dm'](a[:,j],dec,nd) for j in range(a.shape[1])]);D=np.column_stack([g['dm']((reg==r).astype(float),dec,nd) for r in np.unique(reg)]);a-=D@np.linalg.lstsq(D,a,rcond=None)[0]
 elif fe=='dec':a=np.column_stack([g['dm'](a[:,j],dec,nd) for j in range(a.shape[1])])
 elif fe=='country':a=np.column_stack([g['dm'](a[:,j],iso,ng) for j in range(a.shape[1])])
 else:raise ValueError(fe)
 Y=a[:,0];X=a[:,1:];main=X[:,0];other=X[:,1:];unique=main-other@np.linalg.lstsq(other,main,rcond=None)[0] if other.shape[1] else main
 if np.linalg.norm(unique)<=1e-9*max(np.linalg.norm(row['x'][mask]),1.0):return None
 beta=np.linalg.lstsq(X,Y,rcond=None)[0];u=Y-X@beta;V=np.linalg.pinv(X.T@X);se=np.sqrt(max(0,(V@g['cluster_meat'](X,u,iso,ng)@V)[0,0]));return float(beta[0]),float(se),n,len(np.unique(iso))
g['fit_row']=corrected_fit
X=['sec','lsc','prm_cmp','ter','gpi_sec','gpi_ter','mys_total','mys_female'];res=[];start=time.time();errs=[]
for x in X:
 row=g['build_rows']('fertility',x,10,'L');keep=[];curr=[];future=[]
 for j in range(row['n']):
  c=g['PANEL'][row['iso'][j]];t=int(row['year'][j]);k=(c,t)
  if k not in g['MEAS']['fertility'] or (c,t+10) not in g['MEAS'][x]:continue
  keep.append(j);curr.append(g['MEAS']['fertility'][k]);future.append(g['MEAS'][x][c,t+10])
 keep=np.asarray(keep);base={k:(v[keep] if isinstance(v,np.ndarray) else len(keep)) for k,v in row.items()};base['n']=len(keep)
 rows={}
 rows['current']={**base,'y':np.array(curr)};rows['forward']={**base};rows['future']={**base,'x':np.array(future),'y':np.array(curr)}
 for fi,fe in enumerate(g['FE_LEVEL']):
  for ci,ctr in enumerate(g['CTRLS']):
   for si,(sn,ss) in enumerate(g['SAMPLES']):
    mask=g['sample_mask'](base,ss);found=[]
    for kind in ('current','forward','future'):
     try:found.append(g['fit_row'](rows[kind],fe,ctr,mask))
     except Exception as e:errs.append([x,fe,ci,sn,kind,str(e)]);found.append(None)
    if all(f is not None and np.isfinite(f[0]) and np.isfinite(f[1]) and f[1]>0 for f in found):
     res.append({'x':x,'fe':fe,'controls':ctr[0],'sample':sn,'n':found[0][2],'countries':found[0][3],**{kind:{'b':float(f[0]),'se':float(f[1]),'neg_sig':bool(f[0]/f[1]<-1.96)} for kind,f in zip(('current','forward','future'),found)}})
 print(x,'cells',sum(z['x']==x for z in res),'elapsed',round(time.time()-start,1),flush=True)
summary={}
for x in X:
 rr=[v for v in res if v['x']==x];summary[x]={'n_cells':len(rr)}
 for k in ('current','forward','future'):
  summary[x][k]={'neg_sig_fraction':float(np.mean([z[k]['neg_sig'] for z in rr])),'median_b':float(np.median([z[k]['b'] for z in rr]))}
out={'metadata':{'source_commit':'9363079cb4d89b073de708ee520ef3b1c3affb22','source':'archived Task21 estimator, 8 education measures, 2 from 2026-12-24 sources, 4 FE x 3 controls x 49 sample strata','common_support':'x(t), x(t+10), y(t), y(t+10), controls(t); identical sample per paired cell','errors':len(errs),'seconds':time.time()-start,'limitation':'MYS input series use 2026-12-24 OWID vintage; archived original files unavailable. Exact archived 52.9% placebo calculation is not reproduced; eight-measure grid includes parity inputs. CR0; country-trend FE corrected by joint projection; no multiple-testing adjustment.'},'summary':summary,'cells':res,'errors':errs}
(p/'focal_allrank.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out['metadata']),flush=True)
