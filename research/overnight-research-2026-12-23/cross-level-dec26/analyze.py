"""Bidirectional, same-sample tests of successive changes. No interpolation."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t

out = Path(__file__).resolve().parent
p = pd.read_csv(out / "annual_panel.csv.gz").set_index(["code","year"]).sort_index()
original = set(pd.read_csv(out.parent / "pair-origins-dec26/outcome_audit.csv").code)
for name in ["primary_age","primary_final","lower_roll","lower_staff","upper_roll","tertiary_roll","grad","qualgrad","bach","admin_grad","admin_bach","oecd_grad","oecd_bach"]:
    p["log_" + name] = 100 * np.log(p[name].where(p[name] > 0))
p["log_foundations"] = 100 * np.log1p(p.foundations.where(p.foundations >= 0))
historical = pd.read_csv(out.parent / "global-history-dec26/historical_cells.csv")
hist = historical.pivot(index=["code","year"], columns="stage",values="enrolment")
named = hist.where(historical.pivot(index=["code","year"],columns="stage",values="named"))
specs = [
    ("survey_primary_staff","primary_survey_aligned","lower_density"),
    ("survey_primary_access","primary_survey_aligned","lower_ger"),
    ("survey_upper_foundings","upper_survey_aligned","log_foundations"),
    ("survey_upper_access","upper_survey_aligned","tertiary_ger"),
    ("primary_progression", "primary_aligned","progression"),
    ("intake_progression","primary_intake","progression"),
    ("age_lower", "log_primary_age","log_lower_roll"),
    ("final_lower", "log_primary_final", "log_lower_roll"),
    ("intake_lower_rate","primary_intake","lower_ger"),
    ("final_lower_staff","log_primary_final","log_lower_staff"),
    ("primary_staff","primary_aligned","lower_density"),
    ("primary_staff_unshifted","primary_completion","lower_density"),
    ("primary_access","primary_aligned","lower_ger"),
    ("upper_tertiary","log_upper_roll","log_tertiary_roll"),
    ("upper_tertiary_rate","upper_ger","tertiary_ger"),
    ("upper_staff","upper_aligned","tertiary_density"),
    ("upper_access","upper_aligned","tertiary_ger"),
    ("upper_foundings","upper_aligned","log_foundations"),
    ("upper_foundings_unshifted","upper_completion","log_foundations"),
    ("combined_graduates_bachelors","log_admin_grad","log_admin_bach"),
    ("oecd_graduates_bachelors","log_oecd_grad","log_oecd_bach"),
    ("graduates_bachelors","log_grad","log_bach"),
    ("qualified_bachelors","log_qualgrad","log_bach"),
]
results, coverage = [], []
def at(s, offset):
    f = s.copy()
    f.index = pd.MultiIndex.from_arrays([s.index.get_level_values(0),s.index.get_level_values(1)-offset],names=["code","year"])
    return f

def absorb(values, groups):
    a = values.copy()
    for _ in range(500):
        prev = a.copy()
        for g in groups:
            count = np.bincount(g)
            totals = np.column_stack([np.bincount(g, weights=c) for c in a.T])
            a -= (totals / count[:,None])[g]
        if np.abs(prev-a).max() < 1e-9:
            return a
    raise ValueError("fixed effects failed to converge")

def fit(d, target, pred, controls, fixed):
    groups = [pd.factorize(d.index.get_level_values(k))[0] for k in ["year","code"]]
    n, g = len(d), groups[1].max()+1
    a = absorb(d[[target,pred,*controls]].to_numpy(float), groups if fixed else groups[:1])
    if np.std(a[:,1]) < 1e-8:
        return {}
    y, x = a[:,0], a[:,1:]
    if np.linalg.matrix_rank(x) != x.shape[1]:
        return {}
    b = np.linalg.lstsq(x,y,rcond=None)[0]
    e = y-x@b
    bread = np.linalg.inv(x.T@x)
    scores = np.column_stack([np.bincount(groups[1],weights=c*e) for c in x.T])
    df = n - x.shape[1] - len(np.unique(groups[0])) - (g-1 if fixed else 0)
    if df < 1:
        return {}
    se = np.sqrt(max(0,(bread @ (scores.T@scores) @ bread)[0,0]*(g/(g-1))*((n-1)/df)))
    w = t.ppf(.975,g-1)*se
    return dict(slope=b[0],lo=b[0]-w,hi=b[0]+w,se=se)

def test(frame, name, x, y, h, variant, *, gap=0, sample="all", fixed=True):
    # Same exact six calendar endpoints (eight if a gap) for both directions.
    xy = frame[[x,y]].rename(columns={x:"x",y:"y"})
    d = pd.concat([at(xy,k).add_suffix(s) for k,s in [(-h,"0"),(0,"1"),(gap,"2"),(gap+h,"3")]],axis=1).dropna()
    age_controls = []
    if variant.startswith("demog"):
        age_names = ["primary_age","lower_age"] if name == "final_lower" else ["upper_age","tertiary_age"]
        for field in age_names:
            pop = 100 * np.log(p[field].where(p[field]>0))
            for suffix,change in [("prior",pop-at(pop,-h)),("next",at(pop,h)-pop)]:
                key = field + "_" + suffix
                d[key] = change
                if variant == "demog_adjusted":
                    age_controls.append(key)
        d = d.dropna()
    yrs = d.index.get_level_values("year")
    if sample == "outside34":
        d = d[~d.index.get_level_values("code").isin(original)]
    elif sample in ["asia","ssa","lac"]:
        members = set(p.loc[p[sample].eq(True)].index.get_level_values("code"))
        d = d[d.index.get_level_values("code").isin(members)]
    elif sample == "pre2011":
        d = d[yrs+h+gap <= 2010]
    elif sample == "disjoint":
        d = d[yrs % (2*h) == 0]
    if fixed:
        freq = d.groupby(level="code").size()
        d = d[d.index.get_level_values("code").isin(freq[freq>=2].index)]
    ids = sorted(d.index.get_level_values("code").unique())
    years = d.index.get_level_values("year")
    meta = dict(link=name,lower=x,higher=y,h=h,gap=gap,variant=variant,sample=sample,systems=len(ids),windows=len(d),
                first_anchor=years.min(),last_anchor=years.max())
    coverage.append({**meta,"codes":" ".join(ids)})
    if len(ids) < 8 or len(d) < 30:
        return
    for letter in ["x","y"]:
        d[letter+"pre"] = d[letter+"1"]-d[letter+"0"]
        d[letter+"post"] = d[letter+"3"]-d[letter+"2"]
    for a,b,direction in [("x","y","forward"),("y","x","reverse")]:
        controls = [b+"pre","x0","y0"] if variant != "changes_only" else []
        fit_result = fit(d,b+"post",a+"pre",[*controls,*age_controls],fixed)
        if fit_result:
            results.append({**meta,"direction":direction,**fit_result})
    if variant=="main" and sample=="all" and gap==0:
        r = fit(d,"ypre","xpre",["x0","y0"],fixed)
        if r:
            results.append({**meta,"direction":"same_window",**r})

if __name__ == "__main__":
    for name,x,y in specs:
        for h in [1,3,5]:
            test(p,name,x,y,h,"main")
            if h in [1,3]:
                test(p,name,x,y,h,"year_only",fixed=False)
                test(p,name,x,y,h,"changes_only")
                test(p,name,x,y,h,"gap",gap=1)
            if h==3:
                for sample in ["outside34","asia","ssa","lac","disjoint"]:
                    test(p,name,x,y,h,"main",sample=sample)
                if name in ["final_lower","upper_tertiary"]:
                    for variant in ["demog_same_sample","demog_adjusted"]:
                        test(p,name,x,y,h,variant)
                if "foundings" in name:
                    test(p,name,x,y,h,"main",sample="pre2011")
    for frame,label in [(hist,"historical"),(named,"named_sources")]:
        for a,b in [("pri","sec"),("sec","ter")]:
            for h in [5,10]:
                test(frame,label+"_"+a+"_"+b,a,b,h,"main")
    pd.DataFrame(results).to_csv(out/"estimates.csv",index=False,float_format="%.8g")
    pd.DataFrame(coverage).to_csv(out/"coverage.csv",index=False)
