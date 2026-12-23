"""Re-score paired group tests against the same frozen legacy pooled direction."""
import csv,json,warnings
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
meta=json.load(open(P/'metadata_outcomes_0.json'));groups=meta['groups'];families=sorted({g['family'] for g in groups});family_ix=[[i for i,g in enumerate(groups) if g['family']==f] for f in families];ref=np.asarray(meta['reference_old']);starts=np.cumsum([0]+[g['group_count'] for g in groups]);
def adjust(p,by=False):
 ix=np.flatnonzero(np.isfinite(p));order=ix[np.argsort(p[ix])];out=np.full(len(p),np.nan);m=len(order)
 if m:out[order]=np.minimum(1,np.minimum.accumulate((p[order]*m*(sum(1/i for i in range(1,m+1)) if by else 1)/np.arange(1,m+1))[::-1])[::-1])
 return out
scores={}
for path in sorted((P/'draws_outcomes').glob('*.npz')):
 z=np.load(path);b=z['cell_bits'];arr=[]
 for eligible,pos,neg in [(1,10,11),(2,12,13),(3,14,15)]:
  ok=((b>>eligible)&1).astype(bool);sig=(((b>>pos)&1).astype(bool)&(ref>0))|(((b>>neg)&1).astype(bool)&(ref<0));v=[]
  for i in range(len(groups)):
   sl=slice(starts[i],starts[i+1]);d=ok[sl].sum(axis=0);n=(sig[sl]&ok[sl]).sum(axis=0);v.append(np.divide(n,d,out=np.full(d.shape,np.nan),where=d>0))
  v=np.stack(v)
  with warnings.catch_warnings():
   warnings.simplefilter('ignore',RuntimeWarning);arr.append(np.nanmean(np.stack([np.nanmean(v[ix],axis=0) for ix in family_ix]),axis=0))
 scores[int(z['draw'])]=np.stack(arr)
ids=sorted(k for k in scores if k);rows=[]
for variant,label in enumerate(['legacy paired CR0','joint paired CR0','joint paired CR1 t']):
 real=scores[0][variant];null=np.stack([scores[i][variant] for i in ids]);valid=np.isfinite(null);n=valid.sum(axis=0);k=((null>=real)&valid).sum(axis=0);p=np.where(np.isfinite(real)&(n>0),(k+1)/(n+1),np.nan);q=np.full(len(p),np.nan);by=q.copy()
 for parity in (0,1):q[parity::2]=adjust(p[parity::2]);by[parity::2]=adjust(p[parity::2],True)
 for j,(x,y,tr) in enumerate(meta['specs']):rows.append({'variant':label,'x':x,'y':y,'trend':tr,'reference_old':float(ref[j]),'reference_joint':meta['reference_joint'][j],'real_share':real[j],'emp_p_up':p[j],'q_BH_separate_FE':q[j],'q_BY_separate_FE':by[j],'draws':int(n[j])})
suffix='final' if len(ids)==400 else 'partial'
with open(P/f'fixed_reference_{suffix}.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print('draws',len(ids),'reference changes',sum(a!=b for a,b in zip(meta['reference_old'],meta['reference_joint'])))
