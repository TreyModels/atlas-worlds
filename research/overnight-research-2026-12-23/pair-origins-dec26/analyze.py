"""Replay fixed rise/stall comparisons. Pass the directory holding the two UIS releases."""

import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
raw = Path(sys.argv[1])
pair_file = out.parent / "astra-review/bundle/pairs_school_year.csv"
pairs = pd.read_csv(pair_file)
assert len(pairs) == 17 and len(set(pairs.rise_code) | set(pairs.stall_code)) == 34
codes = set(pairs.rise_code) | set(pairs.stall_code)
op = raw / "astra-inputs/OPRI-202602.zip"
sd = raw / "comparative-transitions-dec26/sdg202611.zip"
stages = {
    "primary": ("1", "20062", "20162"),
    "lower": ("2", "20064", "20164"),
    "upper": ("3", "20070", "20170"),
    "secondary": ("2T3", "20082", "20182"),
    "tertiary": ("5T8", "25053", "25003"),
}
op_ids, sd_ids = {}, {}
for stage, (suffix, roll, staff) in stages.items():
    mapping = {
        "pupils": roll,
        "teachers": staff,
        "public_spend": f"X.PPPCONST.{suffix}.FSGOV",
        "spend_share_gdp": f"XGDP.{suffix}.FSGOV",
        "cohort_size": f"SAP.{suffix}",
        "ger": f"GER.{suffix}",
    }
    for key, indicator in mapping.items():
        (sd_ids if indicator == "GER.5T8" else op_ids)[indicator] = (stage, key)
    if stage in ["primary", "lower", "upper"]:
        sd_ids[f"CR.MOD.{suffix}"] = (stage, "completion")
        sd_ids[f"CR.{suffix}"] = (stage, "survey_completion")
for indicator, label in [
    ("X.PPPCONST.FSGOV", "all_education_real_spend"),
    ("299932", "primary_duration"),
    ("999976", "lower_duration"),
    ("999978", "upper_duration"),
    ("SAP.1.GLAST", "last_grade_population"),
]:
    op_ids[indicator] = ("system", label)
sd_ids["AIR.1.GLAST"] = ("system", "last_grade_intake")


def load(path, stem, keys):
    with ZipFile(path) as z:
        labels = pd.read_csv(z.open(stem + "_LABEL.csv"), dtype=str).set_index(
            "INDICATOR_ID"
        )
        assert set(keys) <= set(labels.index)
        chunks = pd.read_csv(
            z.open(stem + "_DATA_NATIONAL.csv"),
            chunksize=200000,
            dtype={"INDICATOR_ID": str, "QUALIFIER": str, "MAGNITUDE": str},
        )
        df = pd.concat(
            c[c.INDICATOR_ID.isin(keys) & c.COUNTRY_ID.isin(codes)] for c in chunks
        )
    df["stage"], df["measure"] = zip(*df.INDICATOR_ID.map(keys))
    return df, [
        dict(source=stem, indicator=k, stage=s, measure=m, label=labels.loc[k].iloc[0])
        for k, (s, m) in keys.items()
    ]


def save(rows, name):
    pd.DataFrame(rows).to_csv(out / (name + ".csv"), index=False, float_format="%.5f")


a, la = load(op, "OPRI", op_ids)
b, lb = load(sd, "SDG", sd_ids)
save(la + lb, "indicators")
data = pd.concat([a, b])
assert not data.duplicated(["COUNTRY_ID", "YEAR", "stage", "measure"]).any()
series = data.pivot(
    index=["COUNTRY_ID", "YEAR"], columns=["stage", "measure"], values="VALUE"
)
# Barro-Lee attainment applies to an older cohort, and has five-year frequency.
bl_path = out.parent / "comparative-transitions-dec26/age25_29_country_panel.csv"
bl = pd.read_csv(bl_path)
bl = bl[bl.sex.eq("MF") & bl.WBcode.isin(codes)].set_index(["WBcode", "year"])
series["tertiary", "attainment_25_29"] = bl.completed_tertiary
dates = series.index.get_level_values("YEAR")
series = series[(dates >= 1984) & (dates <= 2024)].sort_index()
den = series["system", "last_grade_population"]
series["secondary", "all_education_real_spend"] = series[
    "system", "all_education_real_spend"
]
for stage in ["lower", "secondary"]:
    series[stage, "feeder_count"] = den * series["system", "last_grade_intake"] / 100
