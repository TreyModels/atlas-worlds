"""Look for first sustained expansion and decline episodes on a five-year grid."""
from pathlib import Path
import pandas as pd
import hashlib
import json

root = Path(__file__).parent
inputs = {key:root / f"{key}.csv" for key in ("fertility","mortality")}
inputs["income"] = root.parent.parent / "historical/anchors/gdp-per-capita-maddison-project-database-2026-12-23.csv"
inputs["education"] = root / "LeeLee_v1.dta"
education = pd.read_stata(inputs["education"], convert_categoricals=False)
education = education[education.sex == "F"]
series = {}
for name in ("fertility","mortality","income"):
    frame = pd.read_csv(inputs[name]).dropna()
    series[name] = {code:dict(zip(g.Year,g.iloc[:,3])) for code,g in frame.groupby("Code")}
    if name == "fertility":
        codes = dict(zip(frame.Entity,frame.Code))
codes.update({"Congo, D.R.":"COD","Cote dIvoire":"CIV","Czech Republic":"CZE",
              "Dominican Rep.":"DOM","Hong Kong, China":"HKG","Republic of Korea":"KOR",
              "Russian Federation":"RUS","Swaziland":"SWZ","USA":"USA"})


def onset(values, metric, window, start):
    valid = {int(y):float(v) for y,v in values.items() if start<=y<=2010 and y%5==0 and pd.notna(v)}
    tested = []
    for t in sorted(valid):
        years = range(t,t+window+1,5)
        if not all(y in valid for y in years):
            continue
        z = [valid[y] for y in years]
        delta = z[-1]-z[0]
        if metric in ("pri","sec","ter"):
            good = delta >= 10 and all(x<y for x,y in zip(z,z[1:]))
        elif metric=="fertility":
            good = delta <= -.5 and all(x>y for x,y in zip(z,z[1:]))
        elif metric=="mortality":
            good = z[-1] <= .8*z[0] and all(x>y for x,y in zip(z,z[1:]))
        else:
            good = z[-1] >= 1.25*z[0] and all(x<y for x,y in zip(z,z[1:]))
        tested.append(t)
        if good:
            status = "left" if t == tested[0] else "gap" if t-5 not in tested else "dated"
            return status,t,z[0],z[-1]
    return ("none" if tested else "insufficient"),None,None,None


def main():
    results = []
    for country,g in education.groupby("country"):
        code = codes[country]
        values = {name:dict(zip(g.year,g[name])) for name in ("pri","sec","ter")}
        values.update({k:d.get(code,{}) for k,d in series.items()})
        for start in (1820,1950):
            for window in (10,15,20):
                row = {"country":country,"code":code,"start":start,"window":window}
                for key,vs in values.items():
                    state,t,a,b = onset(vs,key,window,start)
                    row.update({key+"_status":state,key+"_year":t,key+"_initial":a,key+"_final":b})
                results.append(row)
    out = pd.DataFrame(results)
    out.to_csv(root/"episodes.csv",index=False)
    summary=[]
    for (start,window),group in out.groupby(["start","window"]):
        for edu in ("pri","sec","ter"):
            for other in ("fertility","mortality","income"):
                pairs = group[(group[edu+"_status"]=="dated") & (group[other+"_status"]=="dated")]
                diff = pairs[edu+"_year"]-pairs[other+"_year"]
                summary.append([start,window,edu,other,len(pairs),sum(diff<0),sum(diff==0),sum(diff>0)])
    pd.DataFrame(summary,columns=["start","window","school","other","n","school_first","same","other_first"]).to_csv(root/"summary.csv",index=False)
    (root/"hashes.json").write_text(json.dumps({k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in inputs.items()},indent=2)+"\n")


if __name__ == "__main__":
    main()
