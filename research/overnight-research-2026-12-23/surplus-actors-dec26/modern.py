"""Prospective timing tests for three distinct actor predictions in modern systems."""
from pathlib import Path
from zipfile import ZipFile
import sys,json
import numpy as np
import pandas as pd
from scipy.stats import t

out=Path(__file__).resolve().parent
raw=Path(sys.argv[1])
cache=raw/"surplus-actors-dec26"
schools=pd.read_csv(out.parent/"cross-level-dec26/annual_panel.csv.gz").set_index(["code","year"])
spend=pd.read_csv(out.parent/"spending-growth-dec26/panel.csv.gz").set_index(["code","year"])
p=schools.join(spend[["all","income","primary","secondary","tertiary"]],how="left")
with ZipFile(raw/"global-goals-dec26/GC.TAX.TOTL.GD.ZS.zip") as z:
    tax=pd.read_csv(z.open(next(n for n in z.namelist() if n.startswith("API_"))),skiprows=4)
tax=tax.set_index("Country Code").filter(regex=r"^\d{4}$").rename(columns=int).stack()
tax[~tax.between(0,100)].rename("reported_tax_pct_gdp").to_csv(out/"excluded_tax_values.csv")
p["tax_share"]=tax.where(tax.between(0,100))
p["log_tax_pc"]=100*np.log((p.income*p.tax_share/100).where(lambda x:x>0))
for stage in ["primary","secondary","tertiary","all"]:
    p["log_"+stage]=100*np.log(p[stage].where(p[stage]>0))
for k,field in [("IC.FRM.WRKF.WK10","firms_constraint"),("IC.FRM.TRNG.ZS","firms_train")]:
    d=pd.DataFrame(json.loads((cache/(k+".json")).read_bytes())[1]).rename(columns={"countryiso3code":"code","date":"year"})
    d=d[d.code.isin(p.index.get_level_values(0))]
    d.year=d.year.astype(int)
    p[field]=d.set_index(["code","year"]).value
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
for stage,what in [("upper","CP102"),("tertiary","CP104"),("all","CP10")]:
    per_person=1e6*ee[what]/spend.population
    p["hh_"+stage]=100*np.log(per_person.where(per_person>0))
    if stage!="all":
        ages=p.tertiary_age if stage=="tertiary" else p.lower_age+p.upper_age
        per_age=1e6*ee[what]/ages.where(ages>0)
        p["hh_age_"+stage]=100*np.log(per_age.where(per_age>0))
rows=[]
def offset(series,n):
    s=series.rename("value").reset_index()
    s.iloc[:,-2]-=n
    return s.set_index(list(s.columns[:-1])).value

def base_frame(outcome,h,future=None):
    y=p[outcome]
    return pd.DataFrame(dict(y=offset(y,future or h)-y,y_pre=y-offset(y,-h),baseline=y,income=np.log(p.income.where(p.income>0))))

def add(d,actor,measure,outcome,h,future=None):
    d=d.dropna().reset_index()
    d["actor"],d["measure"],d["outcome"],d["h"]=actor,measure,outcome,h
    d["future"]=future or h
    rows.append(d)
