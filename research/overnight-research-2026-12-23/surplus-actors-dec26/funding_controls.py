"""Assess support for comparing a newly funded system with a similar not-yet-funded one."""
from pathlib import Path
import numpy as np
import pandas as pd
out=Path(__file__).resolve().parent
s=pd.read_csv(out/"state_dates.csv").dropna(subset=["code","funding"]).set_index("code")
europe=set("AUT BEL DNK FIN FRA GRC IRL ITA NLD NOR PRT ESP SWE CHE".split())
s["region"]=["Europe" if c in europe else "Latin America and Caribbean" for c in s.index]
hist=pd.read_csv(out.parent/"global-history-dec26/historical_cells.csv").query('stage=="pri"')
h=hist.pivot(index="code",columns="year",values="enrolment")
named=hist.pivot(index="code",columns="year",values="named")
rows=[]
for code,r in s.iterrows():
    base=(int(r.funding)-1)//5*5
    years=[base-5,base,base+10]
    for cap in [5,10]:
        z=h.reindex(columns=years).dropna()
        info=dict(code=code,funding=int(r.funding),base=base,caliper=cap)
        if code not in z.index:
            rows.append(dict(**info,status="missing education endpoints"))
            continue
        candidate=s[(s.funding>base+10)&s.region.eq(r.region)].index.intersection(z.index)
        v=z.loc[candidate]
        level=(v[base]-z.loc[code,base]).abs()
        pre=(v[base]-v[base-5]-(z.loc[code,base]-z.loc[code,base-5])).abs()
        dist=(level+pre)[(level<=cap)&(pre<=cap)].sort_values()
        if dist.empty:
            rows.append(dict(**info,status="no eligible control"))
            continue
        ctrl=dist.index[0]
        delta=z.loc[code,base+10]-z.loc[code,base]
        control=z.loc[ctrl,base+10]-z.loc[ctrl,base]
        rows.append(dict(**info,status="paired",control=ctrl,baseline_enrolment=z.loc[code,base],
                         both_named_endpoints=bool(named.loc[[code,ctrl],years].all().all()),
                         own_gain=delta,comparison_gain=control,difference=delta-control))
pd.DataFrame(rows).to_csv(out/"funding_comparisons.csv",index=False,float_format="%.5g")
