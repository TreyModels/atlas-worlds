"""Extract national UIS cells with their flags. No interpolation or gap filling."""
import json
import hashlib
from pathlib import Path
import sys
from zipfile import ZipFile

import pandas as pd

out=Path(__file__).resolve().parent
raw=Path(sys.argv[1])
matches=pd.read_csv(out/'matches.csv')
subset=matches[(matches['rank']<=2)&(matches.design=='main') | (matches['rank']==1)&(matches.design=='schooling_only')]
codes=set(subset.case)|set(subset.control)
files=[('OPRI',raw/'astra-inputs/OPRI-202602.zip',{'20070':'roll','20170':'staff','SAP.3':'age','999978':'duration'}),
       ('SDG',raw/'comparative-transitions-dec26/sdg202611.zip',{'CR.1':'primary_survey','CR.MOD.1':'primary_model','YEARS.FC.FREE.1T3':'free_years'})]
frames=[];sources={}
for pre,path,keys in files:
    with ZipFile(path) as z:
        with z.open(pre+'_DATA_NATIONAL.csv') as f:
            for g in pd.read_csv(f,chunksize=200000,dtype={'INDICATOR_ID':str},keep_default_na=False):
                s=g[g.INDICATOR_ID.isin(keys)&g.COUNTRY_ID.isin(codes)&g.YEAR.between(1994,2020)].copy()
                if len(s):
                    s['series']=s.INDICATOR_ID.map(keys)
                    frames.append(s)
        labels=pd.read_csv(z.open(pre+'_LABEL.csv'),dtype=str)
        sources[pre]={'archive':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                      'labels':dict(labels[labels.INDICATOR_ID.isin(keys)].iloc[:,:2].values)}
v=pd.concat(frames).rename(columns={'COUNTRY_ID':'code','YEAR':'year','VALUE':'value','QUALIFIER':'flag','MAGNITUDE':'magnitude'})
assert not v.duplicated(['code','year','series']).any()
v.sort_values(['code','series','year']).to_csv(out/'source_cells.csv',index=False)
(out/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
