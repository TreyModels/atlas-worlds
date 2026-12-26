"""Run with the overnight-research-local directory as the sole argument."""

from pathlib import Path
from zipfile import ZipFile
import sys
import re

import numpy as np
import pandas as pd
from scipy.optimize import brentq

out = Path(__file__).resolve().parent
raw = Path(sys.argv[1])
pairs = pd.read_csv(out.parent / "global-history-dec26/wealth_pairs.csv")
base = pairs[pairs["sample"].eq("all")]
stage_names = ["primary", "upper_secondary"]
# Within wave: (upper Q5 - upper Q1) - (primary Q5 - primary Q1).
sign = np.array([1, -1, -1, 1])  # primary Q1,Q5 then upper Q1,Q5
weights = np.r_[-sign, sign]
regions = pd.read_csv(
    out.parent / "upper-secondary-mechanisms-dec26/stage_comparison.csv"
)
region = regions.drop_duplicates("code").set_index("code").region


def save(rows, name):
    pd.DataFrame(rows).to_csv(out / (name + ".csv"), index=False, float_format="%.5f")


# Annual reported structure. A missing component leaves a derived boundary unknown.
ids = {
    "299905": "entry_p",
    "299932": "dur_p",
    "999975": "entry_l",
    "999976": "dur_l",
    "999977": "entry_u",
    "999978": "dur_u",
}
with ZipFile(raw / "astra-inputs/OPRI-202602.zip") as z:
    chunks = pd.read_csv(
        z.open("OPRI_DATA_NATIONAL.csv"),
        dtype={"INDICATOR_ID": str},
        usecols=["COUNTRY_ID", "YEAR", "VALUE", "INDICATOR_ID"],
        chunksize=250000,
    )
    admin = pd.concat(c[c.INDICATOR_ID.isin(ids)] for c in chunks)
admin["indicator"] = admin.INDICATOR_ID.map(ids)
structure = admin.pivot(
    index=["COUNTRY_ID", "YEAR"], columns="indicator", values="VALUE"
)
structure["p_grade"] = structure.dur_p
structure["u_grade"] = structure.dur_p + structure.dur_l + structure.dur_u
structure["p_age"] = structure.entry_p + structure.dur_p - 1
structure["u_age"] = structure.entry_u + structure.dur_u - 1


def status(history):
    if history.nunique().gt(1).any():
        return "changed"
    return "unknown" if history.isna().any().any() else "stable"


def history_text(series):
    transitions = series.fillna(-1)
    changes = transitions[transitions.ne(transitions.shift())]
    return "|".join(
        f"{year}={int(x) if x >= 0 else '?'}" for year, x in changes.items()
    )


# WIDE comparator requires both wealth groups, both stages and cell counts for a named survey.
cols = ["comp_prim_v2_m", "comp_upsec_v2_m", "comp_prim_v2_no", "comp_upsec_v2_no"]
wide = pd.read_csv(
    raw / "upper-secondary-mechanisms-dec26/wide_apr2026.csv",
    encoding="latin1",
    usecols=["iso_code", "year", "survey", "category", "wealth"] + cols,
    low_memory=False,
)
wide = wide[wide.category.eq("Wealth") & wide.wealth.isin(["Quintile 1", "Quintile 5"])]
wide = wide.dropna(subset=cols).drop_duplicates()
candidates = {}
for (code, year, survey), g in wide.groupby(["iso_code", "year", "survey"]):
    g = g.set_index("wealth").sort_index()
    if len(g) != 2 or not g.index.is_unique:
        continue
    rates = g[cols[:2]].to_numpy().T.ravel()
    counts = g[cols[2:]].to_numpy().T.ravel()
    if np.all(counts > 0):
        candidates.setdefault((code, year), []).append((survey, rates, counts))

