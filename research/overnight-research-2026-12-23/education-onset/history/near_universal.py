"""Ten-year net enrolment threshold forecasts from modern UNESCO rates."""
from pathlib import Path
import hashlib
import pandas as pd
import numpy as np
from history import root, series
from stages import fit


def main():
    local = root.parent.parent
    education = local / "historical/expanded_matrix/education/extract"
    files = {"primary":local/"education-sequence/primary_net.csv",
             "lower": next((education/"lower_secondary_net_enrolment").glob("*.csv")),
             "upper": next((education/"upper_secondary_net_enrolment").glob("*.csv"))}
    output = []
    for level, path in files.items():
        values = pd.read_csv(path).dropna(subset=["Code","Girls"])
        rows = []
        for code, group in values.groupby("Code"):
            g = dict(zip(group.Year,group.Girls))
            for t in range(1975,2016):
                if not all(y in g for y in (t-5,t,t+10)) or not 50<=g[t]<90:
                    continue
                row = dict(code=code,year=t,base=g[t],trend=g[t]-g[t-5],
                           gain=float(g[t+10]>=90),held=int(hashlib.sha256(code.encode()).hexdigest()[:8],16)%5==0)
                for k, data in series.items():
                    s = data.get(code,{})
                    if t in s and t-5 in s and s[t]>0 and s[t-5]>0:
                        row[k] = np.log(s[t])
                        row[k+"_trend"] = np.log(s[t]/s[t-5])
                rows.append(row)
        panel = pd.DataFrame(rows).dropna()
        for origin in range(1990,2016):
            tr = panel[(~panel.held)&(panel.year+10<=origin)]
            te = panel[panel.held&(panel.year==origin)].copy()
            if len(tr)<30 or tr.gain.sum()<5 or not len(te):
                continue
            for key in ("history","income","fertility","mortality","all"):
                metrics = [] if key=="history" else list(series) if key=="all" else [key]
                cols = ["base","trend"] + [k+s for k in metrics for s in ("","_trend")]
                pred = np.clip(fit(tr,te,cols),0,1)
                te["loss_"+key] = (pred-te.gain)**2
            te["level"] = level
            output.append(te)
    allrows = pd.concat(output)
    print(allrows.groupby("level").year.agg(["min","max"]))
    allrows.to_csv(root/"near_universal_errors.csv",index=False)
    summary=[]
    for level, group in allrows.groupby("level"):
        by=group.groupby("code").mean(numeric_only=True)
        result = dict(level=level,n=len(group),countries=len(by),successes=int(group.gain.sum()))
        for col in by.filter(like="loss_"):
            loss=by[col]
            result[col]=round(loss.mean(),4)
            gain=(by.loss_history-loss).to_numpy()
            rng=np.random.default_rng(947)
            boot=gain[rng.integers(0,len(gain),(5000,len(gain)))].mean(1)
            result[col+"_gain_lo"],result[col+"_gain_hi"]=np.quantile(boot,[.025,.975]).round(4)
        summary.append(result)
    pd.DataFrame(summary).to_csv(root/"near_universal_summary.csv",index=False)


if __name__ == "__main__":
    main()
