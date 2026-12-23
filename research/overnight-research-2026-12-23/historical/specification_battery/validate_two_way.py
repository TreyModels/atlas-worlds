import importlib.util
from pathlib import Path
import numpy as np
p=Path('specification_battery/two_way_cluster.py').resolve();spec=importlib.util.spec_from_file_location('tw',p);tw=importlib.util.module_from_spec(spec);spec.loader.exec_module(tw)
rng=np.random.default_rng(807);o=[(c,t) for c in range(12) for t in range(1960,1980) if rng.random()>.2];iso=np.array([a for a,b in o]);year=np.array([b for a,b in o],float);dec=year//10;n=len(o);x=rng.normal(size=n);inc=rng.normal(size=n);urb=rng.normal(size=n);y=.7*x+.2*inc+rng.normal(size=12)[iso]+rng.normal(size=n);row={'iso':iso,'year':year,'dec':dec,'x':x,'y':y,'inc':inc,'urb':urb}
for trend in (False,True):
 fit,status=tw.fit(row,trend);assert status=='complete';D=np.column_stack([x,inc,urb,*[(iso==i).astype(float) for i in range(12)],*([(iso==i)*year for i in range(12)] if trend else []),*[(dec==d).astype(float) for d in np.unique(dec)]]);b=np.linalg.lstsq(D,y,rcond=None)[0];u=y-D@b;B=np.linalg.pinv(D.T@D);rank=np.linalg.matrix_rank(D);scores=D*u[:,None]
 def meat(labels):
  _,inv=np.unique(labels,return_inverse=True);s=np.zeros((inv.max()+1,D.shape[1]));np.add.at(s,inv,scores);return s.T@s
 nc=len(np.unique(iso));nt=len(np.unique(year));_,inter=np.unique(np.column_stack([iso,year]),axis=0,return_inverse=True);ni=len(np.unique(inter));common=(n-1)/(n-rank);v=B@(meat(iso)*nc/(nc-1)+meat(year)*nt/(nt-1)-meat(inter)*ni/(ni-1))@B*common
 _,idc=np.unique(np.column_stack([iso,dec]),axis=0,return_inverse=True);nd=len(np.unique(dec));ni2=len(np.unique(idc));vd=B@(meat(iso)*nc/(nc-1)+meat(dec)*nd/(nd-1)-meat(idc)*ni2/(ni2-1))@B*common
 print('decade variance difference',abs(fit['country_decade_variance']-vd[0,0]));assert abs(fit['country_decade_variance']-vd[0,0])<1e-6
 print('trend',trend,'coefficient difference',abs(fit['beta']-b[0]),'two-way variance difference',abs(fit['two_way_variance']-v[0,0]),'rank',fit['rank'],rank);assert abs(fit['beta']-b[0])<1e-7 and abs(fit['two_way_variance']-v[0,0])<1e-6 and fit['rank']==rank
