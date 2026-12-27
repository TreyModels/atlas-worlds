"""Assemble every retrieved comparison, correct multiplicity, and write compact tables."""
import gzip,json,sqlite3
import numpy as np
import pandas as pd
from fetch import cache,catalogue,here,reason

shards=cache/'shards'
db=sqlite3.connect(cache/'results.sqlite')
db.executescript('DROP TABLE IF EXISTS scores; CREATE TABLE scores (id TEXT,stratum TEXT,mode TEXT,stage TEXT,direction TEXT,systems INTEGER,windows INTEGER,r REAL,lo REAL,hi REAL,p REAL,fmi REAL,holm REAL,bh REAL);')
names=['stratum','mode','stage','direction','systems','windows','r','lo','hi','p','fmi']
retrieval=pd.read_csv(here/'retrieval.csv').set_index('id')
coverage=[]; validation=[]; exclusions=[]
for _,row in catalogue.iterrows():
    file=shards/(row.id+'.json.gz')
    data=json.loads(gzip.open(file,'rt').read()) if file.exists() else {}
    status=data.get('status',retrieval.loc[row.id,'status'])
    if status=='cached':raise ValueError('Unprocessed '+row.id)
    entries=data.get('results',[])
    db.executemany('insert into scores values(?,?,?,?,?,?,?,?,?,?,?,?,NULL,NULL)',
                   ((row.id,*[rec.get(k) for k in names]) for rec in entries))
    exclusions.extend((row.id,*x) for x in data.get('skipped',[]))
    validation.extend((row.id,*x) for x in data.get('validation',[]))
    coverage.append(dict(id=row.id,status=status,strata=data.get('screened',0),
                         early_exclusions=len(data.get('skipped',[])),attempts=len(entries),
                         estimated=sum('r' in x for x in entries)))
db.commit()
for mode in ('observed','imputed'):
    vals=pd.read_sql('select rowid,p from scores where mode=? and p is not null order by p',db,params=[mode])
    n=len(vals)
    if n:
        p=vals.p.to_numpy()
        holm=np.minimum(1,np.maximum.accumulate(p*np.arange(n,0,-1)))
        bh=np.minimum(1,np.minimum.accumulate((p*n/np.arange(1,n+1))[::-1])[::-1])
        db.executemany('update scores set holm=?,bh=? where rowid=?',zip(holm,bh,map(int,vals.rowid)))
db.commit()

def export(query,name):
    with gzip.open(here/name,'wt') as out:
        first=True
        for part in pd.read_sql(query,db,chunksize=25000):
            part.to_csv(out,index=False,header=first,float_format='%.12g');first=False

export('select * from scores','matrix.csv.gz')
export('select * from scores where holm<=0.05 or bh<=0.05','discoveries.csv.gz')
pd.DataFrame(coverage).to_csv(here/'coverage.csv',index=False)
pd.DataFrame(exclusions,columns=['id','stratum','reason']).to_csv(here/'excluded_strata.csv.gz',index=False)
pd.DataFrame(validation,columns=['id','stratum','masked','mae_analysis_scale','coverage95']).to_csv(here/'imputation_validation.csv.gz',index=False)
pd.read_sql('select mode,stage,direction,count(p) as estimable,sum(holm<=0.05) as holm_hits,sum(bh<=0.05) as bh_hits,count(distinct case when holm<=0.05 then id end) as holm_tables from scores group by mode,stage,direction',db).to_csv(here/'counts.csv',index=False)
