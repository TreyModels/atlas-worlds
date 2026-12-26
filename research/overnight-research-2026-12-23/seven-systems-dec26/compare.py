"""Descriptive sequence tests in the seven systems and in two other trajectory groups."""

from pathlib import Path
from zipfile import ZipFile
import sys
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

OUT = Path(__file__).resolve().parent
RAW = Path(sys.argv[1])
CASES = ["BTN", "MDV", "MNG", "NPL", "TUR", "SLE", "STP"]
GROUPS = pd.read_csv(
    OUT.parent / "global-goals-dec26/alternative_memberships.csv"
).set_index("country")
OP = {
    "20062": "primary_pupils",
    "20064": "lower_pupils",
    "20162": "primary_teachers",
    "20164": "lower_teachers",
    "GER.2": "lower_GER",
    "999975": "lower_entry_age",
    "999976": "lower_duration",
    "SR.1.GLAST.CP": "primary_survival",
}
SD = {
    "CR.MOD.1": "primary_completion",
    "CR.MOD.2": "lower_completion",
    "CR.MOD.3": "upper_completion",
    "GER.5T8": "tertiary_GER",
    "XGDP.FSGOV": "education_spending_pct_GDP",
    "AIR.1.GLAST": "last_grade_intake",
}
for stage, level in enumerate(["primary", "lower", "upper"], start=1):
    for suffix, sex in [("F", "female"), ("M", "male")]:
        SD[f"CR.MOD.{stage}.{suffix}"] = f"{level}_completion_{sex}"

inputs = [
    RAW / "astra-inputs/OPRI-202602.zip",
    RAW / "comparative-transitions-dec26/sdg202611.zip",
]


def read(path, stem, mapping):
    with ZipFile(path) as z, z.open(stem + "_DATA_NATIONAL.csv") as f:
        chunks = pd.read_csv(
            f,
            chunksize=150000,
            dtype={"INDICATOR_ID": str, "QUALIFIER": str, "MAGNITUDE": str},
        )
        sub = pd.concat([c[c.INDICATOR_ID.isin(mapping)] for c in chunks])
    sub["series"] = sub.INDICATOR_ID.map(mapping)
    return sub.dropna(subset=["VALUE"])


long = pd.concat(
    [
        read(p, stem, mapping)
        for p, stem, mapping in zip(inputs, ["OPRI", "SDG"], [OP, SD])
    ]
)
long = long[long.YEAR.between(1980, 2024)]
assert not long.duplicated(["COUNTRY_ID", "YEAR", "series"]).any()
long[long.COUNTRY_ID.isin(CASES)].sort_values(["COUNTRY_ID", "series", "YEAR"]).to_csv(
    OUT / "seven_annual.csv", index=False
)
d = long.pivot(
    index=["COUNTRY_ID", "YEAR"], columns="series", values="VALUE"
).sort_index()
# Equal weight per national reporting system, complete at all three stages in both years.
levels = ["primary_completion", "lower_completion", "upper_completion"]
start = d.xs(2000, level="YEAR")[levels]
end = d.xs(2020, level="YEAR")[levels]
panel = pd.concat({"2000": start, "2020": end}, axis=1).dropna()
stage_rows = []
for sample, data in [("all_matched", panel), ("seven", panel.loc[CASES])]:
    for level in levels:
        a, b = data[("2000", level)], data[("2020", level)]
        stage_rows.append(
            dict(
                sample=sample,
                level=level,
                systems=len(data),
                median_2000=a.median(),
                median_2020=b.median(),
                median_paired_gain=(b - a).median(),
                higher_2020=int((b > a).sum()),
                at90_2000=int((a >= 90).sum()),
                at90_2020=int((b >= 90).sum()),
                at95_2000=int((a >= 95).sum()),
                at95_2020=int((b >= 95).sum()),
            )
        )
