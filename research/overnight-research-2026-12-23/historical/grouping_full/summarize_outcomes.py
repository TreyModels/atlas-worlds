import json,sys,warnings,csv
from pathlib import Path
import numpy as np
from scipy.special import betaincinv
P=Path(__file__).resolve().parent;meta=json.load(open(P/'metadata_outcomes_0.json'));files=sorted((P/'draws_outcomes').glob('*.npz'));families=sorted(set(g['family'] for g in meta['groups']));idx=[[i for i,g in enumerate(meta['groups']) if g['family']==f] for f in families]
def avg_by_family(arr):
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning);return np.nanmean(np.stack([np.nanmean(arr[:,j,:],axis=1) for j in idx],axis=1),axis=1)
def score(num,den):
 v=np.divide(num,den,out=np.full(num.shape,np.nan),where=den>0);return avg_by_family(v)
def rate(z):return avg_by_family(np.where(z<0,np.nan,z).astype(float))
def empirical(a,real,side='up'):
 good=np.isfinite(a);n=good.sum(axis=0);cmp=(a>=real) if side=='up' else (a<=real);cnt=(cmp&good).sum(axis=0);p=np.divide(1+cnt,1+n,dtype=float);return np.where((n>0)&np.isfinite(real),p,np.nan)
def mc_interval(a,real):
 good=np.isfinite(a);n=good.sum(axis=0);k=((a>=real)&good).sum(axis=0);valid=(n>0)&np.isfinite(real);lo=np.zeros_like(n,dtype=float);hi=np.ones_like(n,dtype=float);q=valid&(k>0);lo[q]=betaincinv(k[q],n[q]-k[q]+1,.025);q=valid&(k<n);hi[q]=betaincinv(k[q]+1,n[q]-k[q],.975);lo[~valid]=np.nan;hi[~valid]=np.nan;return n,k,lo,hi
def adjust(p,by=False):
 out=np.full(len(p),np.nan);ix=np.flatnonzero(np.isfinite(p));o=ix[np.argsort(p[ix])];m=len(o)
 if not m:return out
 h=sum(1/i for i in range(1,m+1)) if by else 1.;q=np.minimum.accumulate((p[o]*m*h/np.arange(1,m+1))[::-1])[::-1];out[o]=np.minimum(q,1);return out
main={};both={};het={};flips={};statuses={};seconds=[]
for p in files:
 z=np.load(p,allow_pickle=False);r=int(z['draw']);main[r]=score(z['num'],z['den']);both[r]=score(z['both_num'],z['both_den']);het[r]=rate(z['het']);flips[r]=rate(z['flip']);seconds.append(float(z['seconds']))
 for k,v in json.loads(str(z['counts'])).items():statuses[k]=statuses.get(k,0)+v
