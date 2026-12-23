import os,sys,time,json,pickle
from pathlib import Path
import numpy as np
from scipy.special import stdtr
from scipy.stats import chi2,t
os.environ['GM_DATA']='/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data'
import gm_core as g
P=Path(__file__).resolve().parent;G=g.make_groupings();NE=len(g.SPECS);C=g.C
# Country projections depend only on a country's own complete rows, so are reusable across country partitions.
def prepare(x,y,trend,legacy):
 ctrl=[c for c in g.CTRL if c not in (x,y)];ay=g.A[y];y0=ay[:,:-10];dy=ay[:,10:]-y0;cols=[g.A[x][:,:-10],y0]+[g.A[c][:,:-10] for c in ctrl];ok=np.isfinite(dy)&np.isfinite(y0)
 for z in cols:ok &= np.isfinite(z)
 ci,ti=np.nonzero(ok);year=(ti+g.Y0).astype(float)
 if trend:
  count=np.bincount(ci,minlength=C);keep=count[ci]>=4;ci,ti,year=ci[keep],ti[keep],year[keep]
 assert np.array_equal(ci,legacy['ci']);dec=(year//10).astype(int);cnt=np.bincount(ci,minlength=C);tc=year-np.bincount(ci,weights=year,minlength=C)[ci]/np.maximum(cnt[ci],1);den=np.bincount(ci,weights=tc*tc,minlength=C)
 def project(z):
  mu=np.bincount(ci,weights=z,minlength=C)/np.maximum(cnt,1);u=z-mu[ci]
  if trend:u-= (np.bincount(ci,weights=u*tc,minlength=C)/np.maximum(den,1e-20))[ci]*tc
  return u
 D=np.column_stack([project((dec==j).astype(float)) for j in np.unique(dec)])
 return {'ci':ci,'D':D,'X':legacy['X'],'Y':legacy['Y'],'xraw':cols[0][ci,ti],'den':den,'trend':trend}
prepared=[prepare(*s,e) for s,e in zip(g.SPECS,g.EDGES)]
def joint(E,mem):
 sel=mem[E['ci']];ci=E['ci'][sel];n=len(ci);nc=np.count_nonzero(np.bincount(ci,minlength=C))
 if n<150 or nc<10:return None,'small'
 X=E['X'][sel];Y=E['Y'][sel];D=E['D'][sel];a=np.column_stack([Y,X]);a-=D@np.linalg.lstsq(D,a,rcond=None)[0];Y=a[:,0];X=a[:,1:];other=X[:,1:];v=X[:,0]-other@np.linalg.lstsq(other,X[:,0],rcond=None)[0] if other.shape[1] else X[:,0]
 if np.linalg.norm(v)<=1e-9*max(np.linalg.norm(E['xraw'][sel]),1):return None,'rank'
 dr=int(np.linalg.matrix_rank(D,tol=1e-9*np.sqrt(n)));k=nc+(np.count_nonzero(E['den'][np.unique(ci)]>1e-15) if E['trend'] else 0)+dr+int(np.linalg.matrix_rank(X))
 if n<=k:return None,'df'
 beta=np.linalg.lstsq(X,Y,rcond=None)[0];u=Y-X@beta
 if np.linalg.norm(u)<=1e-10*max(np.linalg.norm(E['Y'][sel]),1.):return None,'zero_residual'
 V=np.linalg.pinv(X.T@X);S=np.stack([np.bincount(ci,weights=X[:,j]*u,minlength=C) for j in range(X.shape[1])],1);se=np.sqrt(max(0,(V@S.T@S@V)[0,0]));
 if not np.isfinite(se) or se<=0:return None,'se'
 se1=se*np.sqrt(nc/(nc-1)*(n-1)/(n-k));return (float(beta[0]),float(se),float(se1),int(n),int(nc),k),'complete'
A=pickle.load(open('/Users/treymenefee/atlas-work-2026-11-23/server_backup/groups_out/final400.pkl','rb'));assert len(A['res'])==401 and len(A['meta'])==len(G) and list(A['specs'])==g.SPECS
for oldgroup,newgroup in zip(A['meta'],G):
 assert oldgroup['name']==newgroup['name']
 assert all(set(og[2])=={g.ISOS[int(i)] for i in ng[2]} for og,ng in zip(oldgroup['groups'],newgroup['groups']))
mask=g.mask(np.arange(C));refs=[]
for old,E in zip(g.EDGES,prepared):
 a=g.fit_edge(old,mask);b,st=joint(E,mask);refs.append((a,b,st))
ref_old=np.sign(A['res'][0]['pooled'][0]);ref_new=np.array([np.sign(b[0]) if b is not None else 0 for a,b,s in refs]);crit=np.array([t.ppf(.975,max(1,j-1)) for j in range(C+1)])
out=P/'draws_outcomes';out.mkdir(exist_ok=True);start=time.time();maxdraw=int(sys.argv[1]) if len(sys.argv)>1 else 400;shard=int(sys.argv[2]) if len(sys.argv)>2 else 0;workers=int(sys.argv[3]) if len(sys.argv)>3 else 1
for r in range(maxdraw+1):
 if r%workers!=shard:continue
 dst=out/f'{r:03}.npz'
 if dst.exists():continue
 parts=[[m for _,_,m in group['groups']] for group in G] if r==0 else g.random_version(G,np.random.default_rng(1000+r));ng=len(G);cell_bits=np.zeros((sum(len(v) for v in parts),NE),dtype=np.uint16);num=np.zeros((5,ng,NE),dtype=np.uint8);den=np.zeros_like(num);both_num=np.zeros((5,ng,NE//2),dtype=np.uint8);both_den=np.zeros_like(both_num);het=np.full((3,ng,NE),-1,dtype=np.int8);flip=np.full_like(het,-1);counts={};t0=time.time()
 for gi,groups in enumerate(parts):
  offset=sum(len(v) for v in parts[:gi]);oldz=np.asarray(A['res'][r]['z'][offset:offset+len(groups)],dtype=float)
  newb=np.full((len(groups),NE),np.nan);news=np.full_like(newb,np.nan);new1=np.full_like(newb,np.nan);ncs=np.zeros_like(newb,dtype=np.int16)
  for j,m in enumerate(groups):
   mem=g.mask(m)
   for k,E in enumerate(prepared):
    try:
     b,st=joint(E,mem);counts[st]=counts.get(st,0)+1
     if b is not None:newb[j,k],news[j,k],new1[j,k],_,ncs[j,k],_=b
    except Exception as e:
     st='exception_'+type(e).__name__;counts[st]=counts.get(st,0)+1
  oldok=np.isfinite(oldz);newok=np.isfinite(newb)&np.isfinite(news)&(ref_new[None,:]!=0);both=oldok&newok
  flags=[oldok,both,both,both,newok];sig=[(np.abs(oldz)>1.96)&(np.sign(oldz)==ref_old),(np.abs(oldz)>1.96)&(np.sign(oldz)==ref_old),newb/news*ref_new>1.96,(newb/new1*ref_new)>crit[ncs],(newb/new1*ref_new)>crit[ncs]]
  for z in range(5):
   den[z,gi]=flags[z].sum(0);num[z,gi]=(flags[z]&sig[z]).sum(0)
   pair_valid=flags[z][:,0::2]&flags[z][:,1::2];pair_sig=sig[z][:,0::2]&sig[z][:,1::2];both_den[z,gi]=pair_valid.sum(0);both_num[z,gi]=(pair_valid&pair_sig).sum(0)
  bits=np.zeros(oldz.shape,dtype=np.uint16)
  for z in range(5):bits|=flags[z].astype(np.uint16)<<z;bits|=(flags[z]&sig[z]).astype(np.uint16)<<(z+5)
  bits|=(oldok&(oldz>1.96)).astype(np.uint16)<<10;bits|=(oldok&(oldz< -1.96)).astype(np.uint16)<<11
  bits|=(both&(newb/news>1.96)).astype(np.uint16)<<12;bits|=(both&(newb/news< -1.96)).astype(np.uint16)<<13
  bits|=(both&(newb/new1>crit[ncs])).astype(np.uint16)<<14;bits|=(both&(newb/new1< -crit[ncs])).astype(np.uint16)<<15
  cell_bits[offset:offset+len(groups)]=bits
  Qarchive=A['res'][r]['Qp'][gi];het[0,gi]=np.where(np.isfinite(Qarchive),(Qarchive<.05).astype(np.int8),-1);flip[0,gi]=np.where(np.isfinite(Qarchive),np.asarray(A['res'][r]['flip'][gi],dtype=np.int8),-1)
  for z,(b,se,ok,threshold) in enumerate([(newb,news,both,1.96),(newb,new1,both,crit[ncs])],start=1):
   w=np.where(ok,1/(se*se),0);sw=w.sum(0);mu=(np.where(ok,b,0)*w).sum(0)/np.maximum(sw,1e-300);Q=(w*np.where(ok,(b-mu)**2,0)).sum(0);df=ok.sum(0)-1;valid=df>=1;p=chi2.sf(Q,np.maximum(df,1));het[z,gi]=np.where(valid,(p<.05).astype(np.int8),-1);zz=b/se;flip[z,gi]=np.where(valid,((np.where(ok,zz>threshold,False)).any(0)&(np.where(ok,zz< -threshold,False)).any(0)).astype(np.int8),-1)
 tmp=out/f'{r:03}.tmp'
 with open(tmp,'wb') as f:np.savez_compressed(f,num=num,den=den,cell_bits=cell_bits,both_num=both_num,both_den=both_den,het=het,flip=flip,counts=json.dumps(counts),draw=r,seconds=time.time()-t0)
 tmp.replace(dst);print('draw',r,'seconds',round(time.time()-t0,1),'counts',counts,'elapsed',round(time.time()-start,1),flush=True)
meta={'specs':g.SPECS,'groups':[{'name':v['name'],'family':v['family'],'group_count':len(v['groups']),'groups':[{'label':lab,'tag':tag,'size':len(mem)} for lab,tag,mem in v['groups']]} for v in G],'reference_old':ref_old.tolist(),'reference_joint':ref_new.tolist(),'pooled_old':[[float(A['res'][0]['pooled'][0][i]),float(A['res'][0]['pooled'][1][i])] for i in range(NE)],'pooled_joint':[[*b] if b is not None else None for a,b,s in refs],'seed':'r=1..400 uses 1000+r','variants':['legacy all eligible CR0','legacy paired CR0','joint paired CR0','joint paired CR1 t','joint all eligible CR1 t'],'legacy_source':'Original saved final400.pkl z/Q/flip, not recomputed; legacy heterogeneity uses all eligible while joint heterogeneity uses paired cells.', 'cell_bits':'bits 0..4 eligible by variant; 5..9 same-sign significant by variant; 10/11 legacy positive/negative significant; 12/13 joint paired CR0 positive/negative significant; 14/15 joint paired CR1 t positive/negative significant.', 'note':'Includes both-FE-and-trend same-group numerators/denominators; group-level numerators/denominators and grouping-level Q/flip flags; no raw per-regression rows. Each grouping is averaged within family, then families equally. CR1 G−1 t; common time shocks and selection not addressed.'}
(P/f'metadata_outcomes_{shard}.json').write_text(json.dumps(meta,indent=2)+'\n')