pd.DataFrame(stage_rows).to_csv(
    OUT / "stage_changes.csv", index=False, float_format="%.2f"
)
panel.columns = ["_".join(key) for key in panel.columns]
panel.to_csv(OUT / "matched_stage_systems.csv", float_format="%.3f")
tertiary = d.tertiary_GER.unstack().reindex(columns=[2000, 2020]).dropna()
tertiary["gain"] = tertiary[2020] - tertiary[2000]
tertiary.to_csv(OUT / "tertiary_matched_systems.csv", float_format="%.4f")
tertiary_rows = []
for label, sample in [
    ("all_exact_years", tertiary),
    ("positive_both_years", tertiary[(tertiary[[2000, 2020]] > 0).all(axis=1)]),
    (
        "also_in_completion_panel",
        tertiary.loc[tertiary.index.intersection(panel.index)],
    ),
]:
    tertiary_rows.append(
        dict(
            sample=label,
            systems=len(sample),
            median_2000=sample[2000].median(),
            median_2020=sample[2020].median(),
            median_paired_gain=sample.gain.median(),
            higher_2020=(sample.gain > 0).sum(),
        )
    )
pd.DataFrame(tertiary_rows).to_csv(
    OUT / "tertiary_changes.csv", index=False, float_format="%.2f"
)
profiles = []
for code in CASES:
    for series in [*OP.values(), *SD.values()]:
        q = d.loc[code, series].dropna()
        for date in [2000, 2007, 2014, 2020]:
            near = q.loc[abs(q.index - date) <= 2]
            actual = (
                min(near.index, key=lambda y: (abs(y - date), y)) if len(near) else None
            )
            profiles.append(
                dict(
                    code=code,
                    series=series,
                    target=date,
                    year=actual,
                    value=q.at[actual] if actual else np.nan,
                )
            )
sex_rows = []
for code in CASES:
    for year in [2000, 2020]:
        for level in ["primary", "lower", "upper"]:
            female = d.at[(code, year), level + "_completion_female"]
            male = d.at[(code, year), level + "_completion_male"]
            sex_rows.append(
                dict(
                    code=code,
                    year=year,
                    level=level,
                    female=female,
                    male=male,
                    difference_points=female - male,
                )
            )
pd.DataFrame(sex_rows).to_csv(
    OUT / "completion_by_sex.csv", index=False, float_format="%.2f"
)
pd.DataFrame(profiles).to_csv(OUT / "benchmarks.csv", index=False)

# Prior four-year change in lower-secondary GER vs subsequent primary progress;
# exclude windows with evidence of duration/entry age changes anywhere inside each window.
rows = []
memberships = GROUPS["baseline_adjusted_3"].to_dict()
for code in d.index.get_level_values(0).unique():
    part = d.loc[code]
    for mid in range(1998, 2021):
        q = part.reindex([mid - 4, mid, mid + 4])
        if q.lower_GER.isna().any():
            continue
        definitions = part.reindex(range(mid - 4, mid + 5))[
            ["lower_duration", "lower_entry_age"]
        ]
        if (definitions.nunique() > 1).any():
            continue
        # The UIS completion age band is 3–5 years above the intended last-grade age.
        # Backdate that measurement by its midpoint as a sensitivity to cohort timing.
        q["primary_completion_backdated4"] = (
            part["primary_completion"].reindex([mid, mid + 4, mid + 8]).to_numpy()
        )
        for response in [
            "primary_completion",
            "primary_completion_backdated4",
            "primary_survival",
            "last_grade_intake",
        ]:
            v = q[response].to_numpy()
            if not np.isfinite(v).all():
                continue
            s = q.lower_GER.to_numpy()
            rows.append(
                dict(
                    code=code,
                    mid=mid,
                    outcome=response,
                    group=memberships.get(code, np.nan),
                    complete_definitions=definitions.notna().all().all(),
                    prior_sec=s[1] - s[0],
                    next_sec=s[2] - s[1],
                    prior_pri=v[1] - v[0],
                    next_pri=v[2] - v[1],
                    start_pri=v[0],
                    start_sec=s[0],
                )
            )
w = pd.DataFrame(rows)
w[w.code.isin(CASES)].to_csv(OUT / "seven_windows.csv", index=False)


def partial(q, x, y, controls):
    if q.code.nunique() < 3:
        return np.nan
    fixed = pd.get_dummies(q[["code", "mid"]].astype(str), drop_first=True, dtype=float)
    z = np.column_stack([np.ones(len(q)), q[controls], fixed])
    if len(q) - np.linalg.matrix_rank(z) < 5:
        return np.nan
    a = q[[x, y]].to_numpy()
    e = a - z @ np.linalg.lstsq(z, a, rcond=None)[0]
    return np.corrcoef(e.T)[0, 1]


