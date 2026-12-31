"""Correct all changes in shares and all pay and proficiency contrasts together."""
import numpy as np
import pandas as pd
from pathlib import Path
root=Path(__file__).resolve().parent
df=[]
for name in ['rates','skills','attainment','wage-contrasts']:
    d=pd.read_csv(root/(name+'.csv'))
    d=d[np.isfinite(d.p)&d.se.gt(1e-9)].copy()
    d['file']=name
    d['index']=d.index
    df.append(d)
x=pd.concat(df,ignore_index=True)
order=np.argsort(x.p.to_numpy())
x['holm']=1.
x.loc[order,'holm']=np.minimum(1,np.maximum.accumulate(x.p.to_numpy()[order]*np.arange(len(order),0,-1)))
x[['file','index','model','sample','metric','group','outcome','period','term','p','holm']].to_csv(root/'adjusted.csv',index=False)
print('tests',len(x),'surviving',sum(x.holm<.05))
print(x[(x.holm<.05)&((x.period=='change')|x.metric.notna())][['file','sample','model','metric','group','outcome','term','holm']].round(4).to_string(index=False))
print(x[(x.file=='rates')&(x.model=='raw')&(x['sample']=='base')&x.metric.isin(['lower','higher','degree','degree_lower','own_degree'])][['metric','change','lo','hi','p','holm']].round(5).to_string(index=False))
