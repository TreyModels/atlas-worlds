"""Sex-series replication, regional population adjustment, and budget sample diagnostics."""
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
import argparse
import numpy as np
import pandas as pd
from analyze import matched_cases, ROOT, OUT


def sex_series(raw):
    all_sexes = matched_cases(raw, "MF")
    all_sexes.to_csv(OUT / "all_sex_cases.csv", index=False, float_format="%.6f")
    rows = []
    events = pd.read_csv(ROOT / "comparative-transitions-dec26/historical_country_transitions.csv")
    for sex,cases in [("F", matched_cases(raw, "F")), ("MF",all_sexes)]:
        for level,g in cases.query('cap==5 and comparison=="global"').groupby("level"):
            event = events.query('sex==@sex and status=="bounded" and threshold==50 and level==@level')
            rows.append(dict(sex=sex,level=level,dateable=len(event),prior_at_least_50=event.previous_level_at_last_below.ge(50).sum(),
                             pairs=len(g),positive=g.nearest.gt(0).sum(),negative=g.nearest.lt(0).sum(),
                             tied=g.nearest.eq(0).sum(),nearest=g.nearest.median(),all_eligible=g.all_mean.median()))
    pd.DataFrame(rows).to_csv(OUT / "sex_series_summary.csv", index=False, float_format="%.4f")


def regional_models():
    source = ROOT / "cross-level-dec26/analyze.py"
    spec = spec_from_file_location("cross_level",source)
    model = module_from_spec(spec)
    spec.loader.exec_module(model)
    for region in ["all","asia","ssa","lac"]:
        for v in ["demog_same_sample","demog_adjusted"]:
            model.test(model.p,"final_lower","log_primary_final","log_lower_roll",3,v,sample=region)
    r = pd.DataFrame(model.results).query('direction=="forward"').copy()
    for col in ["slope","lo","hi"]:
        r["pct_"+col] = 100*(1.1**r[col]-1)
    archive=pd.read_csv(source.parent / "estimates.csv").query('h==3 and link=="final_lower" and direction=="forward" and variant=="main"')
    for _,row in r.query('variant=="demog_same_sample"').iterrows():
        orig=archive[archive["sample"].eq(row["sample"])].iloc[0]
        if orig.windows==row.windows:
            assert np.isclose(orig.slope,row.slope)
    r.to_csv(OUT / "regional_demography.csv",index=False,float_format="%.6f")


def budgets():
    pairs=pd.read_csv(ROOT / "spending-growth-dec26/pairs.csv").query('variant=="main"').copy()
    keys=["base","higher","comparison"]
    total=pairs.query('stage=="all"')
    overlapping=set(map(tuple,total[keys].to_numpy()))
    named={"UKR","IRN","LBN"}
    rows=[]
    for stage,frame in pairs.groupby("stage"):
        unflagged=~(frame.higher.isin(named)|frame.comparison.isin(named))
        groups=[("original",frame),("exclude_three",frame[unflagged])]
        groups.extend((str(year),part) for year,part in frame.groupby("base"))
        for label,g in groups:
            rows.append(dict(stage=stage,subset=label,pairs=len(g),same_total_pairs=sum(tuple(x) in overlapping for x in g[keys].to_numpy()),
                             positive=g.diff_later10.gt(0).sum(),median_pre=g.diff_prior5.median(),median_during=g.diff_during5.median(),
                             median_after5=g.diff_later5.median(),median_after10=g.diff_later10.median()))
    pd.DataFrame(rows).to_csv(OUT / "budget_periods.csv",index=False,float_format="%.5f")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical-data",type=Path,default=Path.home()/"overnight-research-local/education-onset/history/LeeLee_v1.dta")
    sex_series(parser.parse_args().historical_data)
    regional_models()
    budgets()
