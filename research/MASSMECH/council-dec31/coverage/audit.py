"""Check original UIS release for upper-secondary records with unusual annual changes."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import pandas as pd
import numpy as np
from sys import argv

folder=Path(__file__).resolve().parent
source=Path(argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest()==Path('trajectories/data/UPSTREAM.sha256').read_text().split()[0]
cases=pd.read_csv(folder/'cases.csv').query("stage=='upper' and jump_review")
keys={(r.code,str(y)) for r in cases.itertuples() for y in range(r.t,r.t+4)}
indicators=['20070','SAP.3','ETOIP.3.PR','ETOIP.3.PU']
with ZipFile(source) as z:
    for name in ['OPRI_DATA_NATIONAL','OPRI_METADATA']:
        records=[]
        for m in pd.read_csv(z.open(name+'.csv'),chunksize=200000,dtype=str,keep_default_na=False):
            data=m[m.COUNTRY_ID.isin(cases.code)&m.INDICATOR_ID.isin(indicators)]
            records.append(data[[(code,year) in keys for code,year in zip(data.COUNTRY_ID,data.YEAR)]])
        table=pd.concat(records).sort_values(['COUNTRY_ID','YEAR','INDICATOR_ID'])
        table.to_csv(folder/(name+'.csv'),index=False)
        if name=='OPRI_DATA_NATIONAL':
            values=table.assign(VALUE=pd.to_numeric(table.VALUE)).pivot(index=['COUNTRY_ID','YEAR'],columns='INDICATOR_ID',values='VALUE')
            for r in cases.itertuples():
                for year,roll,age in [(r.t,r.roll0,r.age0),(r.t+3,r.roll3,r.age3)]:
                    v=values.loc[r.code,str(year)]
                    assert v['20070']==roll and v['SAP.3']==age
            shares=values[['ETOIP.3.PR','ETOIP.3.PU']].dropna()
            assert np.allclose(shares.sum(axis=1),100)
