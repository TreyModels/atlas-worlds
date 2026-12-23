import numpy as np,collections
from pathlib import Path
p=Path('legacy_trend_verification/run.py').resolve();src=p.read_text().split('N=int(sys.argv[1])')[0];ns={'__file__':str(p)};exec(compile(src,'legacy_trend','exec'),ns);rng=np.random.default_rng(3355);countries=[f'C{i:02}' for i in range(14)];years=range(1960,2005);s={k:{} for k in ['sec','ter','gdppc_log','urban']}
for c in countries:
 for t in years:
  if rng.random()<.05:continue
  for k in s:s[k][c,t]=float(rng.normal()+.03*(t-1960))
result=ns['oldtrend'](s,'sec','ter');rows=[]
for (c,t),v in s['ter'].items():
 if all(k in s[a] for a,k in [('ter',(c,t+10)),('sec',(c,t)),('gdppc_log',(c,t)),('urban',(c,t))]):rows.append((c,t,s['ter'][c,t+10]-v,s['sec'][c,t],v,s['gdppc_log'][c,t],s['urban'][c,t]))
counts=collections.Counter(r[0] for r in rows);rows=[r for r in rows if counts[r[0]]>=4];u=sorted({r[0] for r in rows});cm={x:i for i,x in enumerate(u)};dm={x:i for i,x in enumerate(sorted({r[1]//10 for r in rows}))};ci=np.array([cm[r[0]] for r in rows]);gy=np.array([dm[r[1]//10] for r in rows]);yr=np.array([r[1] for r in rows],float);Y=np.array([r[2] for r in rows]);X=np.column_stack([np.ones(len(rows)),*[np.array([r[i] for r in rows]) for i in range(3,7)],*[(ci==i)*yr for i in range(len(u))]])
Y=ns['ns']['dm'](ns['ns']['dm'](Y,ci),gy);X=np.column_stack([ns['ns']['dm'](ns['ns']['dm'](X[:,j],ci),gy) for j in range(X.shape[1])]);Q=X.T@X;b=np.linalg.lstsq(Q,X.T@Y,rcond=None)[0];err=Y-X@b;S=np.stack([X[ci==i].T@err[ci==i] for i in range(len(u))]);V=np.linalg.pinv(Q);se=np.sqrt(max(0,(V@S.T@S@V)[1,1]));print('coefficient absolute difference',abs(result[0]-b[1]),'CR0 SE absolute difference',abs(result[1]-se));assert abs(result[0]-b[1])<1e-8 and abs(result[1]-se)<1e-8
