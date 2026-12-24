"""Checkpointed all ordered-pairs matched timing on snapshot + archived panel."""
import csv,importlib.util,json,os,sys,time
from pathlib import Path
import numpy as np
from scipy.stats import t
P=Path(__file__).resolve().parent;sp=importlib.util.spec_from_file_location('tw',P.parent/'specification_battery/two_way_cluster.py');tw=importlib.util.module_from_spec(sp);sp.loader.exec_module(tw);g=tw.g
# Extend previously validated joint-FE estimator with algebraic outcome guards.
import inspect
src=inspect.getsource(tw.fit);src=src.replace("Y=a[:,0];X=a[:,1:];rank=", "Y=a[:,0];X=a[:,1:];\n if np.linalg.norm(Y)<=1e-10*max(np.linalg.norm(row['y']),1.):return None,'outcome_zero_residual'\n rank=")
src=src.replace("u=Y-X@beta;bread=", "u=Y-X@beta;\n if np.linalg.norm(u)<=1e-10*max(np.linalg.norm(Y),1.):return None,'outcome_perfect_fit'\n bread=")
ns={'np':np,'t':t};exec(compile(src,'guarded_fit','exec'),ns);fit=ns['fit']
new=['density','dependency','age_0_14_pct','age_65plus_pct']
for k in new:g['MEAS'][k]={}
with open(P/'panel_snapshot.csv') as f:
 for r in csv.DictReader(f):
  if r['indicator'] in new and r['iso3'] in g['CIDX']:
   try:g['MEAS'][r['indicator']][(r['iso3'],int(r['year']))]=float(r['value'])
   except (ValueError,TypeError):pass
health=['safe_water','safe_sanitation','dtp3','measles_vaccine','stunting']
files=['water','sanitation','dtp','measles','stunting']
for k,filename in zip(health,files):
 g['MEAS'][k]={}
 with open(P/'owid'/f'{filename}.csv') as f:
  reader=csv.reader(f);next(reader)
  for r in reader:
   if len(r)>3 and r[1] in g['CIDX'] and r[3]:
    try:g['MEAS'][k][(r[1],int(r[2]))]=float(r[3])
    except (ValueError,TypeError):pass
education=[]
for d in sorted((P/'education'/'extract').iterdir()):
 if not d.is_dir():continue
 slug=d.name
 for sex,column in [('female','Girls'),('male','Boys')]:
  k=sex+'_'+slug;education.append(k);g['MEAS'][k]={}
  with open(next(d.glob('*.csv'))) as f:
   for r in csv.DictReader(f):
    if r['Code'] in g['CIDX'] and r[column]:
     try:g['MEAS'][k][(r['Code'],int(r['Year']))]=float(r[column])
     except (ValueError,TypeError):pass
names=g['ALLM']+new+health+education;pairs=[(y,x) for y in names for x in names if x!=y and (y in education or x in education)];out=P/(os.environ.get('OUTDIR','education_pairs'));out.mkdir(exist_ok=True);limit=int(sys.argv[1]) if len(sys.argv)>1 else len(pairs);shard=int(sys.argv[2]) if len(sys.argv)>2 else 0;workers=int(sys.argv[3]) if len(sys.argv)>3 else 1;start=time.time();offsets=(-5,0,5,10);modes=('current_level','forward_level','decade_change')
for i,(y,x) in enumerate(pairs[:limit]):
 if i%workers!=shard:continue
 dest=out/f'{i:04}.json'
 if dest.exists():continue
 rows=[];row=g['build_rows'](y,x,0,'C');keep=[];vals={k:[] for k in offsets};y0=[];y10=[]
 if row is not None:
  for n in range(row['n']):
   c=g['PANEL'][row['iso'][n]];yr=int(row['year'][n]);keys=[(c,yr+k) for k in offsets]
   if all(k in g['MEAS'][x] for k in keys) and (c,yr) in g['MEAS'][y] and (c,yr+10) in g['MEAS'][y]:
    keep.append(n);y0.append(g['MEAS'][y][(c,yr)]);y10.append(g['MEAS'][y][(c,yr+10)])
    for off,key in zip(offsets,keys):vals[off].append(g['MEAS'][x][key])
  keep=np.asarray(keep,dtype=int);base={k:v[keep] if isinstance(v,np.ndarray) else v for k,v in row.items()};base['n']=len(keep);y0=np.asarray(y0);y10=np.asarray(y10)
 for off in offsets:
  for mode in modes:
   for trend in (False,True):
    result=None
    if row is None:status='no_base_rows'
    else:
     data={**base,'x':np.asarray(vals[off]),'y':{'current_level':y0,'forward_level':y10,'decade_change':y10-y0}[mode]}
     try:result,status=fit(data,trend)
     except Exception as e:status='exception_'+type(e).__name__
     if result and result['country_se']>0:
      crit=t.ppf(.975,result['countries']-1);result['country_CI95']=[result['beta']-crit*result['country_se'],result['beta']+crit*result['country_se']]
    rows.append({'offset':off,'mode':mode,'trend':trend,'status':status,'result':result})
 tmp=dest.with_suffix('.tmp');tmp.write_text(json.dumps({'pair_index':i,'outcome':y,'predictor':x,'common_rows':len(keep),'cells':rows},separators=(',',':')));tmp.replace(dest)
 if (i//workers+1)%10==0:print('shard',shard,'completed index',i,'elapsed',round(time.time()-start,1),flush=True)
print('done',shard,'elapsed',round(time.time()-start,1),flush=True)
