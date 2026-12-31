"""Independent arithmetic check of the national matrix, one comparison at a time."""
from pathlib import Path
import os,sys,importlib.util
import pandas as pd
import numpy as np
from scipy.stats import t
root=Path(__file__).resolve().parent
folder=root/'matrix'/sys.argv[1]
os.chdir(folder)
spec=importlib.util.spec_from_file_location('archived',folder/'matrix.py')
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
x=pd.read_csv('matrix.csv.gz')
cols={name:i for i,name in enumerate(m.names)}
data=m.p
country=pd.factorize(data.country)[0]
year=pd.factorize(data.year)[0]
region=pd.factorize(pd.MultiIndex.from_frame(data[['year','region']]))[0]
masks={'all':np.ones(len(data),bool),'region':np.ones(len(data),bool),
       'LMIC':data.lmic.to_numpy(),'low':data.low.to_numpy()}
sets={'concurrent':(m.a,m.b),'growth':(m.before,m.after),'prior':(m.past,m.a),'later':(m.b,m.future)}
conditions={key:(treat,control) for key,treat,control,_,_ in m.contrasts()}
out=root/('cells_'+folder.name+'.csv')
def gather(row):
    k=cols[row.outcome]
    before,after=[v[:,k] for v in sets[row.design]]
    left,right=conditions[row.exposure]
    cell=region if row.scope=='region' else year
    ok=np.isfinite(before)&np.isfinite(after)&masks[row.scope]
    treated=np.where(ok&left)[0]
    controls=np.where(ok&right)[0]
    n=cell.max()+1
    common=(np.bincount(cell[treated],minlength=n)>0)&(np.bincount(cell[controls],minlength=n)>0)
    treated=treated[common[cell[treated]]]
    controls=controls[common[cell[controls]]]
    ct=country[treated]
    cc=country[controls]
    ng=np.bincount(ct,minlength=m.n)
    nc=np.bincount(cc,minlength=m.n)
    assert (len(treated),len(controls),np.sum(ng>0),np.sum(nc>0),np.sum((ng+nc)>0))==(row.events,row.comparisons,row.treated,row.controls,row.clusters)
    wt=1/row.treated/ng[ct]
    mean_w=np.bincount(cell[treated],weights=wt,minlength=n)
    wc=mean_w[cell[controls]]/np.bincount(cell[controls],minlength=n)[cell[controls]]
    assert abs(wt.sum()-1)<1e-9 and abs(wc.sum()-1)<1e-9
    delta=after-before
    diff=np.sum(delta[treated]*wt)-np.sum(delta[controls]*wc)
    control_mean=np.bincount(cell[controls],weights=delta[controls],minlength=n)/np.maximum(np.bincount(cell[controls],minlength=n),1)
    s1=np.bincount(ct,weights=wt*(delta[treated]-control_mean[cell[treated]]-diff),minlength=m.n)
    s2=np.bincount(cc,weights=wc*(delta[controls]-control_mean[cell[controls]]),minlength=m.n)
    se=np.sqrt(np.sum((s1-s2)**2)*row.clusters/(row.clusters-1))
    return diff,se
rows=[]
for idx,row in enumerate(x.itertuples(index=False)):
    diff,se=gather(row)
    rows.append((diff,se))
    if (idx+1)%10000==0:print(folder.name,idx+1,flush=True)
a=pd.DataFrame(rows,columns=['estimate','se'])
n=x.clusters.to_numpy()-1
a['lo']=a.estimate-t.ppf(.975,n)*a.se
a['hi']=a.estimate+t.ppf(.975,n)*a.se
a['p']=2*t.sf(abs(a.estimate/a.se.where(a.se>1e-10)),n)
for col,xcol in [('estimate','did'),('lo','lo'),('hi','hi'),('p','p')]:
    diff=(a[col]-x[xcol]).abs()
    print('max',col,diff.max(),flush=True)
    assert np.allclose(a[col],x[xcol],atol=1e-7,rtol=1e-7,equal_nan=True),col
a.to_csv(out,index=False,float_format='%.10g')
print('Verified',folder.name,len(a),flush=True)