ids=sorted(i for i in main if i!=0);variants=meta['variants'];rows=[]
for variant in range(5):
 real=main[0][variant];null=np.stack([main[i][variant] for i in ids]);pup=empirical(null,real);pdn=empirical(null,real,'down');mc_n,mc_k,mc_lo,mc_hi=mc_interval(null,real);both_real=both[0][variant];both_null=np.stack([both[i][variant] for i in ids]);pboth=empirical(both_null,both_real)
 q_up=np.full(len(real),np.nan);q_down=np.full(len(real),np.nan);by_up=np.full(len(real),np.nan);q_global=adjust(pup);by_global=adjust(pup,True)
 for parity in (0,1):
  q_up[parity::2]=adjust(pup[parity::2]);q_down[parity::2]=adjust(pdn[parity::2]);by_up[parity::2]=adjust(pup[parity::2],True)
 qboth=adjust(pboth);byboth=adjust(pboth,True)
 for j,(x,y,trend) in enumerate(meta['specs']):
  rows.append({'variant':variants[variant],'x':x,'y':y,'trend':trend,'real_share':real[j],'random_mean':float(np.nanmean(null[:,j])) if np.isfinite(null[:,j]).any() else np.nan,'emp_p_up':pup[j],'emp_p_down':pdn[j],'MC_exceedances':int(mc_k[j]),'MC_draws':int(mc_n[j]),'MC_probability_low':mc_lo[j],'MC_probability_high':mc_hi[j],'q_BH_separate_FE':q_up[j],'q_BY_separate_FE':by_up[j],'q_BH_global544':q_global[j],'q_BY_global544':by_global[j],'both_real':both_real[j//2],'both_emp_p_up':pboth[j//2],'both_q_BH272':qboth[j//2],'both_q_BY272':byboth[j//2]})
# Q/flip flags are legacy all-eligible versus jointly corrected paired-eligible groups, not matched denominators.
hr=[]
for variant,label in enumerate(['legacy_all_CR0','joint_paired_CR0','joint_paired_CR1']):
 for kind,D in [('heterogeneity_Q',het),('sign_flip',flips)]:
  real=D[0][variant];null=np.stack([D[i][variant] for i in ids]);p=empirical(null,real);pd=empirical(null,real,'down');q=adjust(p[1::2]);by=adjust(p[1::2],True);qd=adjust(pd[1::2]);byd=adjust(pd[1::2],True)
  for j,(x,y,tr) in enumerate(meta['specs']):
   if tr==1:hr.append({'variant':label,'measure':kind,'x':x,'y':y,'real_rate':real[j],'emp_p_up':p[j],'emp_p_down':pd[j],'q_BH272':q[j//2],'q_BY272':by[j//2],'q_down_BH272':qd[j//2],'q_down_BY272':byd[j//2]})
suffix='final' if len(ids)==400 else 'partial'
with open(P/f'summary_outcomes_cells_{suffix}.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
with open(P/f'heterogeneity_outcomes_cells_{suffix}.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(hr[0]));w.writeheader();w.writerows(hr)
counts={}
for variant in variants:
 r=[x for x in rows if x['variant']==variant];counts[variant]={}
 for tr in (0,1):
  z=[x for x in r if x['trend']==tr];counts[variant]['trend_'+str(tr)]={'BH_up':sum(x['q_BH_separate_FE']<.05 for x in z),'BY_up':sum(x['q_BY_separate_FE']<.05 for x in z),'global_BH_up':sum(x['q_BH_global544']<.05 for x in z),'global_BY_up':sum(x['q_BY_global544']<.05 for x in z)}
 z=[x for x in r if x['trend']==0];counts[variant]['both_FE_and_trend']={'BH_up':sum(x['both_q_BH272']<.05 for x in z),'BY_up':sum(x['both_q_BY272']<.05 for x in z)}
result={'draws_completed':len(ids),'draws_expected':400,'real_partition_available':0 in main,'status_counts':statuses,'mean_seconds_per_draw':float(np.mean(seconds)),'counts':counts,'variants':variants,'family_weighting':'average estimable group cells within each grouping, then groupings equally within family, then families equally, as archived','null':'Original 400 seeded random repartitions of the same covered countries; plus-one empirical tail; exact binomial interval describes random-partition Monte Carlo variation conditional on fixed data, not model or population uncertainty.','caveats':'Legacy-all uses archived saved z values and archived heterogeneity flags. Joint paired variants restrict to common valid cells and exclude near-zero outcome residuals. Q/flip legacy-all and corrected-paired have different eligibility. P values and FDR require a valid exchangeability null and model assumptions; random partitions reuse fixed data, grouping choices are data-derived, CR1/t does not account for common time shocks.'}
path=P/('summary_outcomes_final.json' if len(ids)==400 else 'summary_outcomes_partial.json');path.write_text(json.dumps(result,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else str(x))+'\n');print(json.dumps({'draws':len(ids),'statuses':statuses,'counts':counts},default=lambda x:x.item() if isinstance(x,np.generic) else str(x)))