for stage, prior in [
    ("lower", "primary"),
    ("secondary", "primary"),
    ("upper", "lower"),
    ("tertiary", "upper"),
]:
    series[stage, "feeder_completion"] = series[prior, "completion"]
for stage in stages:
    series[stage, "teachers_per_100_age"] = (
        100 * series[stage, "teachers"] / series[stage, "cohort_size"]
    )
    series[stage, "public_spend_per_age"] = (
        1e6 * series[stage, "public_spend"] / series[stage, "cohort_size"]
    )
    series[stage, "pupils_per_teacher"] = (
        series[stage, "pupils"] / series[stage, "teachers"]
    )
series = series.replace([np.inf, -np.inf], np.nan)
country = {code: g.droplevel(0) for code, g in series.groupby(level=0)}
points = {
    "spend_share_gdp",
    "ger",
    "completion",
    "survey_completion",
    "attainment_25_29",
    "feeder_completion",
}


def delta(v0, v1, metric):
    if pd.isna(v0) or pd.isna(v1):
        return np.nan
    if metric in points:
        return v1 - v0
    return 100 * (v1 / v0 - 1) if v0 > 0 else np.nan


def get(code, stage, measure, year):
    return country[code][stage, measure].get(year, np.nan)


rows, quality, onsets = [], [], []
for pair, p in pairs.iterrows():
    for role in ["rise", "stall"]:
        c, y = p[role + "_code"], int(p[role + "_year"])
        original = p[role + "_sec_change"]

        def change(stage, m, start, end):
            return delta(get(c, stage, m, start), get(c, stage, m, end), m)

        ger = change("secondary", "ger", y, y + 5)
        quality.append(
            dict(
                pair=pair + 1,
                role=role,
                code=c,
                start=y,
                original_ger_change=original,
                uis_ger_change=ger,
                uis_same_rule=(ger >= 10 if role == "rise" else ger <= 2)
                if pd.notna(ger)
                else None,
                uis_start_ger=get(c, "secondary", "ger", y),
                uis_start_in_original_band=(30 <= get(c, "secondary", "ger", y) < 70)
                if pd.notna(get(c, "secondary", "ger", y))
                else None,
                duration_changes="|".join(
                    m
                    for m in ["primary_duration", "lower_duration", "upper_duration"]
                    if country[c]["system", m].reindex(range(y, y + 6)).nunique() > 1
                ),
            )
        )
        for stage in stages:
            for metric in series[stage].columns:
                for period, start, end in [
                    ("before", y - 5, y),
                    ("during", y, y + 5),
                    ("after", y + 5, y + 10),
                ]:
                    first, last = (
                        get(c, stage, metric, start),
                        get(c, stage, metric, end),
                    )
                    rows.append(
                        dict(
                            pair=pair + 1,
                            role=role,
                            code=c,
                            origin=y,
                            stage=stage,
                            metric=metric,
                            period=period,
                            start=start,
                            end=end,
                            first=first,
                            last=last,
                            change=delta(first, last, metric),
                        )
                    )
            # First sustained threshold crossing relative to the same pre-window baseline.
            # Require annual observations for an order call. Confirmation is in the following year.
            for cutoff in [5, 10, 15]:
                for m in ["teachers", "public_spend", "pupils", "cohort_size"] + (
                    ["feeder_count"] if stage in ["secondary", "lower"] else []
                ):
                    vals = country[c][stage, m].reindex(range(y - 5, y + 7))
                    yr = None
                    ok = vals.notna().all() and vals.iloc[0] > 0
                    if ok:
                        over = vals.ge(vals.iloc[0] * (1 + cutoff / 100))
                        hit = over & over.shift(-1, fill_value=False)
                        if hit.any():
                            yr = int(hit[hit].index[0])
                    onsets.append(
                        dict(
                            pair=pair + 1,
                            role=role,
                            code=c,
                            origin=y,
                            stage=stage,
                            metric=m,
                            threshold=cutoff,
                            annual_complete=ok,
                            first_year=yr,
                            relative_year=yr - y if yr else None,
                        )
                    )
