"""Build annual, aggregate national panels from the archived releases."""
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
raw = Path(sys.argv[1])
cache = raw / "cross-level-dec26"
op = raw / "astra-inputs/OPRI-202602.zip"
sd = raw / "comparative-transitions-dec26/sdg202611.zip"
op_ids = {"SAP.1.GLAST": "primary_age", "SAP.2": "lower_age", "SAP.3": "upper_age",
          "SAP.5T8": "tertiary_age", "20064": "lower_roll", "20164": "lower_staff",
          "20070": "upper_roll", "25053": "tertiary_roll", "25003": "tertiary_staff",
          "GER.2": "lower_ger", "GER.3": "upper_ger"}
sd_ids = {"AIR.1.GLAST": "primary_intake", "CR.MOD.1": "primary_completion",
          "CR.MOD.3": "upper_completion", "CR.1": "primary_survey", "CR.3": "upper_survey",
          "GER.5T8": "tertiary_ger"}
series = []
for path, prefix, fields in [(op, "OPRI", op_ids), (sd, "SDG", sd_ids)]:
    with ZipFile(path) as z:
        chunks = pd.read_csv(z.open(prefix + "_DATA_NATIONAL.csv"), chunksize=300000,
                             usecols=["COUNTRY_ID","YEAR","INDICATOR_ID","VALUE"], dtype={"INDICATOR_ID": str})
        data = pd.concat(c[c.INDICATOR_ID.isin(fields)] for c in chunks)
    data["name"] = data.INDICATOR_ID.map(fields)
    series.append(data.pivot(index=["COUNTRY_ID","YEAR"], columns="name", values="VALUE"))
p = pd.concat(series, axis=1)
p.index.names = ["code","year"]
p = p.reset_index().query("1970 <= year <= 2024").set_index(["code","year"]).sort_index()
p["primary_final"] = p.primary_age * p.primary_intake / 100
for level in ["lower", "tertiary"]:
    p[level + "_density"] = p[level + "_staff"] * 100 / p[level + "_age"]
for level in ["primary","upper"]:
    for measure,suffix in [("completion","aligned"),("survey","survey_aligned")]:
        tmp = p[level + "_" + measure].dropna().reset_index()
        tmp["year"] -= 4
        p[level + "_" + suffix] = tmp.set_index(["code","year"]).iloc[:,0]
vfile = cache / "universities.csv"
v = pd.read_csv(vfile).rename(columns={"country_text_id":"code", "v2canuni":"foundations"})
assert not v.duplicated(["code","year"]).any()
# The archive divides Palestine into West Bank and Gaza, whereas UIS reports the whole territory.
v = v[~v.code.isin(["PSE","PSG"])]
p["foundations"] = v.set_index(["code","year"]).foundations
# Eurostat uses EU-specific EL and UK. Exclude multinational aggregates.
geo = dict(item.split(":") for item in """
GE:GEO AL:ALB AT:AUT BA:BIH BE:BEL BG:BGR CH:CHE CY:CYP CZ:CZE DE:DEU DK:DNK EE:EST EL:GRC
ES:ESP FI:FIN FR:FRA HR:HRV HU:HUN IE:IRL IS:ISL IT:ITA LI:LIE LT:LTU LU:LUX LV:LVA
ME:MNE MK:MKD MT:MLT NL:NLD NO:NOR PL:POL PT:PRT RO:ROU RS:SRB SE:SWE SI:SVN
SK:SVK TR:TUR UK:GBR XK:XKX""".split())
flows = []
for file in sorted(cache.glob("educ_uoe_*.json")):
    for doc in json.loads(file.read_bytes())["series"]["docs"]:
        g = doc["dimensions"]["geo"]
        if len(g) != 2:
            continue
        measure = {"ED3":"grad", "ED344_354":"qualgrad", "ED6":"bach"}[doc["dimensions"]["isced11"]]
        for year,value in zip(doc["period"], doc["value"]):
            flows.append((geo[g], int(year), measure, pd.to_numeric(value,errors="coerce")))
flow = pd.DataFrame(flows, columns=["code","year","measure","value"]).pivot(index=["code","year"],columns="measure",values="value")
p = p.join(flow, how="outer").sort_index()
# OECD graduates have no all-age total in this flow. Require every disjoint
# bin, including age unknown. Missing bins are never set to zero.
bins = {"Y_LT10","Y50T54","Y55T59","Y60T64","Y_GE65","_U"} | {f"Y{i}" for i in range(10,50)}
for field in ["oecd_grad","oecd_bach"]:
    o = pd.read_csv(cache / (field + ".csv")).rename(columns={"REF_AREA":"code","TIME_PERIOD":"year"})
    assert o.UNIT_MULT.eq(0).all()
    by_age = o.pivot(index=["code","year"],columns="AGE",values="OBS_VALUE")
    assert set(by_age.columns)-{"_T"} == bins
    total = by_age[sorted(bins)].sum(axis=1,min_count=len(bins))
    if "_T" in by_age:
        total = by_age["_T"].combine_first(total)
    p[field] = total
flags = []
for c,g in p.groupby(level="code"):
    eu = g[["grad","bach"]].dropna().shape[0]
    oc = g[["oecd_grad","oecd_bach"]].dropna().shape[0]
    if max(eu,oc) == 0:
        continue
    source = "Eurostat" if eu>=oc else "OECD"
    for field in ["grad","bach"]:
        p.loc[g.index,"admin_"+field] = g[field if source=="Eurostat" else "oecd_"+field]
    flags.append({"code":c,"eurostat_paired_years":eu,"oecd_paired_years":oc,"source":source})
pd.DataFrame(flags).to_csv(out / "administrative_sources.csv",index=False)
with ZipFile(sd) as z:
    regions = pd.read_csv(z.open("SDG_REGION.csv"))
asia = regions[regions.REGION_ID.isin(["SDG: Eastern Asia", "SDG: South-Eastern Asia", "SDG: Central Asia", "SDG: Southern Asia","SDG: Western Asia"])]
for tag,region in [("ssa","SDG: Sub-Saharan Africa"),("lac","SDG: Latin America and the Caribbean")]:
    members = set(regions.loc[regions.REGION_ID.eq(region),"COUNTRY_ID"])
    assert len(members)>20
    p[tag] = p.index.get_level_values("code").isin(members)
wfile = cache / "wdi_progression.json"
w = pd.DataFrame(json.loads(wfile.read_bytes())[1]).rename(columns={"countryiso3code":"code","date":"year"})
w["year"] = w.year.astype(int)
w = w[w.code.isin(p.index.get_level_values("code"))]
assert not w.duplicated(["code","year"]).any()
p["progression"] = w.set_index(["code","year"]).value
p["asia"] = p.index.get_level_values("code").isin(asia.COUNTRY_ID)
p.replace([np.inf, -np.inf], np.nan).to_csv(out / "annual_panel.csv.gz",compression={"method":"gzip","mtime":0},float_format="%.9g")
inputs = [op, sd, wfile, *sorted(cache.glob("oecd_*.csv")), cache/"vdem.RData", vfile, *sorted(cache.glob("educ_uoe_*.json"))]
(out/"inputs.json").write_text(json.dumps({str(f.relative_to(raw)):hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs},indent=2)+"\n")
