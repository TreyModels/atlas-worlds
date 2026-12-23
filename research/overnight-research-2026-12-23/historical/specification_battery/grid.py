import os,sys,json,time,gzip,collections
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parent;P=BASE.parent
src=(P/'focal_allrank.py').read_text();src=src[:src.index("X=['sec'")];g={'__file__':str(P/'focal_allrank.py')};exec(compile(src,'focal_allrank_prefix','exec'),g);g=g['g']
# One exact FWL projection for y, x and controls; record full design rank for CR1.
def fit(row,fe,ctrl,mask):
 n=int(mask.sum());iso=row['iso'][mask];G=len(np.unique(iso))
 if n<60 or G<8:return None,'small_sample'
 year=row['year'][mask].astype(float);dec=row['dec'][mask];reg=row['reg'][mask];ng=int(iso.max())+1;nd=int(dec.max())+1
 cols=[row['y'][mask],row['x'][mask]]+[row[k][mask] for k in ('inc','urb') if k in ctrl[1]];a=np.column_stack(cols);base_rank=0
 if fe=='country_trend':
  cnt=np.bincount(iso,minlength=ng);mean=np.bincount(iso,weights=year,minlength=ng)/np.maximum(cnt,1);tc=year-mean[iso];den=np.bincount(iso,weights=tc*tc,minlength=ng)
  def proj(z):
   mu=np.bincount(iso,weights=z,minlength=ng)/np.maximum(cnt,1);slope=np.bincount(iso,weights=z*tc,minlength=ng)/np.maximum(den,1e-20);return z-mu[iso]-slope[iso]*tc
  base_rank=G+int(np.sum(den>1e-15));a=np.column_stack([proj(a[:,j]) for j in range(a.shape[1])]);D=np.column_stack([proj((dec==d).astype(float)) for d in np.unique(dec)]);base_rank+=int(np.linalg.matrix_rank(D,tol=1e-9*np.sqrt(n)));a-=D@np.linalg.lstsq(D,a,rcond=None)[0]
 elif fe=='dec_reg':
  base_rank=len(np.unique(dec));a=np.column_stack([g['dm'](a[:,j],dec,nd) for j in range(a.shape[1])]);D=np.column_stack([g['dm']((reg==r).astype(float),dec,nd) for r in np.unique(reg)]);base_rank+=int(np.linalg.matrix_rank(D,tol=1e-9*np.sqrt(n)));a-=D@np.linalg.lstsq(D,a,rcond=None)[0]
 elif fe=='dec':base_rank=len(np.unique(dec));a=np.column_stack([g['dm'](a[:,j],dec,nd) for j in range(a.shape[1])])
 elif fe=='country':base_rank=G;a=np.column_stack([g['dm'](a[:,j],iso,ng) for j in range(a.shape[1])])
 else:raise ValueError(fe)
 Y=a[:,0];X=a[:,1:];main=X[:,0];other=X[:,1:];unique=main-other@np.linalg.lstsq(other,main,rcond=None)[0] if other.shape[1] else main
 if np.linalg.norm(unique)<=1e-9*max(np.linalg.norm(row['x'][mask]),1.):return None,'nonidentifiable'
 rank=base_rank+int(np.linalg.matrix_rank(X));beta=np.linalg.lstsq(X,Y,rcond=None)[0];u=Y-X@beta;V=np.linalg.pinv(X.T@X);v=(V@g['cluster_meat'](X,u,iso,ng)@V)[0,0];se=float(np.sqrt(max(0,v)))
 if not np.isfinite(se) or se<=0:return None,'invalid_se'
 if n<=rank:return None,'no_residual_df'
 cr1=se*np.sqrt((G/(G-1))*((n-1)/(n-rank)))
 return [float(beta[0]),se,float(cr1),n,G,rank],'complete'
start=time.time();limit=int(sys.argv[1]) if len(sys.argv)>1 else len(g['PAIRS']);shard=int(sys.argv[2]) if len(sys.argv)>2 else 0;workers=int(sys.argv[3]) if len(sys.argv)>3 else 1;out=BASE/'pairs';out.mkdir(exist_ok=True)
for i,(y,x) in enumerate(g['PAIRS'][:limit]):
 if i%workers!=shard:continue
 dest=out/f'{i:03}.json.gz'
 if dest.exists():continue
 counts=collections.Counter();cells=[];row=g['build_rows'](y,x,0,'C')
 if row is None:counts['insufficient_base_rows']=1
 if row is not None:
  lev=np.array([g['MEAS'][y][(g['PANEL'][iso],int(t))] for iso,t in zip(row['iso'],row['year'])]);level={**row,'y':lev}
  for fi,fe in enumerate(g['FE_LEVEL']):
   for ci,ctr in enumerate(g['CTRLS']):
    for si,(_,ss) in enumerate(g['SAMPLES']):
     mask=g['sample_mask'](row,ss)
     try:
      a,sa=fit(level,fe,ctr,mask);b,sb=fit(row,fe,ctr,mask);counts['level_'+sa]+=1;counts['change_'+sb]+=1
      if a is not None and b is not None:cells.append([fi,ci,si,*a,*b])
     except Exception as e:counts['exception_'+type(e).__name__]+=1
 tmp=dest.with_suffix('.tmp')
 with gzip.open(tmp,'wt',compresslevel=3) as f:json.dump({'pair':[y,x],'cells':cells,'status_counts':dict(counts)},f,separators=(',',':'))
 tmp.replace(dest)
 if (i//workers+1)%5==0:print('shard',shard,'pair',i+1,'elapsed',round(time.time()-start,1),flush=True)
print('finished shard',shard,'elapsed',round(time.time()-start,1),flush=True)