save(quality, "outcome_audit")
save(rows, "episode_changes")
save(onsets, "threshold_dates")
frame = pd.DataFrame(rows)
paired = frame.pivot(
    index=["pair", "stage", "metric", "period"], columns="role", values="change"
).reset_index()
paired["rise_less_stall"] = paired.rise - paired.stall
save(paired, "pair_differences")
good = (
    pd.DataFrame(quality)
    .groupby("pair")
    .apply(
        lambda x: (
            x.uis_same_rule.eq(True) & x.uis_start_in_original_band.eq(True)
        ).all(),
        include_groups=False,
    )
)
stats = []
for label, sub in [
    ("original", paired),
    ("replicated_start_and_change", paired[paired.pair.isin(good[good].index)]),
]:
    for (stage, m, period), g in sub.groupby(["stage", "metric", "period"]):
        g = g.dropna(subset=["rise_less_stall"])
        stats.append(
            dict(
                sample=label,
                stage=stage,
                metric=m,
                period=period,
                n=len(g),
                rise_median=g.rise.median(),
                stall_median=g.stall.median(),
                paired_median=g.rise_less_stall.median(),
                rise_larger=g.rise_less_stall.gt(0).sum(),
                loo_min=min(
                    (g.rise_less_stall.drop(i).median() for i in g.index),
                    default=np.nan,
                )
                if len(g) > 1
                else np.nan,
                loo_max=max(
                    (g.rise_less_stall.drop(i).median() for i in g.index),
                    default=np.nan,
                )
                if len(g) > 1
                else np.nan,
            )
        )
save(stats, "matched_summary")

# In the same systems compare the start of a five-year window at 70–<90%
# completion with a later nonoverlapping one at 90–100% (95% sensitivity).
# Every annual start is eligible irrespective of what happens next.
near, near_status = [], []
for cutoff in [90, 95]:
    for c in sorted(codes):
        for stage in ["primary", "lower", "upper", "tertiary"]:
            outcome = "attainment_25_29" if stage == "tertiary" else "completion"
            starts = [
                y
                for y in range(1990, 2020)
                if np.isfinite(get(c, stage, outcome, y))
                and np.isfinite(get(c, stage, outcome, y + 5))
            ]
            lo = [y for y in starts if 70 <= get(c, stage, outcome, y) < 90]
            hi = [y for y in starts if cutoff <= get(c, stage, outcome, y) <= 100]
            combos = [(l, h) for l in lo for h in hi if h >= l + 5]
            near_status.append(
                dict(
                    cutoff=cutoff,
                    code=c,
                    stage=stage,
                    observed_windows=len(starts),
                    any_lower=bool(lo),
                    any_near=bool(hi),
                    ordered=bool(combos),
                )
            )
            if not combos:
                continue
            # Nearest earlier eligible annual window to first qualifying near window.
            l, h = min(combos, key=lambda q: (q[1], -q[0]))
            for m in [
                outcome,
                "teachers_per_100_age",
                "public_spend_per_age",
                "pupils_per_teacher",
                "cohort_size",
            ]:
                low = delta(get(c, stage, m, l), get(c, stage, m, l + 5), m)
                high = delta(get(c, stage, m, h), get(c, stage, m, h + 5), m)
                near.append(
                    dict(
                        cutoff=cutoff,
                        code=c,
                        stage=stage,
                        metric=m,
                        early=l,
                        near=h,
                        early_change=low,
                        near_change=high,
                        near_minus_early=high - low,
                    )
                )
