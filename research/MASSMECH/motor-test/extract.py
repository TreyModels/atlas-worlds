from pathlib import Path
import os,json,hashlib
import numpy as np,pandas as pd
from zipfile import ZipFile
H=Path(os.getenv('H', '../../overnight-research-2026-12-23'))
raw=Path(os.getenv('RAW',Path.home()/'overnight-research-local'))
mirror=Path(os.getenv('MIRROR',Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data'))
paths=[]
def read(path,name,keys):
    paths.append(path)
    with ZipFile(path) as z:
        it=pd.read_csv(z.open(name+'_DATA_NATIONAL.csv'),chunksize=200000,dtype={'INDICATOR_ID':str})
        f=pd.concat([q[q.INDICATOR_ID.isin(keys)] for q in it])
        f.to_csv(name+'_reported.csv.gz',index=False,compression={'method':'gzip','mtime':0})
        return f.pivot(index=['COUNTRY_ID','YEAR'],columns='INDICATOR_ID',values='VALUE').rename_axis(['code','year'])
stages={'1':'20062','2':'20064','3':'20070','5T8':'25053'}
op=read(raw/'astra-inputs/OPRI-202602.zip','OPRI',[s for k,v in stages.items() for s in [v,'SAP.'+k,'ETOIP.'+k+'.PR','ETOIP.'+k+'.PU']])
sd=read(raw/'comparative-transitions-dec26/sdg202611.zip','SDG',['XGDP.FSHH.FFNTR','XGDP.FSGOV.FFNTR'])
meta=json.loads((mirror/'meta.json').read_text())
regions={k:v['region'].strip() for k,v in meta.items() if v['region'].strip()!='Aggregates' and len(k)==3}
paths.extend([mirror/'meta.json',H/'spending-growth-dec26/panel.csv.gz'])
m=pd.read_csv(paths[-1]).set_index(['code','year'])[['income','population','all']]
for c in ['urban','fertility','wage_emp','electricity']:
    paths.append(mirror/(c+'.json'))
    q=pd.DataFrame(json.loads(paths[-1].read_text()),columns=['code','year',c]).set_index(['code','year'])
    m=m.join(q[[c]],how='outer')
base=m.join(sd.rename(columns={'XGDP.FSHH.FFNTR':'hhGDP','XGDP.FSGOV.FFNTR':'govGDP'}),how='outer')
base['hhpc']=base.hhGDP*base.income/100
base['govpc']=base.govGDP*base.income/100
out=[]
for k,v in stages.items():
    cols=[v,'SAP.'+k,'ETOIP.'+k+'.PR','ETOIP.'+k+'.PU']
    d=op.reindex(columns=cols).copy()
    d.columns=['roll','age','private_share','public_share']
    ok=(d.private_share+d.public_share-100).abs().lt(.1)&d.private_share.between(0,100)&d.public_share.between(0,100)&d.age.gt(0)&d.roll.gt(0)
    d['private']=(d['roll']*d.private_share/100).where(ok)
    d['public']=(d['roll']*d.public_share/100).where(ok)
    d=d.join(base,how='outer').reset_index()
    d['region']=d.code.map(regions)
    out.append(d[d.region.notna()&d.year.between(1970,2024)].assign(stage=k))
a=pd.concat(out,ignore_index=True)
a.to_csv('aggregate.csv.gz',index=False,compression={'method':'gzip','mtime':0})
Path('sources.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},indent=2))
print(a.groupby('stage')[['hhpc','govpc','private','public','income','wage_emp']].count())
for key in ['hhpc','private','govpc']:
    g=a.dropna(subset=[key]).groupby('stage')
    print(key,g.code.nunique(),g.year.min(),g.year.max())
