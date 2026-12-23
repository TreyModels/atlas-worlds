import os,json,time
from pathlib import Path
import numpy as np
os.environ['ATLAS_DATA']='/Users/treymenefee/atlas-work-2026-11-23/server_backup/data_imputed/m01'
from common import *
from implib import *
source=Path('reproduce.py').read_text().split('archive=json.load(ARC.open())')[0];ns={'__file__':'reproduce.py'};exec(compile(source,'reproduce.py','exec'),ns)
aux=dict(np.load('/Users/treymenefee/atlas-work-2026-11-23/server_backup/impute_out/aux.npz'));X0,ng0,names=build_cells(aux);flags=ns['flags'];load=ns['load'];go=ns['go'];pool=ns['pool'];outs={};start=time.time()
for predictor,target,column in [('fertility','lsc','fert'),('urban','sec','urb'),('gdppc_log','lsc','lninc'),('u5mr','sec','lnu5')]:
 drop=[1+i for i,n in enumerate(names) if n in (column,column+'_miss')];assert drop;X=np.delete(X0,drop,axis=1);ng=ng0-len(drop);v=json.load(open('/Users/treymenefee/atlas-work-2026-11-23/server_backup/impute_out/validation_'+target+'.json'));obs=load('m01',target);y=np.full((NC,NY),np.nan)
 for (c,t),val in obs.items():
  if (c,t) in flags[target] and c in CI and 1950<=t<=2023:y[CI[c],t-1950]=val
 y=np.clip(y,v['lo'],v['hi']);model=Model(target,y,X,ng,v['lo'],v['hi']);d=model.draw(20,v['kappa'],np.random.default_rng(777));h=horizon(y);d=np.where((np.isfinite(y)|(h<=v['max_horizon_years']))[None],d,np.nan);d[:,np.isfinite(y)]=np.broadcast_to(y,d.shape)[:,np.isfinite(y)];base=[];alt=[];sizes=[];needed=set([predictor,target,'gdppc_log','urban'])
 for i in range(20):
  s={a:load(f'm{i+1:02d}',a) for a in needed};alt_target={(c,int(YEARS[j])):float(round(d[i,h,j],5)) for h,c in enumerate(REG) for j in range(NY) if np.isfinite(d[i,h,j])};keys=set(s[target])&set(alt_target);s[target]={k:s[target][k] for k in keys};s2=dict(s);s2[target]={k:alt_target[k] for k in keys};base.append(go(s,predictor,target,False));alt.append(go(s2,predictor,target,False));sizes.append([base[-1]['joint_fe']['n'],alt[-1]['joint_fe']['n']])
 outs[predictor+'->'+target]={'removed':column,'baseline':pool(base,'joint_fe'),'alternative':pool(alt,'joint_fe'),'n_by_draw':sizes,'lambda_chosen':model.lam};Path('imputation_exclusion_grid.json').write_text(json.dumps({'complete':outs,'seconds':time.time()-start,'caveats':'Only direct predictor excluded; correlated covariates remain. Alternative RNG not paired to archived draws; original kappa/horizon reused without revalidation; observed target reconstructed from rounded output. Matched rows per draw; uncertainty conditional on each model.'},indent=2)+'\n');print(predictor,target,'elapsed',round(time.time()-start,1),flush=True)
