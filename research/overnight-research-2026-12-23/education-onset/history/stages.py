"""Forecast 10-year gains with a country holdout and rolling training cutoff."""
import hashlib
import numpy as np
import pandas as pd
from history import codes, education, series, root


def fit(train, test, features):
    x = train[features].to_numpy()
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    x = np.column_stack([np.ones(len(x)),(x-mu)/sd])
    z = np.column_stack([np.ones(len(test)),(test[features].to_numpy()-mu)/sd])
    penalty = np.eye(x.shape[1])
    penalty[0,0] = 0
    return z @ np.linalg.solve(x.T@x+penalty,x.T@train.gain)


def main():
    records = []
    for level in ("pri","sec"):
        for name,g in education.groupby("country"):
            code = codes[name]
            values = dict(zip(g.year,g[level]))
            for t in range(1955,2001,5):
                row = dict(level=level,code=code,year=t,base=values[t],trend=values[t]-values[t-5],
                           gain=values[t+10]-values[t],held=int(hashlib.sha256(code.encode()).hexdigest()[:8],16)%5==0)
                for key in ("fertility","mortality","income"):
                    s = series[key].get(code,{})
                    if t in s and t-5 in s and s[t]>0 and s[t-5]>0:
                        row[key] = np.log(s[t])
                        row[key+"_trend"] = np.log(s[t]/s[t-5])
                records.append(row)
    source = pd.DataFrame(records).dropna()
    results = []
    blocks = {"history":[],"income":["income","income_trend"],
              "fertility":["fertility","fertility_trend"],"mortality":["mortality","mortality_trend"]}
    blocks["all"] = [v for block in blocks.values() for v in block]
    for level in ("pri","sec"):
        for origin in (1980,1990,2000):
            tr = source[(source.level==level)&(~source.held)&(source.year+10<=origin)]
            te = source[(source.level==level)&source.held&(source.year==origin)&(source.base<90)].copy()
            if len(tr)<30 or not len(te):
                continue
            for block,cols in blocks.items():
                pred = fit(tr,te,["base","trend"]+cols)
                te["error_"+block] = (pred-te.gain)**2
            results.append(te)
    errors = pd.concat(results)
    errors["stage"] = np.where(errors.base<50,"early","later")
    errors.to_csv(root/"stage_errors.csv",index=False)
    summary=[]
    for (level,stage),g in errors.groupby(["level","stage"]):
        by = g.groupby("code")[["error_"+key for key in blocks]].mean()
        row = dict(level=level,stage=stage,n=len(g),countries=len(by))
        for key in blocks:
            row[key] = round(np.sqrt(by["error_"+key].mean()),3)
        rng = np.random.default_rng(315)
        for key in blocks:
            diff = (by["error_history"]-by["error_"+key]).to_numpy()
            draws = diff[rng.integers(0,len(diff),(5000,len(diff)))].mean(1)
            row[key+"_gain_low"],row[key+"_gain_high"] = np.quantile(draws,[.025,.975]).round(2)
        summary.append(row)
    pd.DataFrame(summary).to_csv(root/"stage_summary.csv",index=False)


if __name__ == "__main__":
    main()
