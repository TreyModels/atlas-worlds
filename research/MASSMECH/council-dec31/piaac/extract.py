"""Read only the needed aggregate-survey variables from the zipped NCES fixed-width files."""
from pathlib import Path
import hashlib
import re
from zipfile import ZipFile
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
hashes={'14':'0e0084de65991ea067c73955f9e0b4e63444c0fdf66bd4a25f5f36db7f1da6c5',
        '17':'f26190186cb6c63ef544bea2e476725c1d3b6ca5cf88df4de34e3d056153c12d'}
items=['AGEG5LFSEXT','GENDER_R','D_Q04','D_Q03','D_Q08A','D_Q10_C','D_Q12A_ISCED11','B_Q01A_ISCED11',
       'B_Q02A','D_Q12B','D_Q12C','D_Q05A2US_C','ISCO1C','ISCO2C','ISCO08_CUS_C','D_Q16C','D_Q18B',
       'D_Q03US','EARNHRUS_C','F_Q07A','F_Q07B','D_Q09US_C','LEARNATWORK','ICTWORK','READWORK','WRITWORK','NUMWORK']
items+=['SPFWT'+str(j) for j in range(81)]+[s+str(k) for s in ['PVLIT','PVNUM'] for k in range(1,11)]
def read(year):
    file=root/(year+'.zip')
    assert hashlib.sha256(file.read_bytes()).hexdigest()==hashes[year]
    with ZipFile(file) as z:
        sas=next(k for k in z.namelist() if k.endswith('.sas'))
        dat=next(k for k in z.namelist() if k.endswith('.dat'))
        script=z.read(sas).decode('latin1')
        defs={name:(int(i)-1,int(width),int(dec or '0')) for i,name,width,dec in re.findall(r'@([0-9]+)\s+(\w+)\s+\$?([0-9]+)\.(\d*)',script)}
        fields=[k for k in items if k in defs]
        rows=z.read(dat).splitlines()
        p={}
        for key in fields:
            start,width,dec=defs[key]
            raw=[r[start:start+width].decode('ascii').strip() for r in rows]
            if key.startswith('ISCO'):
                p[key]=raw
            else:
                vals=pd.to_numeric(pd.Series(raw),errors='coerce')
                p[key]=vals/10**dec if dec and not any('.' in x for x in raw) else vals
        p=pd.DataFrame(p)
        p['year']=int(year)
        assert p.SPFWT0.gt(0).all()
        assert len(p)=={'14':8670,'17':3660}[year]
        assert pd.to_numeric(p.D_Q12A_ISCED11).between(1,9).sum()=={'14':4277,'17':2168}[year]
        return p
if __name__=='__main__':
    for year in ['14','17']:
        p=read(year)
        print(year,len(p),round(p.SPFWT0.sum()),'missing',set(items)-set(p.columns))
        print(p[['D_Q04','D_Q12A_ISCED11','B_Q01A_ISCED11','D_Q12B','D_Q12C','D_Q03','D_Q08A','D_Q10_C','D_Q16C','D_Q18B','D_Q03US','B_Q02A']].describe().round(3).T[['count','min','max']].to_string())
        print(p[['PVLIT1','PVNUM1','READWORK','NUMWORK','SPFWT0']].mean())
        print(p[p.D_Q04==1].ISCO2C.value_counts().head(5))
