"""How often was an actor directly measured in the five years preceding a milestone?"""
from pathlib import Path
import json,sys
import pandas as pd
out=Path(__file__).resolve().parent
raw=Path(sys.argv[1])
h=pd.read_csv(out.parent/"global-history-dec26/historical_cells.csv")
w=pd.read_csv(raw/"ilo.bin",compression="gzip")
w=w[w.sex.eq("SEX_T") & w.obs_status.isna() & w.obs_value.gt(0)]
w=w.pivot(index=["ref_area","source","time"],columns="classif1",values="obs_value").reset_index()
def valid_years(frame,code,year):
    return {k:set(g[year].astype(int)) for k,g in frame.groupby(code)}
wages={}
for stage,levels in [("sec",["BAS","INT"]),("ter",["INT","ADV"])]:
    wages[stage]=valid_years(w.dropna(subset=["EDU_AGGREGATE_"+a for a in levels]),"ref_area","time")
firms=pd.DataFrame(json.loads((raw/"IC.FRM.WRKF.WK10.json").read_bytes())[1]).dropna(subset=["value"])
firms=valid_years(firms,"countryiso3code","date")
laws=pd.read_csv(out/"state_dates.csv").set_index("code").funding.dropna().to_dict()
episodes=[]
for (stage,code),f in h.groupby(["stage","code"]):
    f=f.sort_values("year").reset_index(drop=True)
    for cut in [20,50,80]:
        hit=f.index[(f.enrolment>=cut)&(f.enrolment.shift(-1)>=cut)&f.year.diff(-1).eq(-5)]
        if not len(hit) or not hit[0]:continue
        i=hit[0]
        if f.enrolment[i-1]>=cut or f.year[i-1]!=f.year[i]-5:continue
        base=int(f.year[i-1])
        before=set(range(base-4,base+1))
        episodes.append(dict(stage=stage,code=code,threshold=cut,first_above=base+5,
                             firm_survey=int(bool(before & firms.get(code,set()))),
                             wage_gap=(int(bool(before & wages[stage].get(code,set()))) if stage in wages else None),
                             central_primary_funding_date_known=int(code in laws) if stage=="pri" else None))
d=pd.DataFrame(episodes)
d.to_csv(out/"origin_coverage_country.csv",index=False)
d.groupby(["stage","threshold"]).agg(bounded=("code","size"),firm_surveys=("firm_survey","sum"),
      wage_gaps=("wage_gap",lambda x:x.sum(min_count=1)),funding_dates=("central_primary_funding_date_known",lambda x:x.sum(min_count=1))).to_csv(out/"origin_coverage.csv")
