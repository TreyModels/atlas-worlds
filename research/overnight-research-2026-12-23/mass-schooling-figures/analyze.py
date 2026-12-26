"""Recalculate threshold comparisons and audit the economic and budget results."""
import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
HISTORY = ROOT / "comparative-transitions-dec26"
OUTCOMES = ["log_real_gdp_pc", "eci_sitc", "GC.TAX.TOTL.GD.ZS", "SL.EMP.WORK.ZS"]
LEVELS = ["CR.MOD.1", "CR.MOD.2", "CR.MOD.3", "GER.5T8"]


def matched_cases(raw, sex):
    expected = "892573a50e9b435bef212e61208a481fe2dc4f4f32b8e46e58726f4eab258b58"
    if hashlib.sha256(raw.read_bytes()).hexdigest() != expected:
        raise ValueError("Historical release differs from the version used in the manuscript.")
    hist = pd.read_stata(raw, convert_categoricals=False).query('sex == @sex')
    membership = pd.read_csv(ROOT / "global-history-dec26/historical_membership.csv")
    hist = hist.merge(membership, on="country", validate="many_to_one")
    assert hist.code.nunique() == 111
    regions = membership.set_index("code").region
    events = pd.read_csv(HISTORY / "historical_country_transitions.csv").query(
        'sex == @sex and status == "bounded" and threshold == 50')
    records = []
    for level, preceding in [("sec", "pri"), ("ter", "sec")]:
        current = hist.pivot(index="year", columns="code", values=level)
        previous = hist.pivot(index="year", columns="code", values=preceding)
        for case in events.loc[events.level.eq(level)].itertuples():
            t, code = int(case.last_below), case.code
            years = [t-5, t, t+5, t+10]
            if not set(years).issubset(current.index) or current.loc[:t, code].max() >= 50:
                continue
            at_risk = current.loc[:t].max().lt(50) & current.loc[years].notna().all()
            comparison = at_risk & current.loc[[t+5, t+10]].min().lt(50)
            initial = current.loc[t] - current.loc[t, code]
            trend = current.loc[t] - current.loc[t-5]
            trend = trend - trend[code]
            for cap in [3, 5, 10]:
                eligible = comparison & initial.abs().le(cap) & trend.abs().le(cap)
                for group in ["global", "same region"]:
                    keep = eligible if group == "global" else eligible & regions.eq(regions[code])
                    distance = (initial**2 + trend**2)[keep].sort_index().sort_values(kind="stable")
                    if distance.empty:
                        continue
                    diffs = previous.loc[t, code] - previous.loc[t, distance.index]
                    assert diffs.notna().all() and code not in distance.index
                    records.append(dict(level=level, case=code, year=t, cap=cap,
                                        comparison=group, eligible=len(diffs), nearest_code=distance.index[0],
                                        nearest=diffs.iloc[0], all_mean=diffs.mean()))
    return pd.DataFrame(records)


def threshold_matches(raw):
    pairs = matched_cases(raw, "F")
    original = pd.read_csv(HISTORY / "matched_historical_cases.csv").query(
        'cut == 50 and level in ["sec", "ter"] and control == control')
    replay = pairs.query('cap == 5 and comparison == "global"').merge(
        original, on=["case", "year", "level"], how="outer", validate="one_to_one")
    assert len(replay) == 78 and (replay.control == replay.nearest_code).all()
    assert np.allclose(replay.nearest, replay.case_previous_level - replay.control_previous_level)
    pairs.to_csv(OUT / "threshold_cases.csv", index=False, float_format="%.6f")
    stats = pairs.groupby(["level", "comparison", "cap"]).agg(
        cases=("case", "size"), distinct_nearest=("nearest_code", "nunique"),
        nearest_median=("nearest", "median"), all_median=("all_mean", "median"),
        positive=("nearest", lambda x: (x > 0).sum()), tied=("nearest", lambda x: (x == 0).sum()),
        negative=("nearest", lambda x: (x < 0).sum())).reset_index()
    stats.to_csv(OUT / "threshold_summary.csv", index=False, float_format="%.4f")


def other_comparisons():
    full = pd.read_csv(ROOT / "global-goals-dec26/economic_directions.csv")
    econ = full[full.period.isin(["annual_origins_10y_followup", "5y_origins_10y_followup"])
                & full.economy.isin(OUTCOMES) & full.school.isin(LEVELS)
                & full.controls.eq("country_year")].copy()
    assert len(econ) == 64 and econ.r.notna().all()
    econ["includes_zero"] = econ.low.le(0) & econ.high.ge(0)
    econ["within_tenth"] = econ.low.gt(-.1) & econ.high.lt(.1)
    econ.to_csv(OUT / "economic_intervals.csv", index=False)
    pairs = pd.read_csv(ROOT / "spending-growth-dec26/pairs.csv").query('variant == "main"')
    records = []
    for stage, sample in pairs.groupby("stage"):
        for code in sorted(set(sample.higher) | set(sample.comparison)):
            rem = sample[~(sample.higher.eq(code) | sample.comparison.eq(code))]
            records.append(dict(stage=stage, omitted=code, pairs_left=len(rem),
                                median_growth_diff=rem.diff_later10.median()))
    pd.DataFrame(records).to_csv(OUT / "budget_influence.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical-data", type=Path, default=Path.home() /
                        "overnight-research-local/education-onset/history/LeeLee_v1.dta")
    threshold_matches(parser.parse_args().historical_data)
    other_comparisons()
