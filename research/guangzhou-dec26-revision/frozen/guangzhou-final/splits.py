from final_common import *
from rev26_common import accepted,quartile_ratios,GRAD_TARGET
import pandas as pd,multiprocessing as mp,time
ref=pd.read_csv('reference.csv').set_index('draw')
def one(i):
 seed,p=main_setting(int(i));rows=[]
 for k in range(-1,7):
  for b in [.846,.73]:
   pp=dict(p,BOARD_SHARE=b)
   if k>=0:pp.update(TAL_WEALTH=k/20,HOME=(6-k)/20)
   d=gz_v5.run(n=N_PUPILS,seed=seed,**pp)
   m=metrics(d,'base');ratio=quartile_ratios(d)['pre_ratio']
   ok=bool(accepted(m,'base') and GRAD_TARGET[0]<=ratio<=GRAD_TARGET[1] and local_demand(pp)<.9)
   w=d['logw'];l=d['hukou'];u=d['uni'];t=d['tal'];a=d['acad']
   if k==-1 and b==.846:
    r=ref.loc[i];assert ok
    for j in ['S','Sstar','T','poor40','rich40','R2zk','pre_share','post_share']:assert abs(m['base_'+j]-r['base_'+j])<1e-11
    lo,hi=np.quantile(w[l],[.4,.6]);poor=l&(w<=lo);rich=l&(w>=hi);f=t>=np.quantile(t,.9)
   def gap(g):return 100*(u[g&rich].mean()-u[g&poor].mean())
   top=t>=np.quantile(t,.9)
   assert abs(gap(top)-100*(m['base_rich40']-m['base_poor40']))<1e-10
   D=(d['term']|d['hol'])[a]
   X=np.column_stack([np.ones(a.sum()),D,w[a],d['zk'][a]/d['sd_zk0']])
   beta=np.linalg.lstsq(X,d['gk'][a]/d['sd_gk0'],rcond=None)[0][1]
   tr=(t.argsort().argsort()+.5)/len(t)
   gain=(pp['POST_EFF']*(d['term'].astype(float)+d['hol'])*(1+pp['TUT_TAL_SLOPE']*(2*tr-1)))[a][D].mean()
   if k==-1 and b==.846:assert max(abs(beta-r.naive_est_i),abs(gain-r.naive_true_post))<1e-11
   rows.append(dict(draw=i,board=b,split='original' if k<0 else 'ABCDEFG'[k],rho=pp['TAL_WEALTH'],home=pp['HOME'],passed=ok,pre_ratio=ratio,local_demand=local_demand(pp),gap=gap(top),fixed=gap(f),everyone=gap(l),overlap=(top&f).sum()/f.sum(),decile=100*(m['base_rich10']-m['base_poor10']),beta=beta,shortfall=gain-beta,**{j[5:]:v for j,v in m.items()}))
 return rows
if __name__=='__main__':
 start=time.time();rows=[]
 with mp.Pool(6) as pool:
  for j,r in enumerate(pool.imap(one,ref.index),1):
   rows+=r
   if j%30==0 or j==342:print(j,time.time()-start,flush=True)
 pd.DataFrame(rows).to_csv('splits.csv',index=False)