def score(q):
    return partial(q, "prior_sec", "next_pri", ["prior_pri", "start_pri", "start_sec"])


res = []
for (group, outcome), q in w.groupby(["group", "outcome"]):
    for label, sub in [
        ("full", q),
        ("complete_definitions", q[q.complete_definitions]),
        ("later", q[q.mid >= 2014]),
    ]:
        sub = sub[sub.groupby("code").mid.transform("size") >= 2]
        co = score(sub)
        loo = (
            [score(sub[sub.code != code]) for code in sub.code.unique()]
            if group == 3
            else []
        )
        loo = [v for v in loo if np.isfinite(v)]
        res.append(
            dict(
                group=group,
                outcome=outcome,
                sample=label,
                n=len(sub),
                countries=sub.code.nunique(),
                sec_then_pri=co,
                pri_then_sec=partial(
                    sub,
                    "prior_pri",
                    "next_sec",
                    ["prior_sec", "start_pri", "start_sec"],
                ),
                estimable_omissions=len(loo) if group == 3 else np.nan,
                leave_one_min=min(loo, default=np.nan),
                leave_one_max=max(loo, default=np.nan),
            )
        )
pd.DataFrame(res).to_csv(OUT / "group_tests.csv", index=False, float_format="%.4f")

# Isolate the effect of dating the same national series differently on common support.
paired = w[w.outcome.isin(["primary_completion", "primary_completion_backdated4"])]
paired = paired[paired.groupby(["code", "mid"]).outcome.transform("size") == 2]
matched = []
comparisons = list(paired.groupby(["group", "outcome"]))
comparisons += [
    (("all_available", outcome), rows) for outcome, rows in paired.groupby("outcome")
]
for (group, outcome), sub in comparisons:
    sub = sub[sub.groupby("code").mid.transform("size") >= 2]
    matched.append(
        dict(
            group=group,
            outcome=outcome,
            n=len(sub),
            countries=sub.code.nunique(),
            sec_then_pri=score(sub),
            pri_then_sec=partial(
                sub, "prior_pri", "next_sec", ["prior_sec", "start_pri", "start_sec"]
            ),
        )
    )
pd.DataFrame(matched).to_csv(
    OUT / "matched_timing.csv", index=False, float_format="%.4f"
)

# Geographic comparisons use UN M49 subregions, with the selected seven removed.
regions = {
    "Southern Asia": "AFG BGD BTN IND IRN MDV NPL PAK LKA",
    "South-eastern Asia": "BRN KHM IDN LAO MYS MMR PHL SGP THA TLS VNM",
    "Western and Middle Africa": "AGO BEN BFA CPV CMR CAF TCD COG COD CIV GNQ GAB GMB GHA GIN GNB LBR MLI MRT NER NGA SHN STP SEN SLE TGO",
}
regional_results = []
for region, members in regions.items():
    codes = set(members.split()) - set(CASES)
    sub = w[(w.outcome == "primary_completion") & w.code.isin(codes)]
    sub = sub[sub.groupby("code").mid.transform("size") >= 2]
    regional_results.append(
        dict(
            region=region,
            codes=" ".join(sorted(sub.code.unique())),
            windows=len(sub),
            countries=sub.code.nunique(),
            sec_then_pri=score(sub),
            pri_then_sec=partial(
                sub, "prior_pri", "next_sec", ["prior_sec", "start_pri", "start_sec"]
            ),
        )
    )
pd.DataFrame(regional_results).to_csv(
    OUT / "regional_peers.csv", index=False, float_format="%.4f"
)
res = []
for code in CASES:
    for response in ["primary_completion", "primary_survival", "last_grade_intake"]:
        q = w[(w.code == code) & (w.outcome == response)]
        res.append(
            dict(
                code=code,
                outcome=response,
                windows=len(q),
                first_mid=q.mid.min(),
                last_mid=q.mid.max(),
                rank_sec_then_pri=spearmanr(q.prior_sec, q.next_pri).statistic
                if len(q) >= 5
                else np.nan,
                rank_pri_then_sec=spearmanr(q.prior_pri, q.next_sec).statistic
                if len(q) >= 5
                else np.nan,
            )
        )
pd.DataFrame(res).to_csv(OUT / "case_timing.csv", index=False, float_format="%.4f")
(OUT / "inputs.json").write_text(
    json.dumps(
        {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}, indent=2
    )
    + "\n"
)
