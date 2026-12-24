"""Compare percentage-point gain with fraction of initial enrolment gap closed."""
from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).parent
results=[]
local = root.parent.parent
full = pd.read_csv(local/"education-sequence/primary_net.csv").dropna(subset=["Girls","Code"])
import json
meta = json.loads((Path.home()/"atlas-work-2026-11-23/lead_verify/mirror/data/data/meta.json").read_text())
countries = {c for c,v in meta.items() if v["region"]!="Aggregates"}
full = full[full.Code.isin(countries)]
later = full[["Code","Year","Girls"]].copy()
later.Year -= 10
all_pri = full.merge(later,on=["Code","Year"])
all_pri = all_pri[all_pri.Year.between(1995,2015)].rename(columns={"Code":"code","Girls_x":"base"})
all_pri["gain"] = all_pri.Girls_y-all_pri.base
all_pri["level"] = "pri"
for source in ("history","modern","all_primary"):
    rows = all_pri if source=="all_primary" else pd.read_csv(root/(source+"_errors.csv"))
    for level in ("pri","sec"):
        data = rows[rows.level==level].copy()
        if data.empty:
            continue
        data["closed"] = data.gain/(100-data.base)
        for lo,hi in [(20,50),(50,80),(80,90),(90,95)]:
            subset=data[(data.base>=lo)&(data.base<hi)]
            by=subset.groupby("code")[["gain","closed"]].median()
            results.append(dict(source=source,level=level,lo=lo,hi=hi,rows=len(subset),countries=len(by),
                                median_gain=by.gain.median(),median_fraction_closed=by.closed.median(),
                                countries_losing_ground=sum(by.gain<0)))
        # Keep only countries observed in both adjacent stages.
        for low,mid,high in [(50,80,90),(80,90,95)]:
            a = data[(data.base>=low)&(data.base<mid)].groupby("code")[["gain","closed"]].median()
            b = data[(data.base>=mid)&(data.base<high)].groupby("code")[["gain","closed"]].median()
            diff = (b-a).dropna()
            print(source,level,low,mid,high,len(diff),sum(diff.closed<0),diff.median().round(3).to_dict())
            if len(diff):
                diff.to_csv(root/f"{source}_{level}_{mid}_paired.csv")

pd.DataFrame(results).to_csv(root/"stage_gaps.csv",index=False)
