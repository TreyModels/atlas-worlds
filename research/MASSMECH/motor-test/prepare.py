"""Extract aggregate-only pay comparisons and national-account purchases."""
from pathlib import Path
import os, json,hashlib
import pandas as pd,numpy as np
cache=Path(os.environ.get('RAW',str(Path.home()/'overnight-research-local')))/'surplus-actors-dec26'
w=pd.read_csv(cache/"ilo.bin",compression="gzip")
w=w[w.sex.eq("SEX_T") & w.obs_status.isna() & w.time.le(2024) & w.classif1.isin(["EDU_AGGREGATE_"+x for x in ["ADV","INT","BAS"]])]
w=w.pivot(index=["ref_area","source","time"],columns="classif1",values="obs_value")
for level,a,b in [("upper","INT","BAS"),("tertiary","ADV","INT")]:
    w[level]=100*np.log(w["EDU_AGGREGATE_"+a].where(lambda x:x>0)/w["EDU_AGGREGATE_"+b].where(lambda x:x>0))
# National accounts (domestic household consumption by purpose), chain-linked volumes.
geo=dict(x.split(":") for x in """AL:ALB AT:AUT BA:BIH BE:BEL BG:BGR CH:CHE CY:CYP CZ:CZE DE:DEU DK:DNK EE:EST EL:GRC
ES:ESP FI:FIN FR:FRA HR:HRV HU:HUN IE:IRL IS:ISL IT:ITA LT:LTU LU:LUX LV:LVA ME:MNE MK:MKD MT:MLT NL:NLD
NO:NOR PL:POL PT:PRT RO:ROU RS:SRB SE:SWE SI:SVN SK:SVK TR:TUR UK:GBR XK:XKX""".split())
records=[]
for doc in json.loads((cache/"eurostat.json").read_bytes())["series"]["docs"]:
    dims=doc["dimensions"]
    if dims["geo"] not in geo:
        assert dims["geo"].startswith(("EU","EA"))
        continue
    for year,value in zip(doc["period"],doc["value"]):
        records.append((geo[dims["geo"]],int(year),dims["coicop"],pd.to_numeric(value,errors="coerce")))
ee=pd.DataFrame(records,columns=["code","year","purpose","value"]).pivot(index=["code","year"],columns="purpose",values="value")
compress={'method':'gzip','mtime':0}
w[['upper','tertiary']].rename_axis(['code','source','year']).dropna(how='all').to_csv('pay.csv.gz',compression=compress)
ee[['CP102','CP104']].dropna(how='all').to_csv('purchases.csv.gz',compression=compress)
Path('wage_sources.json').write_text(json.dumps({p:hashlib.sha256((cache/p).read_bytes()).hexdigest() for p in ['ilo.bin','eurostat.json']},indent=2))
