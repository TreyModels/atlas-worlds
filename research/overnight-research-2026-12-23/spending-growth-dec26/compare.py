"""Select pairs without using subsequent income. Report balance and growth separately."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

out = Path(__file__).resolve().parent
p = pd.read_csv(out/"panel.csv.gz").set_index(["code","year"])
stages = ["all","primary","secondary","tertiary"]
def block(country, series, begin, end):
    v = country[series].reindex(range(begin,end+1)).dropna()
    return v.mean() if len(v)>=2 else np.nan

def growth(country, begin, end):
    a,b = country.income.reindex([begin,end])
    return 100*((b/a)**(1/(end-begin))-1) if a>0 and b>0 else np.nan

rows = []
for code, frame in p.groupby(level=0):
    c = frame.droplevel(0)
    for base in (1994,1999,2004,2009):
        row = dict(code=code,base=base,income=c.income.get(base),prior5=growth(c,base-5,base),
                   earlier5=growth(c,base-10,base-5),during5=growth(c,base,base+5),
                   later5=growth(c,base+5,base+10),later10=growth(c,base+5,base+15),
                   cumulative15=growth(c,base,base+15),lower_ger=block(c,"lower_ger",base-2,base))
        for field in [*stages,"budget_gdp"]:
            row[field+"_before"] = block(c,field,base-2,base)
            row[field+"_after"] = block(c,field,base+3,base+5)
        rows.append(row)
episodes = pd.DataFrame(rows)
def pairing(high, low, stage, tight):
    # Baseline income and spending both use log distances; growth and GER use points.
    fields = ["income","prior5","lower_ger",stage+"_before"]
    cap = [np.log(1.5),2.,12.,np.log(1.5)]
    if tight:
        cap = [np.log(1.3),1.,8.,np.log(1.3)]
    def vector(frame):
        a = frame[fields].to_numpy(float).copy()
        a[:,[0,3]] = np.log(a[:,[0,3]])
        return a
    d = np.abs(vector(high)[:,None,:]-vector(low)[None,:,:])/cap
    ok = np.max(d,axis=2)<=1
    distance = np.sqrt((d*d).sum(axis=2))
    # An unmatched row costs more than every feasible edge in the assignment combined.
    penalty = 3*(len(high)+1)
    cost = np.column_stack([np.where(ok,distance,penalty*2),np.full((len(high),len(high)),penalty)])
    ii,jj = linear_sum_assignment(cost)
    return [(high.iloc[i],low.iloc[j],distance[i,j]) for i,j in zip(ii,jj) if j<len(low)]
pairs, support = [], []
for stage in stages:
    for variant in ["main","tight","priority"] if stage=="all" else ["main"]:
        for base, g in episodes.groupby("base"):
            e = g.dropna(subset=["income","prior5","lower_ger",stage+"_before",stage+"_after"]).copy()
            e = e[(e.income>0)&(e[stage+"_before"]>0)&(e[stage+"_after"]>0)]
            e["spending_growth"] = 100*(e[stage+"_after"]/e[stage+"_before"]-1)
            high,low = e[e.spending_growth>=25],e[e.spending_growth<=5]
            if variant=="priority":
                shift=e.budget_gdp_after-e.budget_gdp_before
                high=high.loc[shift.reindex(high.index)>=0.5]
                low=low.loc[shift.reindex(low.index)<=0.1]
            matched = pairing(high,low,stage,variant=="tight") if len(low) and len(high) else []
            support.append(dict(stage=stage,variant=variant,base=base,observed=len(e),high=len(high),low=len(low),pairs=len(matched)))
            for a,b,d in matched:
                row = dict(stage=stage,variant=variant,base=base,higher=a.code,comparison=b.code,distance=d)
                for field in ["income","lower_ger","prior5","earlier5","spending_growth",stage+"_before","during5","later5","later10","cumulative15"]:
                    row["high_"+field],row["low_"+field] = a[field], b[field]
                    row["diff_"+field] = a[field]-b[field]
                pairs.append(row)
pd.DataFrame(support).to_csv(out/"support.csv",index=False)
matches=pd.DataFrame(pairs)
matches.to_csv(out/"pairs.csv",index=False,float_format="%.6f")
stats=[]
for (stage,variant),m in matches.groupby(["stage","variant"]):
    for unique in [False,True]:
        selected=[]
        used=set()
        for i,r in m.sort_values(["distance","base","higher","comparison"]).iterrows():
            if unique and (r.higher in used or r.comparison in used):
                continue
            selected.append(i)
            used.update([r.higher,r.comparison])
        sample=m.loc[selected]
        for key in ["earlier5","prior5","during5","later5","later10","cumulative15","spending_growth"]:
            d=sample["diff_"+key].dropna()
            stats.append(dict(stage=stage,variant=variant,country_disjoint=unique,measure=key,pairs=len(d),
                              positive=int((d>0).sum()),mean=d.mean(),median=d.median(),minimum=d.min(),maximum=d.max()))
pd.DataFrame(stats).to_csv(out/"summary.csv",index=False,float_format="%.6f")
