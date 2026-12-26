"""Read UNESCO WIDE published wealth-quintile estimates, retaining survey and denominator fields."""

import sys
from pathlib import Path
import pandas as pd

out = Path(__file__).resolve().parent
cols = [
    "iso_code",
    "survey",
    "year",
    "category",
    "wealth",
    "trans_lowsec_m",
    "trans_lowsec_no",
    "comp_upsec_v2_m",
    "comp_lowsec_v2_m",
]
d = pd.read_csv(sys.argv[1], encoding="latin1", low_memory=False, usecols=cols)
d = d[d.category.eq("Wealth") & d.wealth.isin(["Quintile 1", "Quintile 5"])].dropna(
    subset=["trans_lowsec_m"]
)
assert d.trans_lowsec_m.between(0, 1).all()
w = d.pivot(index=["iso_code", "year", "survey"], columns="wealth", values=cols[-4:])
w.columns = [a + ("_poor" if b == "Quintile 1" else "_rich") for a, b in w.columns]
w = w.reset_index().rename(columns={"iso_code": "code"})
w = w.dropna(subset=["trans_lowsec_m_poor", "trans_lowsec_m_rich"])
for stage in ["trans_lowsec", "comp_upsec_v2", "comp_lowsec_v2"]:
    w[stage + "_gap"] = 100 * (w[stage + "_m_rich"] - w[stage + "_m_poor"])
c = pd.read_csv(out / "stage_comparison.csv").query("sample=='all'")[
    ["code", "region", "start", "end"]
]
w = w.merge(c, on="code", validate="many_to_one")
w["inside_interval"] = w.year.between(w.start, w.end)
w["min_n"] = w[["trans_lowsec_no_poor", "trans_lowsec_no_rich"]].min(axis=1)
w.to_csv(out / "wide_transition_surveys.csv", index=False, float_format="%.4f")
results = []
trends = []
for minimum in [30, 50]:
    available = w[w.inside_interval & (w.min_n >= minimum)].copy()
    available["distance"] = (
        available.year - (available.start + available.end) / 2
    ).abs()
    # Nearest midpoint, then maximum smaller quintile base, then earlier year and survey label.
    best = available.sort_values(
        ["code", "distance", "min_n", "year", "survey"],
        ascending=[True, True, False, True, True],
    ).drop_duplicates("code")
    for reg, ss in best.groupby("region"):
        results.append(
            dict(
                region=reg,
                min_n=minimum,
                n=len(ss),
                median_survey_year=ss.year.median(),
                median_transition_gap=ss.trans_lowsec_gap.median(),
                mean_transition_gap=ss.trans_lowsec_gap.mean(),
                count_rich_higher=(ss.trans_lowsec_gap > 0).sum(),
                codes=" ".join(ss.code),
            )
        )
    # Descriptive changes across the widest available span inside the original interval.
    # Break ties reproducibly and report both survey names. No substitution for missing years.
    for code, g in available.groupby("code"):
        q = g.sort_values(
            ["year", "min_n", "survey"], ascending=[True, False, True]
        ).drop_duplicates("year")
        a, b = q.iloc[0], q.iloc[-1]
        if b.year - a.year < 5:
            continue
        trends.append(
            dict(
                code=code,
                region=a.region,
                min_n=minimum,
                start=a.year,
                end=b.year,
                start_survey=a.survey,
                end_survey=b.survey,
                transition_gap_change=b.trans_lowsec_gap - a.trans_lowsec_gap,
                upper_completion_gap_change=b.comp_upsec_v2_gap - a.comp_upsec_v2_gap,
            )
        )
pd.DataFrame(results).to_csv(
    out / "wide_transition_regions.csv", index=False, float_format="%.3f"
)
pd.DataFrame(trends).to_csv(
    out / "wide_transition_changes.csv", index=False, float_format="%.3f"
)
