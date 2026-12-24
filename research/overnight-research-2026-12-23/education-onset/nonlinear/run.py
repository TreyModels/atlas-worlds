"""Country-disjoint rolling forecasts of growth over ten years."""
from pathlib import Path
import hashlib
import sys
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/"history"))
from history import codes, series, inputs
from stages import fit


def school(source):
    if source == "history":
        data = pd.read_stata(inputs["education"],convert_categoricals=False)
        data["code"] = data.country.map(codes)
        panel = data.pivot(index=["code","year"],columns="sex",values=["pri","sec","ter"])
        return panel.rename(columns={"F":"Girls","M":"Boys"}).sort_index()
    local = root.parent.parent
    edu = local / "historical/expanded_matrix/education/extract"
    files = {"pri": local/"education-sequence/primary_net.csv",
             "sec": next((edu/"lower_secondary_net_enrolment").glob("*.csv")),
             "ter": next((edu/"tertiary_gross_enrolment").glob("*.csv"))}
    return pd.concat({k:pd.read_csv(v).dropna(subset=["Code"]).set_index(["Code","Year"])[["Girls","Boys"]]
                      for k,v in files.items()},axis=1).sort_index()


def get_rows(source):
    panel = school(source)
    dem = pd.read_csv(root.parent.parent/"historical/expanded_matrix/panel_snapshot.csv")
    dem = dem[dem.indicator=="age_0_14_pct"]
    children = dict(zip(zip(dem.iso3,dem.year),dem.value))
    rows = []
    for level in ("pri","sec","ter"):
        for (code,t), values in panel.iterrows():
            if t<1965 or (source=="history" and t%5) or t>2015:
                continue
            try:
                base = values[level,"Girls"]
                prior = panel.loc[(code,t-5),(level,"Girls")]
                future = panel.loc[(code,t+10),(level,"Girls")]
                row = dict(code=code,year=int(t),level=level,base=base,trend=base-prior,
                           gain=future-base,gap=values[level,"Boys"]-base,
                           children=children[code,t],fold=int(hashlib.sha256(code.encode()).hexdigest()[:8],16)%5)
                for other in ("pri","sec","ter"):
                    if other != level:
                        row["other_"+other] = values[other,"Girls"]
                for key in ("fertility","mortality","income"):
                    x=series[key][code]
                    row[key] = np.log(x[t])
                    row[key+"_trend"] = np.log(x[t]/x[t-5])
                rows.append(row)
            except KeyError:
                continue
    return pd.DataFrame(rows)


def compare(source):
    panel=get_rows(source)
    for knot in (20,50,80):
        panel["knot_"+str(knot)] = np.maximum(panel.base-knot,0)
    panel["interaction"] = panel.base*panel.trend
    results = []
    folds = []
    for level in ("pri","sec","ter"):
        others = ["other_"+k for k in ("pri","sec","ter") if k!=level]
        data = panel[panel.level==level].dropna(subset=(others if source=="history" else [])+["gain","base","trend","gap","children","income","mortality","fertility"]).copy()
        linear = ["base","trend"]
        curve = linear+["knot_20","knot_50","knot_80","interaction"]
        demo = ["fertility","fertility_trend","mortality","mortality_trend","children"]
        income = ["income","income_trend"]
        models = {"linear":linear,"curve":curve,"gap":curve+["gap"],"other_levels":curve+others,
                  "demography":curve+demo,"income":curve+income,"joint":curve+["gap"]+others+demo+income}
        if source=="modern":
            del models["other_levels"]
            models["joint"] = curve+["gap"]+demo+income
        for origin in ((1980,1990,2000) if source=="history" else range(1995,2016)):
            for fold in range(5):
                train=data[(data.fold!=fold)&(data.year+10<=origin)]
                test=data[(data.fold==fold)&(data.year==origin)].copy()
                ok = len(train)>=30 and len(test)>0
                folds.append(dict(source=source,level=level,origin=origin,fold=fold,train=len(train),test=len(test),ok=ok))
                if not ok:
                    continue
                assert not set(train.code)&set(test.code)
                for key,features in models.items():
                    predicted = fit(train,test,features)
                    if source=="history" or level!="ter":
                        predicted=np.clip(predicted,-test.base,100-test.base)
                    test["err_"+key] = predicted-test.gain
                results.append(test)
    errors = pd.concat(results)
    assert np.isfinite(errors.filter(like="err_").to_numpy()).all()
    return errors,folds


def summarize(source, errors):
    losses = errors.filter(like="err_").pow(2)
    losses["code"], losses["level"] = errors.code,errors.level
    by = losses.groupby(["level","code"]).mean()
    contrasts = []
    for level, group in by.groupby(level=0):
        group=group.droplevel(0)
        for key in ("curve","gap","other_levels","demography","income","joint"):
            if "err_"+key not in group:
                continue
            ref = "linear" if key=="curve" else "curve"
            name = "err_"+key
            base = "err_"+ref
            delta = group[base]-group[name]
            contrasts.append(dict(source=source,level=level,model=key,reference=ref,countries=len(group),
                                  rmse=np.sqrt(group[name].mean()),reference_rmse=np.sqrt(group[base].mean()),
                                  mse_gain=delta.mean(),se=delta.std()/np.sqrt(len(group)),delta=delta))
    # Whole-country multiplier bootstrap uses the same country weight in every contrast.
    countries=sorted(set(errors.code))
    rng=np.random.default_rng(11781)
    weights=rng.normal(size=(10000,len(countries)))
    maxima=np.zeros(len(weights))
    for item in contrasts:
        delta=item.pop("delta")
        centered=(delta-delta.mean()).reindex(countries,fill_value=0).to_numpy()
        if item["se"]>0:
            maxima=np.maximum(maxima,np.abs(weights@centered)/(len(delta)*item["se"]))
    critical=np.quantile(maxima,.95)
    for item in contrasts:
        item["joint_lo"]=item["mse_gain"]-critical*item["se"]
        item["joint_hi"]=item["mse_gain"]+critical*item["se"]
    return contrasts


if __name__ == "__main__":
    all_folds=[]
    summary=[]
    for source in ("history","modern"):
        rows,folds = compare(source)
        rows.to_csv(root/(source+"_errors.csv"),index=False)
        all_folds.extend(folds)
        summary.extend(summarize(source,rows))
    pd.DataFrame(all_folds).to_csv(root/"folds.csv",index=False)
    result=pd.DataFrame(summary)
    result.to_csv(root/"comparison.csv",index=False)
    print(result.round(2).to_string(index=False))
