"""Nationwide primary fee reforms, using enrolment-year labels in UIS."""
from zipfile import ZipFile
import hashlib
import json
import numpy as np
import pandas as pd
from transitions import OUT, LOCAL

events={'MWI':1994,'UGA':1997,'KEN':2003,'GHA':2005}
earliest={**events,'MWI':1991,'GHA':2003}
archive=LOCAL/'astra-inputs/OPRI-202602.zip'
names={'20062':'pupils','20162':'teachers','SAP.1':'age_population','GER.1':'primary_ger','GER.2T3':'secondary_ger'}
with ZipFile(archive) as z, z.open('OPRI_DATA_NATIONAL.csv') as f:
    chunks=pd.read_csv(f,chunksize=150000,dtype={'INDICATOR_ID':str},low_memory=False)
    data=pd.concat([g[g.COUNTRY_ID.isin(events)&g.INDICATOR_ID.isin(names)] for g in chunks])
data['measure']=data.INDICATOR_ID.map(names)
v=data.set_index(['COUNTRY_ID','YEAR','measure'],verify_integrity=True).VALUE

def change(code,item,start,end):
    a=v.get((code,start,item),np.nan)
    b=v.get((code,end,item),np.nan)
    if item.endswith('ger'):
        return b-a
    return 100*(b/a-1) if a>0 else np.nan

rows=[]
for code,date in events.items():
    for start,end in [(-3,-1),(-1,1),(-1,2)]:
        for item in names.values():
            control={c:change(c,item,date+start,date+end) for c in events if c!=code and earliest[c]>date+end}
            control={c:float(a) for c,a in control.items() if pd.notna(a)}
            observed=change(code,item,date+start,date+end)
            ref=np.mean(list(control.values())) if control else np.nan
            rows.append(dict(country=code,reform=date,start=start,end=end,measure=item,
                             initial=v.get((code,date+start,item)),final=v.get((code,date+end,item)),
                             change=observed,controls=','.join(sorted(control)),control_changes=json.dumps(control),
                             contrast=observed-ref))
pd.DataFrame(rows).to_csv(OUT/'fee_reform_changes.csv',index=False)
(OUT/'fee_inputs.json').write_text(json.dumps({'archive':str(archive),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
'event_years':events,'earliest_policy_or_pilot':earliest},indent=2)+'\n')
