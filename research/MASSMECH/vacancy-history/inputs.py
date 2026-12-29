"""Load restricted DHS files locally. Print no individual records or keys."""
from pathlib import Path
import sys,pyreadstat, numpy as np,pandas as pd
extras={1993:[],1998:[],2003:[],2008:['sh09','sh10e','sh10f'],2013:['sh110','sh111e','sh111f'],2017:['sh09a','sh09bh','sh09bi'],2022:['sh20b','sh20ca','sh20cb']}
def read(file,cols):
    importer=pyreadstat.read_dta if file.suffix=='.DTA' else pyreadstat.read_sas7bdat
    _,meta=importer(file,metadataonly=True)
    fields={a.lower():a for a in meta.column_names}
    data,_=importer(file,usecols=[fields[k] for k in cols])
    data.columns=data.columns.str.lower()
    return data
def load(root,y):
    folder=root/str(y)
    p,=[p for p in folder.glob('PHPR*/PHPR*FL.*') if p.suffix in ('.SAS7BDAT','.DTA')]
    cols='hv005 hv021 hv022 hv023 hv024 hv025 hv103 hv104 hv105 hv108 hv109'.split()
    if y in [2003,2017,2022]:cols+=['hv121','hv122']
    if y==2022:cols+=['sh17b','sh19b']
    cols+=['hhid' if y<2003 else 'hv270']
    d=read(p,cols+extras[y])
    raw=[p]
    if y<2003:
        q,=folder.glob('PHWI*/*.SAS7BDAT')
        a=read(q,['whhid','wlthind5'])
        raw.append(q)
        token=a.whhid.str.strip()
        assert token.is_unique
        d['hv270']=d.hhid.str.strip().map(pd.Series(a.wlthind5.to_numpy(),index=token))
        d=d.drop(columns=['hhid'])
    return d.loc[d.hv005.gt(0)].reset_index(drop=True),raw
if __name__=='__main__':
    for y in extras:
        d,raw=load(Path(sys.argv[1]),y)
        print(y,'known wealth pct',round(100*d.hv270.isin([1,2,3,4,5]).mean(),1),'design counts')
        for f in ['hv022','hv023','hv024']:
            q=d.groupby(f).hv021.nunique()
            print(f,len(q),q.min(),d.groupby('hv021')[f].nunique().max(),d[f].isna().mean())
        print('PSUs',d.hv021.nunique())
