"""Independent scalar recomputation of grade forecasts and paired loss summaries."""
import csv,math,statistics,hashlib
from collections import defaultdict
from pathlib import Path
from datetime import datetime
assert hashlib.sha256(Path('PROTOCOL.md').read_bytes()).hexdigest()=='f1ad438387288c7e9d2d75055557d7a56f671a5332b38b825eb3b53137f53fac'
def rows(f):
    with open(f+'.csv',encoding='utf-8') as h: return list(csv.DictReader(h))
means=statistics.mean
def close(a,b):
    assert math.isclose(float(a),float(b),rel_tol=1e-7,abs_tol=.0001),(a,b)
tex=rows('inputs/texas')
ca=rows('inputs/source_cells')
for name in ('texas','canada','national'):
    obs=rows('scores/'+name)
    if name=='texas':
        grade={('Texas',int(r['year']),i):int(r['g'+str(i)]) for r in tex for i in range(6,10)}
        editions={int(r['year']):datetime.strptime(r['month'],'%B %Y') for r in tex}
        assert {int(r['year']) for r in obs}=={t for t in range(2013,2024)
            if max(editions[k] for k in range(t-3,t+1))<=datetime(t+1,8,31)<editions[t+1]}
    if name=='canada':
        grade={(r['GEO'],int(r['year']),int(r['grade'])):float(r['VALUE']) for r in ca}
    by=defaultdict(list)
    for row in obs:
        c,t=row['code'],int(row['year'])
        y,a,b=map(float,[row['actual'],row['base'],row['intake']])
        if name!='national':
            q=lambda i,k: grade[c,k,i]
            estimates=[q(i,t)*sum(q(i+1,k+1) for k in range(t-3,t))/sum(q(i,k) for k in range(t-3,t)) for i in range(6,9)]
            close(y,sum(q(j,t+1) for j in (7,8,9)))
            close(a,sum(estimates[1:])+q(7,t))
            close(b,sum(estimates))
        by[c].append((math.log(a/y)**2,math.log(b/y)**2,abs(b-y)-abs(a-y),max(y-b,0)-max(y-a,0)))
    paired=next(r for r in rows('scores/paired') if r['sample']==name and r['base']=='base' and r['added']=='intake')
    averages=[list(map(means,zip(*group))) for group in by.values()]
    u,v,m,s=map(means,zip(*averages))
    close(paired['mse'],100*(v-u)/u)
    close(paired['mae'],m)
    close(paired['weighted'],m+s)
    close(paired['improved'],sum(v<u for u,v,_,_ in averages))
    print(name,len(obs),len(by),'verified')