save(near_status, "universal_coverage")
ne = pd.DataFrame(near)
save(ne, "universal_windows")
save(
    ne.dropna(subset=["near_minus_early"])
    .groupby(["cutoff", "stage", "metric"])
    .agg(
        n=("code", "size"),
        early_median=("early_change", "median"),
        near_median=("near_change", "median"),
        paired_median=("near_minus_early", "median"),
    )
    .reset_index(),
    "universal_summary",
)
inputs = {
    str(p.name): hashlib.sha256(p.read_bytes()).hexdigest()
    for p in [pair_file, op, sd, bl_path]
}
(out / "input_hashes.json").write_text(json.dumps(inputs, indent=2) + "\n")

# Common offsets across pair members; use identical time spans. Shrink endpoints
# inward by at most one year. This never imports an in-window value into the pre-period.
flex = []
for i, p in pairs.iterrows():
    for stage in stages:
        for m in [
            "teachers_per_100_age",
            "teachers",
            "public_spend",
            "spend_share_gdp",
            "cohort_size",
            "pupils",
        ] + (
            ["all_education_real_spend", "feeder_count"] if stage == "secondary" else []
        ):
            for period, start, end in [("before", -5, 0), ("during", 0, 5)]:
                for l, r in [
                    (start, end),
                    (start, end - 1),
                    (start + 1, end),
                    (start + 1, end - 1),
                ]:
                    vals = []
                    for role in ["rise", "stall"]:
                        c, y = p[role + "_code"], int(p[role + "_year"])
                        v0, v1 = get(c, stage, m, y + l), get(c, stage, m, y + r)
                        if m in points:
                            v = (v1 - v0) / (r - l)
                        elif min(v0, v1) > 0:
                            v = 100 * np.log(v1 / v0) / (r - l)
                        else:
                            v = np.nan
                        vals.append(v)
                    if np.isfinite(vals).all():
                        flex.append(
                            dict(
                                pair=i + 1,
                                stage=stage,
                                metric=m,
                                period=period,
                                start_offset=l,
                                end_offset=r,
                                rise_annual=vals[0],
                                stall_annual=vals[1],
                                difference=vals[0] - vals[1],
                            )
                        )
                        break
fx = pd.DataFrame(flex)
save(fx, "common_offset_pairs")
save(
    fx.groupby(["stage", "metric", "period"])
    .agg(
        n=("pair", "size"),
        positive=("difference", lambda x: (x > 0).sum()),
        median_annual_diff=("difference", "median"),
    )
    .reset_index(),
    "common_offset_summary",
)

# Decompose secondary GER into its numerator and official-age denominator in log points.
dec = []
for q in quality:
    c, y = q["code"], q["start"]

    def logchange(m):
        a, b = get(c, "secondary", m, y), get(c, "secondary", m, y + 5)
        return 100 * np.log(b / a) if min(a, b) > 0 else np.nan

    gr, n, d = map(logchange, ["ger", "pupils", "cohort_size"])
    dec.append(
        dict(
            pair=q["pair"],
            role=q["role"],
            code=c,
            pupil_log_change=n,
            population_log_change=d,
            ger_log_change=gr,
            unexplained_log_points=gr - n + d,
        )
    )
