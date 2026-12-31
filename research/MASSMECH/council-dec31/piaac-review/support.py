from zipfile import ZipFile
from pathlib import Path
import re, numpy as np, pandas as pd

def read(year):
    with ZipFile(Path('../piaac')/(str(year)+'.zip')) as z:
        sas=z.read(next(n for n in z.namelist() if n.endswith('.sas'))).decode('latin-1')
        source=z.read(next(n for n in z.namelist() if n.endswith('.dat'))).splitlines()
    fields={name:(int(off)-1,int(size)) for off,name,size in re.findall(r'@(\d+)\s+(\w+)\s+\$?(\d+)',sas)}
    keys=['D_Q04','D_Q12A','D_Q12B','D_Q12C','D_Q12AUS_C','D_Q12A_ISCED11','B_Q01A','F_Q07A','F_Q07B',
          'D_Q05A2US_C','D_Q03','AGEG10LFSEXT','ISCO1C','ISCO2C','VENREPS','VEMETHOD','SPFWT0']
    keys+=[f'SPFWT{i}' for i in range(1,46)]
    raw=pd.DataFrame({k:[line[o:o+l].decode('latin-1').strip() for line in source] for k,(o,l) in fields.items() if k in keys})
    assert set(keys)==set(raw.columns)
    assert raw.VEMETHOD.eq('JK2').all() and raw.VENREPS.eq('45').all()
    assert len(raw)=={14:8670,17:3660}[year]
    raw=raw.drop(columns='VEMETHOD').apply(pd.to_numeric,errors='coerce')
    assert raw.SPFWT0.gt(0).all()
    assert raw.filter(regex='SPFWT').notna().all().all()
    return raw
def support(year):
    d=read(year)
    print(year,'weight',d.SPFWT0.sum(),'N',len(d))
    print('Employee',d.D_Q04.eq(1).sum(),'self employed',d.D_Q04.eq(2).sum())
    e=d.loc[d.D_Q04.eq(1)]
    print('Age',e.AGEG10LFSEXT.value_counts(dropna=False).sort_index().to_dict())
    print('Required',e.D_Q12A.value_counts(dropna=False).sort_index().to_dict())
    print('D_Q12B skip by education',e.groupby('D_Q12A',dropna=False).D_Q12B.agg(['size','count']).to_string())
    print('Nonemployee D_Q12A',d.loc[~d.D_Q04.eq(1)].D_Q12A.notna().sum())
    print('Recent',e.D_Q05A2US_C.value_counts(dropna=False).sort_index().to_dict())
    u=e.loc[e.D_Q12A.isin([2,3,7,9,11,12,13,14]) & e.D_Q12B.isin([1,2,3])]
    print('u',len(u),'working ages',u.AGEG10LFSEXT.between(2,4).sum(),'ISCO2 valid',u.ISCO2C.between(1,96).sum(),'ISCO2 count',u.ISCO2C.nunique())
    print('occupation support',u.loc[u.ISCO2C.between(1,96)].groupby('ISCO2C').size().to_dict())
    print('usable own school',u.B_Q01A.between(1,14).sum(),'training',u.F_Q07B.isin([1,2]).sum())
    print('initial coding',e.groupby(['D_Q12A','D_Q12AUS_C']).size().to_dict())
    print('weight zero counts',d.filter(regex='SPFWT').eq(0).sum().describe().to_dict())
if __name__=='__main__':
    for y in [14,17]:
        support(y)