rng = np.random.default_rng(20261226)
rows, wave_rows, cell_inputs, wide_inputs = [], [], {}, {}
for code, g in base.groupby("code"):
    g = g.set_index("stage").loc[stage_names]
    a = g.iloc[0]
    years = np.arange(a.start - 5, a.end + 1)
    h = structure.reindex(pd.MultiIndex.from_product([[code], years])).droplevel(0)
    grade_cols, age_cols = ["p_grade", "u_grade"], ["p_age", "u_age"]
    grades = status(h[grade_cols])
    joint = status(h[grade_cols + age_cols])
    target = h.loc[
        (h.index <= a.start - 3) | ((h.index >= a.end - 5) & (h.index <= a.end - 3))
    ]
    values, matches = [], []
    for when in ["start", "end"]:
        year = int(a[when])
        v = g[[f"poor_{when}", f"rich_{when}"]].to_numpy().ravel()
        values.extend(v)
        source = a[f"source_{when}"]
        family = a[f"family_{when}"]
        # Permit +/-1 release year only when all four published rates agree and wave family agrees.
        opts = []
        for offset in [0, -1, 1]:
            for survey, p, n in candidates.get((code, year + offset), []):
                named = bool(
                    re.search(
                        r"(?<![A-Z0-9])" + re.escape(survey.upper()) + r"(?![A-Z0-9])",
                        str(source).upper(),
                    )
                )
                if named:
                    opts.append(
                        (
                            np.max(abs(p * 100 - v)),
                            abs(offset),
                            year + offset,
                            survey,
                            p,
                            n,
                        )
                    )
        opts.sort(key=lambda x: x[:4])
        chosen = opts[0] if opts else None
        valid = (
            chosen is not None
            and chosen[0] <= 0.051
            and bool(a[f"uniform_notes_{when}"])
        )
        matches.append(chosen if valid else None)
        wave_rows.append(
            dict(
                code=code,
                endpoint=when,
                uis_year=year,
                uis_source=source,
                wide_year=chosen[2] if chosen else None,
                survey=chosen[3] if chosen else None,
                max_abs_difference_pp=chosen[0] if chosen else None,
                matched=valid,
                **{
                    k: n
                    for k, n in zip(
                        ["n_p_q1", "n_p_q5", "n_u_q1", "n_u_q5"],
                        chosen[5] if chosen else [None] * 4,
                    )
                },
            )
        )
    v = np.array(values)
    cell_inputs[code] = v
    if all(m is not None for m in matches):
        wide_inputs[code] = np.concatenate([m[5] for m in matches])
    rows.append(
        dict(
            code=code,
            region=region.get(code, "Other systems"),
            start=a.start,
            end=a.end,
            contrast=v @ weights,
            primary_change=g.loc["primary", "gap_change"],
            upper_change=g.loc["upper_secondary", "gap_change"],
            grade_status=grades,
            grade_age_status=joint,
            cohort_grade_status=status(target[grade_cols]),
            whole_interval_complete=h[grade_cols].notna().all().all(),
            matched_counts=code in wide_inputs,
            **{k + "_history": history_text(h[k]) for k in grade_cols + age_cols},
        )
    )
ledger = pd.DataFrame(rows).set_index("code")
save(ledger.reset_index(), "systems")
save(wave_rows, "survey_matches")
assert len(ledger) == 79 and np.isclose(ledger.contrast.median(), 8.826, atol=0.001)
groups = {
    "all": ledger,
    "grade_stable": ledger[ledger.grade_status.eq("stable")],
    "grade_changed": ledger[ledger.grade_status.eq("changed")],
    "grade_unknown": ledger[ledger.grade_status.eq("unknown")],
    "grade_and_age_stable": ledger[ledger.grade_age_status.eq("stable")],
    "cohort_window_grade_stable": ledger[ledger.cohort_grade_status.eq("stable")],
}
for r, g in ledger.groupby("region"):
    if r != "Other systems":
        groups[r] = g
        groups[r + " grade stable"] = g[g.grade_status.eq("stable")]