save(dec, "denominator_check")
ons = pd.DataFrame(onsets)
order = []
for (stage, cut), group in ons.groupby(["stage", "threshold"]):
    for m in ["teachers", "public_spend", "feeder_count", "cohort_size"]:
        sub = group[group.metric.isin(["pupils", m])]
        if m not in sub.metric.values:
            continue
        a = sub.pivot(
            index=["pair", "role", "code"], columns="metric", values="annual_complete"
        )
        v = sub.pivot(
            index=["pair", "role", "code"], columns="metric", values="relative_year"
        )
        for role in ["rise", "stall"]:
            complete = a.xs(role, level="role").all(axis=1)
            x = v.xs(role, level="role")[complete]
            both = x.dropna()
            order.append(
                dict(
                    stage=stage,
                    threshold=cut,
                    role=role,
                    indicator=m,
                    complete=len(x),
                    both_crossed=len(both),
                    indicator_first=(both[m] < both.pupils).sum(),
                    same_year=(both[m] == both.pupils).sum(),
                    pupils_first=(both[m] > both.pupils).sum(),
                    indicator_only=(x[m].notna() & x.pupils.isna()).sum(),
                    pupils_only=(x[m].isna() & x.pupils.notna()).sum(),
                )
            )
save(order, "order_summary")

# Decompose the primary staffing signal on exactly the country-years on which
# teacher density was compared. This avoids comparing medians on different samples.
density = []
for a in fx.query("stage=='primary' and metric=='teachers_per_100_age'").itertuples():
    p = pairs.iloc[a.pair - 1]
    x = {}
    for metric in ["teachers", "cohort_size"]:
        for role in ["rise", "stall"]:
            code, year = p[role + "_code"], int(p[role + "_year"])
            v0 = get(code, "primary", metric, year + a.start_offset)
            v1 = get(code, "primary", metric, year + a.end_offset)
            x[role + "_" + metric] = (
                100 * np.log(v1 / v0) / (a.end_offset - a.start_offset)
            )
        x[metric + "_diff"] = x["rise_" + metric] - x["stall_" + metric]
    assert np.isclose(a.difference, x["teachers_diff"] - x["cohort_size_diff"])
    density.append(
        dict(
            pair=a.pair,
            period=a.period,
            start_offset=a.start_offset,
            end_offset=a.end_offset,
            density_diff=a.difference,
            **x,
        )
    )
save(density, "primary_staffing_decomposition")

# Inspect whether the apparent slowdown persists as a fraction of completion headroom.
headroom = []
for r in near:
    if r["metric"] != "completion":
        continue
    l0 = get(r["code"], r["stage"], "completion", r["early"])
    h0 = get(r["code"], r["stage"], "completion", r["near"])
    headroom.append(
        dict(
            code=r["code"],
            stage=r["stage"],
            cutoff=r["cutoff"],
            early=r["early"],
            near=r["near"],
            early_completion=l0,
            near_completion=h0,
            early_fraction_closed=r["early_change"] / (100 - l0),
            near_fraction_closed=r["near_change"] / (100 - h0) if h0 < 100 else np.nan,
        )
    )
save(headroom, "completion_headroom")

# Check modeled near-completion classifications against published household-survey
# observations where available near the selected starting years.
anchors = []
for r in near:
    if r["metric"] != "completion":
        continue
    for phase, y in [("early", r["early"]), ("near", r["near"])]:
        stage, code = r["stage"], r["code"]
        observations = country[code][stage, "survey_completion"].dropna()
        obs = observations[abs(observations.index - y) <= 1]
        oy = min(obs.index, key=lambda j: (abs(y - j), j)) if len(obs) else None
        rate = obs.loc[oy] if oy is not None else np.nan
        agrees = (
            (70 <= rate < 90 if phase == "early" else r["cutoff"] <= rate <= 100)
            if pd.notna(rate)
            else None
        )
        anchors.append(
            dict(
                cutoff=r["cutoff"],
                stage=stage,
                code=code,
                phase=phase,
                model_year=y,
                model_completion=get(code, stage, "completion", y),
                survey_year=oy,
                survey_completion=rate,
                in_same_band=agrees,
            )
        )
save(anchors, "universal_survey_checks")
