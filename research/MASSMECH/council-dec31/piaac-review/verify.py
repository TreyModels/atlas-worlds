import pandas as pd
import numpy as np
from support import read
from zipfile import ZipFile
from pathlib import Path
import re

def parse(year):
    with ZipFile(Path('../piaac')/(str(year)+'.zip')) as z:
        sas=z.read(next(n for n in z.namelist() if n.endswith('.sas'))).decode('latin-1')
        rows=z.read(next(n for n in z.namelist() if n.endswith('.dat'))).splitlines()
    fields={k:(int(off)-1,int(width)) for off,k,width in re.findall(r'@(\d+)\s+(\w+)\s+\$?(\d+)',sas)}
    for i in range(46,81):
        start0,size0=fields['SPFWT0']
        start,width=fields[f'SPFWT{i}']
        assert all(row[start0:start0+size0]==row[start:start+width] for row in rows)
    data=read(year)
    data=data.loc[data.AGEG10LFSEXT.between(2,4)&data.D_Q04.eq(1)&data.D_Q12A.notna()].copy()
    data=data.loc[data.D_Q12A.eq(1)|data.D_Q12B.between(1,3)].copy()
    data['BA']=data.D_Q12A.ge(12)
    data['lower']=data.D_Q12B.eq(2)
    data['higher']=data.D_Q12B.eq(3)
    data['BA_lower']=data.BA & data.lower
    data['no_requirement']=data.D_Q12A.eq(1)
    return data

def compute(t,feature):
    a=t[[f'SPFWT{i}' for i in range(46)]]
    return 100*(t[feature]@a)/a.sum()
def se(values):
    return np.sqrt(((values-values[0])**2).sum())

x={y:parse(y) for y in [14,17]}
records=[]
for f in ['BA','lower','higher','BA_lower','no_requirement']:
    d={y:compute(t,f).to_numpy() for y,t in x.items()}
    records.append(dict(item=f,n14=len(x[14]),n17=len(x[17]),rate14=d[14][0],rate17=d[17][0],
             se14=se(d[14]),se17=se(d[17]),diff=d[17][0]-d[14][0],se=np.hypot(se(d[14]),se(d[17]))))
pd.DataFrame(records).to_csv('parent.csv',index=False)
occ=[k for k in set(x[14].ISCO2C)&set(x[17].ISCO2C) if 1<=k<=96 and all(t.ISCO2C.eq(k).sum()>=20 for t in x.values())]
a={y:t.loc[t.ISCO2C.isin(occ)] for y,t in x.items()}
weights=[f'SPFWT{i}' for i in range(46)]
den={y:t.groupby('ISCO2C')[weights].sum() for y,t in a.items()}
assert all((d>0).all().all() for d in den.values())
records=[]
pooled=[]
for f in ['BA','lower','higher','BA_lower']:
    r={y:100*t[weights].mul(t[f],axis=0).groupby(t.ISCO2C).sum().to_numpy()/den[y].to_numpy() for y,t in a.items()}
    base=den[14].to_numpy()/den[14].sum().to_numpy()
    initial=(base*r[14]).sum(axis=0)
    end=(base*r[17][:,[0]]).sum(axis=0)
    difference=end-initial
    later=(base[:,[0]]*r[17]).sum(axis=0)-initial[0]
    error=np.hypot(se(difference),se(later))
    records.append(dict(item=f,cells=len(occ),n14=len(a[14]),n17=len(a[17]),rate14=initial[0],rate17=end[0],diff=difference[0],
                se=error,low=difference[0]-1.96*error,high=difference[0]+1.96*error,
                coverage14=a[14].SPFWT0.sum()/x[14].SPFWT0.sum(),coverage17=a[17].SPFWT0.sum()/x[17].SPFWT0.sum()))
    alt=den[17].to_numpy()/den[17].sum().to_numpy()
    joint=(base[:,[0]]+alt[:,[0]])/2
    delta=r[17][:,[0]]-r[14][:,[0]]
    v14=(((base+alt[:,[0]])/2)*(r[17][:,[0]]-r[14])).sum(axis=0)
    v17=(((base[:,[0]]+alt)/2)*(r[17]-r[14][:,[0]])).sum(axis=0)
    change=(joint*delta).sum()
    err=np.hypot(se(v14),se(v17))
    amount=(alt[:,[0]]*r[17][:,[0]]-base[:,[0]]*r[14][:,[0]]).sum()
    pooled.append(dict(item=f,observed=amount,within=change,composition=amount-change,se=err))
pd.DataFrame(records).to_csv('occupation.csv',index=False)
pd.DataFrame(pooled).to_csv('pooled.csv',index=False)
parent=pd.read_csv('../piaac/rates.csv')
cross={'BA':'degree','BA_lower':'degree_lower','lower':'lower','higher':'higher'}
for rec in pooled:
    label=cross[rec['item']]
    benchmark=parent.query('model=="two" and metric==@label and group=="within"').iloc[0]
    assert np.allclose([rec['within'],rec['se']],[benchmark.change,benchmark.se])
print('Verified inactive weights equal full sample weights and valid education responses. Common occupations:',len(occ))