for h in (3,5):
    for stage in ["upper","tertiary"]:
        o=stage+"_ger"
        pre=w[stage]-offset(w[stage],-h)
        # Never bridge two wage-survey sources. Select one source per system/year,
        # preferring the longest wage series, with source ID as the tie breaker.
        tmp=pre.rename("x").dropna().reset_index().rename(columns={"ref_area":"code","time":"year"})
        counts=w[stage].groupby(level=[0,1]).count().rename("source_years").reset_index().rename(columns={"ref_area":"code"})
        tmp=tmp.merge(counts,on=["code","source"]).sort_values(["source_years","source"],ascending=[False,True]).drop_duplicates(["code","year"])
        for outcome in [o,"hh_"+stage,"hh_age_"+stage]:
            d=base_frame(outcome,h).join(tmp.set_index(["code","year"])[["x","source"]])
            d["participation"]=p[o]
            d["prior_participation_change"]=p[o]-offset(p[o],-h)
            # Preserve the unrestricted sample when the optional saturation test lacks enrolment.
            d["high_rising"]=(d.participation.ge(50 if stage=="tertiary" else 80) & d.prior_participation_change.gt(0))
            d=d.drop(columns=["participation","prior_participation_change"])
            add(d,"family","prior_wage_gap_change",outcome,h)
    for o in ["primary_completion","lower_ger","upper_ger","tertiary_ger"]:
        for f in ["firms_constraint","firms_train","tax_share"]:
            d=base_frame(o,h)
            d["x"]=p[f]
            add(d,"state" if f=="tax_share" else "employer",f,o,h)
    for stage in ["primary","secondary","tertiary","all"]:
        for o in ["tax_share","log_tax_pc"]:
            for future in ([5,10,15] if h==5 else [3]):
                d=base_frame(o,h,future)
                d["x"]=p["log_"+stage]-offset(p["log_"+stage],-h)
                add(d,"state","prior_spending_growth_"+stage,o,h,future)
panel=pd.concat(rows,ignore_index=True)
panel.to_csv(out/"modern_windows.csv.gz",index=False,compression={"method":"gzip","mtime":0},float_format="%.9g")
est=[]
def fit(g,fe):
    g=g.copy()
    keys=["year","code"] if fe else ["year"]
    for _ in range(50):
        n=len(g)
        for key in keys: g=g[g.groupby(key).x.transform("size")>=2]
        if len(g)==n: break
    groups=g.code.nunique()
    meta=dict(systems=groups,windows=len(g))
    if groups<10 or len(g)<25:return meta
    # Residualize on year, optional country, and baseline outcome, prior trend and income.
    controls=pd.concat([g[["baseline","y_pre","income"]],*(pd.get_dummies(g[k],drop_first=True,dtype=float) for k in keys)],axis=1)
    c=np.column_stack([np.ones(len(g)),controls])
    a=g[["x","y"]].to_numpy(float)
    x,y=(a-c@np.linalg.lstsq(c,a,rcond=None)[0]).T
    dof=len(g)-np.linalg.matrix_rank(c)-1
    if x@x<1e-8 or dof<3:return meta
    slope=x@y/(x@x)
    scores=pd.Series(x*(y-x*slope),index=g.code).groupby(level=0).sum()
    se=np.sqrt((scores@scores)/(x@x)**2*(len(g)-1)/dof*groups/(groups-1))
    width=t.ppf(.975,groups-1)*se
    return dict(**meta,slope=slope,low=slope-width,high=slope+width)
for keys,g in panel.groupby(["actor","measure","outcome","h","future"]):
    cuts={"all":g}
    if keys[2] in ["primary_completion","lower_ger","upper_ger","tertiary_ger"]:
        cuts.update(below20=g[g.baseline<20],from20to50=g[g.baseline.between(20,50,inclusive="left")],atleast50=g[g.baseline>=50])
    if keys[0]=="family":
        cuts["high_and_rising_participation"]=g[g.high_rising.eq(True)]
        lo,hi=g.x.quantile([.01,.99])
        cuts["exclude_outer_percentiles"]=g[g.x.between(lo,hi)]
        cuts["calendar_disjoint"]=g[g.year.mod(2*keys[3]).eq(0)]
    for phase,sub in cuts.items():
        for fe in [False,True]:
            est.append(dict(zip(["actor","measure","outcome","h","future"],keys),phase=phase,country_fe=fe,**fit(sub,fe)))
pd.DataFrame(est).to_csv(out/"modern_estimates.csv",index=False,float_format="%.7g")
f=panel[panel.actor.eq("family") & panel.x.ne(0)].copy()
f["gap_fell"]=f.x.lt(0)
f["expanded"]=f.y.gt(0)
f.groupby(["outcome","h","gap_fell"]).agg(systems=("code","nunique"),windows=("code","size"),median_next_change=("y","median"),share_expanding=("expanded","mean")).to_csv(out/"family_wages.csv",float_format="%.5g")
