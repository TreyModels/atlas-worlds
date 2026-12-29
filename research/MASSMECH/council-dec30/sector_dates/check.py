"""Jules. Independent descriptive audit. python3 -B check.py DATA_DIR >check.txt"""
import csv, sys, os, math, hashlib
from decimal import Decimal as D, getcontext
from pathlib import Path
from itertools import combinations, product
from collections import Counter, defaultdict
from io import BytesIO
from zipfile import ZipFile
for var in ["MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS",
            "OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"]:
    os.environ[var]="1"
import pandas as pd

if not __debug__: raise RuntimeError("Assertions required")
getcontext().prec=46
root=Path(sys.argv[1])
schoolfile=root/"long_run_panel.csv"
ggdc=root/"ggdc_10sd_2014.zip"
assert hashlib.sha256(schoolfile.read_bytes()).hexdigest()=="cd30d7ea7beb77b63de092c53f9b143065b94651f1ac95535ac70eebb3280f2d"
assert hashlib.sha256(ggdc.read_bytes()).hexdigest()=="061a076739d36d14d089ffa31178ac7894925ebf886e40746323893d702279a7"
dates=range(1975,2006,5)
variables=("EMP","VA_Q05","VA")
parts="AGR MIN MAN PU CON WRT TRA FIRE GOV OTH".split()
school={}
with schoolfile.open(newline="") as f:
    for r in csv.DictReader(f):
        year=int(r["year"])
        if year in dates and r["mean_years_schooling"]:
            key=(r["iso3"],year)
            assert key not in school
            school[key]=D(r["mean_years_schooling"])
with ZipFile(ggdc) as file:
    gg=pd.read_stata(BytesIO(file.read("10SD_jan15.dta")),convert_categoricals=False)
econ={}
for row in gg.to_dict("records"):
    if row["Year"] in dates and row["Variable"] in variables:
        code=row["Country"]
        key=("MAR" if code=="MOR" else code,row["Year"],row["Variable"])
        assert key not in econ
        econ[key]={x:D(str(row[x])) for x in parts+["SUM"] if math.isfinite(row[x])}

def issue(v):
    if "SUM" not in v or "AGR" not in v: return "absent"
    if not 0<v["AGR"]<v["SUM"]: return "nonpositive"
    if gap(v)>D("1e-8"): return "sum"
    return ""
def gap(v):
    return abs(sum(v[x] for x in parts if x in v)-v["SUM"])/v["SUM"]

kept=[]
print("Groningen labels after MOR to MAR. Exclusions by year and variable.")
countries=sorted({"MAR" if c=="MOR" else c for c in gg.Country.unique()})
for c in countries:
    failures=defaultdict(list)
    for t in dates:
        if (c,t) not in school: failures["school"].append(t)
        for variable in variables:
            reason=issue(econ.get((c,t,variable),{}))
            if reason: failures[variable+"-"+reason].append(t)
    if failures:
        print(c,*[k+"="+",".join(map(str,v)) for k,v in failures.items()])
    else: kept.append(c)
print("School series with no corresponding Groningen system",*sorted({k[0] for k in school}-set(countries)))
print("Retained",len(kept),*kept)
used={k:v for k,v in econ.items() if k[0] in kept}
print("Rows",len(used),"maximum relative sector sum error",f"{max(map(gap,used.values())):.12g}")
assert len(used)==len(kept)*len(dates)*3
print("Missing sector columns per retained row",sorted(Counter(tuple(j for j in parts if j not in v) for v in used.values()).items()))
assert len(kept)==34
for v in used.values():
    assert set(parts)-set(v) in [set(),{"GOV"},{"OTH"}]

def levels(c,t):
    stocks=[used[c,t,var] for var in variables]
    shares=[100*(1-r["AGR"]/r["SUM"]) for r in stocks]
    # Nonfarm and farm levels. Output per worker in each sector uses the same
    # EMP series. Factors of 1,000 cancel in ratios.
    n,f=zip(*[(r["SUM"]-r["AGR"],r["AGR"]) for r in stocks])
    relative=(n[1]/n[0])/(f[1]/f[0])
    valuation=(n[2]/n[1])/(f[2]/f[1])
    return shares, [n[j]/f[j] for j in range(3)], (relative,valuation)

