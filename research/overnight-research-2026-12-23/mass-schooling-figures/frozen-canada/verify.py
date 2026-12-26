"""Independent alignment and clustered contrast calculation from published source cells."""
import numpy as np
import pandas as pd
from pathlib import Path
root=Path(__file__).resolve().parent
a=pd.read_csv(root/'source_cells.csv').pivot(index=['GEO','year'],columns='grade',values='VALUE')
sc=pd.read_csv(root/'score.csv')
for lower in [6,8]:
    data=[]
    for (geo,year),_ in a.iterrows():
        try: v=np.log(a.loc[[(geo,year+k) for k in [-3,0,1,3,4]],[lower,lower+1]].values)
        except KeyError: continue
        if np.isfinite(v).all(): data.append((geo,year,*list((v[1]-v[0])),*list(v[3]-v[1]),*list(v[4]-v[2])))
    d=pd.DataFrame(data)
    controls=pd.get_dummies(d[[0,1]].astype(str),dtype=float).values
    res=d.iloc[:,2:].values-controls@np.linalg.lstsq(controls,d.iloc[:,2:].values,rcond=None)[0]
    B=[];S=[]
    for x,y in [(0,3),(1,2),(0,5),(1,4)]:
        v,w=res[:,x],res[:,y]
        b=v@w/(v@v);B.append(b)
        S.append(pd.Series(v*(w-b*v)/(v@v)).groupby(d[0]).sum().values)
    b=np.array(B);s=np.array(S)
    k=np.linalg.matrix_rank(controls)+1;n=len(d);g=d[0].nunique()
    A=np.array([[1,0,0,0],[1,-1,0,0],[1,0,-1,0]])
    z=sc[sc.grade==lower]
    assert np.allclose(z.b,A@b) and (z.windows==n).all()
    se=np.linalg.norm(A@s,axis=1)*np.sqrt(g/(g-1)*(n-1)/(n-k))
    assert g==13 and np.allclose((z.hi-z.lo)/2,se*2.17881283)
print('All six estimates and intervals independently reproduced.')
