"""Prepare observed lower-secondary annual counts and repetition rates, both releases."""
import hashlib
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
import numpy as np
out=Path(__file__).resolve().parent
base=Path.home()/'overnight-research-local'
archives={'feb':('astra-inputs/OPRI-202602.zip','7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca'),'nov':('entry-validation/opri-tail','eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac')}
keys=['20064','20070','SAP.2','SAP.3','999975','999976','NERT.2.CP','OFST.2.CP','41940','41939','REPR.2.CP']+[f'REPR.2.G{i}.CP' for i in range(1,7)]+[str(i) for i in range(41933,41939)]
wide=pd.read_csv(out.parent/'joint/panel.csv.gz').query("stage=='lower'").set_index(['edition','code','year'])
data=[]
for vintage,(path,token) in archives.items():
    fp=base/path
    assert hashlib.sha256(fp.read_bytes()).hexdigest()==token
    with ZipFile(fp) as z:
        labels=pd.read_csv(z.open('OPRI_LABEL.csv'),dtype=str)
        labels[labels.INDICATOR_ID.isin(keys)].to_csv(out/f'labels-{vintage}.csv',index=False)
        pieces=[]
        for q in pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),chunksize=200000,dtype=str,keep_default_na=False):
            pieces.append(q[q.INDICATOR_ID.isin(keys)&q.YEAR.astype(int).between(1998,2024)])
    a=pd.concat(pieces).rename(columns={'COUNTRY_ID':'code','YEAR':'year','INDICATOR_ID':'item'})
    a['year']=a.year.astype(int)
    a['VALUE']=pd.to_numeric(a.VALUE)
    assert not a.duplicated(['code','year','item']).any()
    p=a.pivot(index=['code','year'],columns='item',values='VALUE').sort_index()
    f=a.pivot(index=['code','year'],columns='item',values='QUALIFIER').sort_index()
    x=wide.loc[vintage].copy().sort_index()
    x=x.join(p.reindex(columns=keys))
    assert np.allclose(x.roll,x['20064'],equal_nan=True)
    assert np.allclose(x.net,x['NERT.2.CP'],equal_nan=True)
    x['edition']=vintage
    x['repeat']=x['41940']
    x['next_repeat']=x.groupby('code').repeat.shift(-1)
    x['rate']=x['REPR.2.CP']
    x['nonrepeat']=x.roll-x.repeat
    x['implied_general']=100*x.next_repeat/x.rate.where(x.rate.gt(0))
    x['match_total']=(x.implied_general/x.roll-1).abs().le(.001)
    x['clean_direct']=f.reindex(x.index)[['20064','SAP.2','41940','NERT.2.CP','OFST.2.CP']].eq('').all(axis=1)
    x['direct_ok']=x.valid&x.repeat.ge(0)&x.repeat.le(x.roll)
    x['any']=x.age-x.outside
    x['age_shift']=x.groupby('code').age.shift(-1)
    x['grade_ok']=True
    x['reconstructed']=0.
    x['all_repeaters']=0.
    for i in range(1,7):
        r=x[str(41932+i)]
        z=x[f'REPR.2.G{i}.CP']
        count=100*r.groupby('code').shift(-1)/z.where(z.gt(0))
        x[f'grade{i}']=count
        x[f'repeat{i}']=r
        x[f'new{i}']=count-r
        x['grade_ok'] &= (x.duration<i)|(count.ge(1)&r.ge(0)&count.ge(r))
        x['reconstructed']+=count.where(x.duration>=i,0)
        x['all_repeaters']+=r.where(x.duration>=i,0)
    x['roll_ok']=(x.reconstructed/x.roll-1).abs().le(.001)
    x['repeat_ok']=x.all_repeaters.eq(x.repeat)
    x['full_trace']=x.grade_ok&x.roll_ok&x.repeat_ok&x.direct_ok&x.duration.between(2,6)
    x['last_grade']=np.nan
    for i in range(2,7):
        x.loc[x.duration==i,'last_grade']=x[f'new{i}']
    print(vintage,x[['direct_ok','match_total','grade_ok','full_trace']].sum().to_dict())
    print(x[x.full_trace].groupby('duration').agg(n=('roll','size'),systems=('roll',lambda a:a.index.get_level_values(0).nunique())).to_string())
    data.append(x.reset_index())
pd.concat(data,ignore_index=True).to_csv(out/'annual.csv.gz',index=False,compression={'method':'gzip','mtime':0})