windows={}
errors=[]
for c,t in product(kept,dates[:-2]):
    s0,h0,o0=levels(c,t)
    s1,h1,o1=levels(c,t+10)
    ds=school[c,t+10]-school[c,t]
    diff=[b-a for a,b in zip(s0,s1)]
    hit=tuple(int(x>=3) for x in diff)
    # Ratio of endpoint odds compared to terms from independent sector values.
    e,q,v=[math.log(b/a) for a,b in zip(h0,h1)]
    prod,price=[math.log(b/a) for a,b in zip(o0,o1)]
    errors.extend((abs(q-e-prod),abs(v-q-price),abs(v-e-prod-price)))
    assert all((x>0)-(x<0)==(y>0)-(y<0) for x,y in zip(diff,(e,q,v)))
    windows[c,t]=dict(ds=ds,start=s0,change=diff,hit=hit,log=(e,prod,q,price,v))
print("Exact schooling threshold using published decimals",
      [(c,t,str(school[c,t]),str(school[c,t+10])) for (c,t),r in windows.items() if r["ds"]==1])
print("Minimum absolute distances to the three-point threshold",
      *(f"{min(abs(r['change'][j]-3) for r in windows.values()):.9g}" for j in range(3)))
print("Employment, 2005-price output, current-price output order throughout. 1 means at least 3 points.")
print("Max absolute log identity errors Q=E+productivity, V=Q+valuation, V=E+both",
      *(f"{max(errors[i::3]):.4g}" for i in range(3)))
assert max(errors)<1e-12

def count(keys): return f"{len(keys)}/{len({k[0] for k in keys})}"
def calc(panel):
    print("Economic threshold and school gains. For each below and above count, show large schooling gains first.")
    for j,tag in enumerate("EQV"):
        line=[]
        for flag in (0,1):
            subset=[k for k in panel if panel[k]["hit"][j]==flag]
            line.append((sum(panel[k]["ds"]>=1 for k in subset),len(subset)))
        print(tag,*line)
    for group in (True,False):
        items={k:r for k,r in panel.items() if (r["ds"]>=1)==group}
        print("Large gain" if group else "Other",count(items))
        print("Triples",*(str(i)+":"+count([k for k,r in items.items() if r["hit"]==i])
                          for i in product((0,1),repeat=3)))
        for i,j in combinations(range(3),2):
            table=defaultdict(list)
            opposite=[]
            material=[]
            rates=defaultdict(list)
            missed=0
            for k,v in items.items():
                a,b=v["hit"][i],v["hit"][j]
                table[a,b].append(k)
                rates[k[0]].append(a!=b)
                missed+=a!=b
                x,y=v["change"][i],v["change"][j]
                if x*y<0:
                    opposite.append(k)
                    if min(abs(x),abs(y))>=1: material.append(k)
            equal=sum(sum(vals)/len(vals) for vals in rates.values())/len(rates)
            omit=[(missed-sum(vals))/(len(items)-len(vals)) for vals in rates.values()]
            def sign_table(keys):
                return tuple(sum(windows[k]["change"][i]>0 for k in keys) if p
                             else sum(windows[k]["change"][i]<0 for k in keys) for p in (True,False))
            print("EQV"[i]+"EQV"[j],*(count(table[bits]) for bits in [(0,0),(0,1),(1,0),(1,1)]),
                  count(table[1,0]+table[0,1]),count(opposite),count(material),
                  f"{missed/len(items):.6f} {equal:.6f} {min(omit):.6f} {max(omit):.6f}",
                  "signs (+−,−+)",sign_table(opposite),sign_table(material))

print("Pair columns: 00 01 10 11 different opposite opposite-at-least-one-point-each (periods/systems).")
print("Then disagreement rates pooled, equal-system, minimum and maximum after one system omitted.")
for name,subset in [("all",windows),("all starting shares <=97",{k:r for k,r in windows.items() if max(r["start"])<=97}),
                     ("alternating",{k:r for k,r in windows.items() if k[1] in (1975,1985,1995)})]:
    print("\n"+name,count(subset))
    calc(subset)

print("\nOpposite signs in at least one comparison. E=employment, Q=fixed, V=current.")
print("code t schooling initial E Q V changes E Q V then log E productivity Q valuation V")
for k,r in windows.items():
    if min(r["change"])<0<max(r["change"]):
        print(*k,r["ds"],*(f"{value:.7f}" for field in ("start","change","log") for value in r[field]))
print("Overlapping intervals give no within-decade ordering. Persons engaged are not job advertisements.")