summary = []
bounds = []
sim = []
details = []
for name, g in groups.items():
    if g.empty:
        continue
    x = np.array([cell_inputs[c] for c in g.index])
    for metric, coeff, point in [
        ("upper_minus_primary", weights, g.contrast),
        ("upper_only", np.array([0, 0, 1, -1, 0, 0, -1, 1]), g.upper_change),
        ("primary_only", np.array([1, -1, 0, 0, -1, 1, 0, 0]), g.primary_change),
    ]:
        summary.append(
            dict(
                group=name,
                metric=metric,
                n=len(g),
                positive=(point > 0).sum(),
                median_pp=point.median(),
                mean_pp=point.mean(),
            )
        )

        def envelope(eps):
            low = np.clip(x - eps * coeff, 0, 100) @ coeff
            high = np.clip(x + eps * coeff, 0, 100) @ coeff
            return low, high

        if point.median() > 0:
            tipping = brentq(lambda e: np.median(envelope(e)[0]), 0, 100)
        elif point.median() < 0:
            tipping = brentq(lambda e: np.median(envelope(e)[1]), 0, 100)
        else:
            tipping = 0
        for eps in [0.5, 1, 2, 3, 5]:
            lo, hi = envelope(eps)
            bounds.append(
                dict(
                    group=name,
                    metric=metric,
                    n=len(g),
                    max_cell_error_pp=eps,
                    median_low=np.median(lo),
                    median_high=np.median(hi),
                    guaranteed_positive=(lo > 0).sum(),
                    guaranteed_negative=(hi < 0).sum(),
                    tipping_cell_error_pp=tipping,
                )
            )
        sub = g[g.matched_counts]
        if sub.empty:
            continue
        p = np.array([cell_inputs[c] for c in sub.index]) / 100
        n = np.array([wide_inputs[c] for c in sub.index])
        for deff in [1, 2, 4]:
            # Continuity adjustment keeps observed 0%/100% cells from having zero uncertainty.
            neff = n / deff
            adjusted = (p * neff + 0.5) / (neff + 1)
            se = 100 * np.sqrt(adjusted * (1 - adjusted) / neff)
            for covariance in ["independent_cells", "max_within_wave"]:
                terms = se * abs(coeff)
                variance = (
                    (terms**2).sum(axis=1)
                    if covariance == "independent_cells"
                    else (terms.reshape(-1, 2, 4).sum(axis=2) ** 2).sum(axis=1)
                )
                point_est = p @ coeff * 100
                sd = np.sqrt(variance)
                draws = rng.normal(point_est, sd, (20000, len(sub)))
                center = np.median(draws, axis=1)
                sim.append(
                    dict(
                        group=name,
                        metric=metric,
                        n=len(sub),
                        assumed_design_effect=deff,
                        covariance=covariance,
                        matched_median=np.median(point_est),
                        simulated_median_p025=np.quantile(center, 0.025),
                        simulated_median_p975=np.quantile(center, 0.975),
                        positive_95_intervals=(point_est - 1.96 * sd > 0).sum(),
                        negative_95_intervals=(point_est + 1.96 * sd < 0).sum(),
                    )
                )
                if name == "all":
                    for c, est, s in zip(sub.index, point_est, sd):
                        details.append(
                            dict(
                                code=c,
                                metric=metric,
                                assumed_design_effect=deff,
                                covariance=covariance,
                                estimate_pp=est,
                                scenario_se=s,
                            )
                        )
save(summary, "grade_summary")
save(bounds, "error_bounds")
save(sim, "survey_sensitivity")
save(details, "system_sensitivity")

# Cross the grade screen with the earlier survey-date sensitivity; years can
# change when a pre-2020 survey is selected, so recompute each country's status.
dates = pd.read_csv(out.parent / "upper-secondary-mechanisms-dec26/endpoint_pairs.csv")
dates = dates.pivot(
    index=["code", "region", "last", "start", "end"], columns="stage", values="change"
).reset_index()
dates["upper_minus_primary"] = dates.upper_secondary - dates.primary
flags = []
for a in dates.itertuples():
    idx = pd.MultiIndex.from_product([[a.code], range(a.start - 5, a.end + 1)])
    flags.append(status(structure.reindex(idx)[["p_grade", "u_grade"]]))
dates["grade_status"] = flags
endpoint_rows = []
for last, cohort in dates.groupby("last"):
    for r, g in [("All systems", cohort), *cohort.groupby("region")]:
        for filt, part in [("all", g), ("stable", g[g.grade_status.eq("stable")])]:
            for col in ["upper_secondary", "upper_minus_primary"]:
                endpoint_rows.append(
                    dict(
                        last=last,
                        region=r,
                        grade_filter=filt,
                        n=len(part),
                        metric=col,
                        median_pp=part[col].median(),
                        positive=(part[col] > 0).sum(),
                    )
                )
save(endpoint_rows, "endpoint_grade_sensitivity")
