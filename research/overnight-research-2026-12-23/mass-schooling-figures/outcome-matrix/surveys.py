"""Concurrent change between actual survey dates, with country-cluster inference and MI."""
from pathlib import Path
import subprocess
import numpy as np
import pandas as pd

here=Path(__file__).resolve().parent
d=pd.read_csv(here/'outcomes.csv')
rows=[]
for stage in ['CR.1','CR.2','CR.3']:
    a=np.load(here.parent/'observed-audit/draws'/f'{stage}-chart.npz')
    vintage={c:i for i,c in enumerate(a['codes'])}
    values=a['values']
    valid=a['reported'].copy()
    for mask in valid:
        anchors=np.flatnonzero(mask)
        for left,right in zip(anchors[:-1],anchors[1:]):
            if right-left<=10:mask[left:right+1]=True
    for key in ['union_before_18','median_first_union_w25_29','median_first_birth_w25_29']:
        pairs=[]
        for code,g in d[d.outcome==key].groupby('code'):
            if code not in vintage:continue
            i=vintage[code]
            obs=list(g.sort_values('year').itertuples())
            for u,v in zip(obs,obs[1:]):
                l,r=u.year-1990,v.year-1990
                if 2<=r-l<=10 and valid[i,l] and valid[i,r]:
                    pairs.append((code,v.year,(v.value-u.value)/(r-l),(values[i,r]-values[i,l])/(r-l)))
        codes,years,y,x=zip(*pairs)
        x=np.array(x);y=np.array(y)[:,None]
        # Adjust for survey end period (five-year blocks). Cluster all repeats within country.
        D=pd.get_dummies(np.array(years)//5,dtype=float).to_numpy()
        Q=np.linalg.qr(D)[0]
        x-=Q@(Q.T@x)
        y-=Q@(Q.T@y)
        x/=np.linalg.norm(x,axis=0)
        y/=np.linalg.norm(y)
        r=(x*y).sum(axis=0)
        inf=(x*y-r*(x*x+y*y)/2)/(1-r*r)
        groups=np.unique(codes)
        scores=np.array([inf[np.array(codes)==c].sum(0) for c in groups])
        G=len(groups);n=len(codes);m=len(r)
        within=np.square(scores).sum(0).mean()*G/(G-1)*(n-1)/(n-D.shape[1]-1)
        z=np.arctanh(r);between=z.var(ddof=1)*(1+1/m)
        var=within+between
        frac=between/var
        df=1/(frac**2/(m-1)+1/((G-1)*G/(G+2)*(1-frac)))
        rows.append(dict(stage=stage,outcome=key,systems=G,intervals=n,z=z.mean(),r=np.tanh(z.mean()),se=np.sqrt(var),df=df))
path=here/'survey_pairs.csv'
pd.DataFrame(rows).to_csv(path,index=False)
subprocess.run(['Rscript',here.parent/'overnight-matrices/luna-macro/intervals.R',path],check=True)
