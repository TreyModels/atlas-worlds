"""Compare existing UIS wealth pairs to stage-specific indicators. python compare.py RAW_DIR."""

from pathlib import Path
from zipfile import ZipFile
import sys
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

out = Path(__file__).resolve().parent
raw = Path(sys.argv[1])
op_path = raw / "astra-inputs/OPRI-202602.zip"
sd_path = raw / "comparative-transitions-dec26/sdg202611.zip"
regions = [
    "Latin America and the Caribbean",
    "South-Eastern Asia",
    "Sub-Saharan Africa",
]
with ZipFile(sd_path) as z:
    geo = pd.read_csv(z.open("SDG_REGION.csv"))
geo = (
    geo[geo.REGION_ID.isin(["SDG: " + r for r in regions])]
    .set_index("COUNTRY_ID")
    .REGION_ID.str[5:]
)
pairs = pd.read_csv(out.parent / "global-history-dec26/wealth_pairs.csv")
pairs["region"] = pairs.code.map(geo)
pairs = pairs.dropna(subset=["region"])
upper = pairs[pairs.stage == "upper_secondary"].copy()
keys = ["sample", "code", "start", "end"]
lower = pairs[pairs.stage == "lower_secondary"][
    keys + ["gap_change", "poor_gain", "rich_gain"]
].rename(
    columns={
        "gap_change": "lower_gap_change",
        "poor_gain": "lower_poor_gain",
        "rich_gain": "lower_rich_gain",
    }
)
upper = upper.merge(lower, on=keys, validate="one_to_one")
upper["additional_gap_change"] = upper.gap_change - upper.lower_gap_change
upper["years"] = upper.end - upper.start
upper.to_csv(out / "stage_comparison.csv", index=False, float_format="%.4f")


def describe(group):
    return dict(
        n=len(group),
        early_rich_median=group.rich_start.median(),
        early_poor_median=group.poor_start.median(),
        mean_upper_poor_gain=group.poor_gain.mean(),
        mean_upper_rich_gain=group.rich_gain.mean(),
        mean_lower_gap_change=group.lower_gap_change.mean(),
        mean_upper_gap_change=group.gap_change.mean(),
        mean_additional_gap_change=group.additional_gap_change.mean(),
        median_lower_gap_change=group.lower_gap_change.median(),
        median_upper_gap_change=group.gap_change.median(),
        median_additional_gap_change=group.additional_gap_change.median(),
        countries_narrowing=(group.gap_change < -2).sum(),
        countries_widening=(group.gap_change > 2).sum(),
    )


summaries = []
for (sample, region), g in upper.groupby(["sample", "region"]):
    for label, sub in [
        ("all", g),
        ("rich_start_below_60", g[g.rich_start < 60]),
        ("rich_start_60plus", g[g.rich_start >= 60]),
    ]:
        summaries.append(
            dict(sample=sample, region=region, baseline=label, **describe(sub))
        )
pd.DataFrame(summaries).to_csv(
    out / "stages_by_region.csv", index=False, float_format="%.3f"
)

# Equal numbers of countries from each region. Maximize number of matches, then
# minimize total Euclidean baseline distance without reusing any country.
matches = []
for sample, all_rows in upper.groupby("sample"):
    rows = all_rows.sort_values("code")
    a = rows[rows.region == regions[0]].reset_index(drop=True)
    for reg in regions[1:]:
        b = rows[rows.region == reg].reset_index(drop=True)
        baseline = ["poor_start", "rich_start"]
        diff = a[baseline].to_numpy()[:, None, :] - b[baseline].to_numpy()[None, :, :]
        for caliper in [5, 10, 15]:
            allowed = np.abs(diff).max(axis=2) <= caliper
            cost = np.where(allowed, np.linalg.norm(diff, axis=2), 1e6)
            ii, jj = linear_sum_assignment(cost)
            for i, j in zip(ii, jj):
                if not allowed[i, j]:
                    continue
                x, y = a.iloc[i], b.iloc[j]
                matches.append(
                    dict(
                        sample=sample,
                        region=reg,
                        caliper=caliper,
                        latin=x.code,
                        other=y.code,
                        latin_poor=x.poor_start,
                        other_poor=y.poor_start,
                        latin_rich=x.rich_start,
                        other_rich=y.rich_start,
                        latin_change=x.gap_change,
                        other_change=y.gap_change,
                        change_difference=x.gap_change - y.gap_change,
                        difference_per_decade=10
                        * (x.gap_change / x.years - y.gap_change / y.years),
                    )
                )
matches = pd.DataFrame(matches)
matches.to_csv(out / "starting_level_pairs.csv", index=False, float_format="%.3f")

sd = {
    "YEARS.FC.FREE.1T3": "years_free_by_law",
    "XUNIT.PPPCONST.2T3.FSHH.FFNTR": "household_per_secondary_student",
    "XUNIT.PPPCONST.2T3.FSGOV.FFNTR": "public_per_secondary_student",
    "CR.2.Q1": "lower_poor",
    "CR.2.Q5": "lower_rich",
}
op = {
    "299932": "primary_duration",
    "999977": "upper_entry_age",
    "999978": "upper_duration",
    "999975": "lower_entry_age",
    "999976": "lower_duration",
    "SAP.3": "age_population",
    "20170": "teachers",
    "20070": "pupils",
    "ETOIP.3.PU": "public_enrolment_share",
    "X.PPPCONST.3.FSGOV": "upper_public_outlays_million",
    "GER.3": "upper_GER",
    "XGDP.3.FSGOV": "upper_outlays_pct_GDP",
}


def read(path, stem, mapping):
    cols = ["COUNTRY_ID", "INDICATOR_ID", "YEAR", "VALUE"]
    with ZipFile(path) as z, z.open(stem + "_DATA_NATIONAL.csv") as f:
        chunks = pd.read_csv(
            f, usecols=cols, dtype={"INDICATOR_ID": "str"}, chunksize=200000
        )
        df = pd.concat(
            [
                d[d.INDICATOR_ID.isin(mapping) & d.COUNTRY_ID.isin(geo.index)]
                for d in chunks
            ]
        )
    df["indicator"] = df.INDICATOR_ID.map(mapping)
    return df


data = pd.concat([read(sd_path, "SDG", sd), read(op_path, "OPRI", op)])
annual = data.pivot(index=["COUNTRY_ID", "YEAR"], columns="indicator", values="VALUE")
pop = annual.age_population.where(annual.age_population > 0)
annual["teachers_per_1000_age"] = 1000 * annual.teachers / pop
annual["public_pupils_per_100_age"] = (
    annual.pupils * annual.public_enrolment_share / pop
)
annual["private_pupils_per_100_age"] = (
    annual.pupils * (100 - annual.public_enrolment_share) / pop
)
annual["upper_public_ppp_per_youth"] = 1e6 * annual.upper_public_outlays_million / pop
payer_total = (
    annual.household_per_secondary_student + annual.public_per_secondary_student
)
annual["household_pct_of_household_plus_gov"] = (
    100 * annual.household_per_secondary_student / payer_total.where(payer_total > 0)
)
# Implied upper years under a contiguous sequence of legally free grades.
# This is distinct from actual charges and never exceeds nominal upper duration.
annual["implied_free_upper_years"] = (
    (annual.years_free_by_law - annual.primary_duration - annual.lower_duration)
    .clip(lower=0)
    .clip(upper=annual.upper_duration)
)
annual.loc[annual.upper_duration.isna(), "implied_free_upper_years"] = np.nan
indicators = [
    "implied_free_upper_years",
    "years_free_by_law",
    "teachers_per_1000_age",
    "upper_GER",
    "public_pupils_per_100_age",
    "private_pupils_per_100_age",
    "public_enrolment_share",
    "upper_outlays_pct_GDP",
    "upper_public_ppp_per_youth",
    "household_per_secondary_student",
    "public_per_secondary_student",
    "household_pct_of_household_plus_gov",
]


def closest(series, year, tolerance):
    q = series.dropna()
    q = q[abs(q.index - year) <= tolerance]
    if q.empty:
        return np.nan, np.nan
    y = min(q.index, key=lambda y: (abs(y - year), y))
    return int(y), q.at[y]


resource = []
cohorts = []
for r in upper.itertuples():
    if r.code not in annual.index.get_level_values(0):
        continue
    country = annual.loc[r.code]
    # Reference population is 3–5 years beyond the official age of the final
    # grade. Its nominal last-grade year is roughly four years before interview.
    # The midpoint of the upper cycle precedes that year by another (duration-1)/2.
    ages = country.reindex(range(r.start - 7, r.end + 1))[
        ["upper_entry_age", "upper_duration"]
    ].dropna()
    stable = len(ages) > 0 and (ages.nunique() == 1).all()
    span = r.end - r.start
    cohort_rows = []
    for endpt in [r.start, r.end]:
        _, dur = closest(country.upper_duration, endpt - 4, 1)
        if pd.isna(dur) or dur < 1:
            cohort_rows.append((np.nan, np.nan, np.nan))
            continue
        lower_target = endpt - int(dur)
        # Match both quintiles in the same earlier survey year. Survey
        # respondents are different people of similar nominal birth years.
        complete = country[["lower_poor", "lower_rich"]].dropna()
        ly, _ = closest(complete.lower_poor, lower_target, 1)
        gap = (
            complete.at[ly, "lower_rich"] - complete.at[ly, "lower_poor"]
            if pd.notna(ly)
            else np.nan
        )
        cohort_rows.append((lower_target, ly, gap))
    a, b = cohort_rows
    cohorts.append(
        dict(
            sample=r.sample,
            region=r.region,
            code=r.code,
            start=r.start,
            end=r.end,
            stable_observed_definition=stable,
            target_start=a[0],
            used_start=a[1],
            target_end=b[0],
            used_end=b[1],
            lower_change=b[2] - a[2],
            upper_change=r.gap_change,
            additional_change=r.gap_change - (b[2] - a[2]),
        )
    )
    for timing in ["nominal_school_years", "survey_years"]:
        for measure in indicators:
            observations = []
            for endpt in [r.start, r.end]:
                if timing == "survey_years":
                    years = [endpt]
                else:
                    _, dur = closest(country.upper_duration, endpt - 4, 1)
                    years = (
                        list(range(endpt - 4 - int(dur) + 1, endpt - 3))
                        if pd.notna(dur) and dur >= 1
                        else []
                    )
                # No interpolation. Cohort-window median is based only on actual available years.
                vals = country[measure].reindex(years).dropna()
                observations.append(
                    ("|".join(str(v) for v in vals.index), vals.median(), len(vals))
                )
            (ya, va, na), (yb, vb, nb) = observations
            resource.append(
                dict(
                    sample=r.sample,
                    code=r.code,
                    region=r.region,
                    indicator=measure,
                    timing=timing,
                    survey_start=r.start,
                    survey_end=r.end,
                    years=span,
                    start_years_used=ya,
                    end_years_used=yb,
                    n_start=na,
                    n_end=nb,
                    baseline=va,
                    final=vb,
                    change=vb - va,
                    upper_gap_change=r.gap_change,
                    upper_poor_gain=r.poor_gain,
                    upper_rich_gain=r.rich_gain,
                    poor_start=r.poor_start,
                    rich_start=r.rich_start,
                    stable_observed_definition=stable,
                )
            )
cohorts = pd.DataFrame(cohorts)
cohorts.to_csv(out / "cohort_alignment.csv", index=False, float_format="%.3f")
resource = pd.DataFrame(resource)
resource.to_csv(out / "resource_matches.csv", index=False, float_format="%.4f")
coverage = []
associations = []
for (sample, timing, indicator), g in resource.groupby(
    ["sample", "timing", "indicator"]
):
    for region, rr in g.groupby("region"):
        v = rr.dropna(subset=["change"])
        coverage.append(
            dict(
                sample=sample,
                timing=timing,
                indicator=indicator,
                region=region,
                available=len(v),
                possible=len(rr),
                median_change=v.change.median(),
                distinct_changes=v.change.nunique(),
            )
        )
    if sample != "all":
        continue
    for selection, ss in [
        ("all", g),
        ("stable_definitions", g[g.stable_observed_definition]),
    ]:
        v = ss.dropna(subset=["change"])
        # Balanced within each estimate. Adjust for regional means, starting
        # completion in both quintiles, and interval length. Association only.
        x = pd.get_dummies(v.region, drop_first=True, dtype=float)
        z = np.column_stack(
            [np.ones(len(v)), x, v[["poor_start", "rich_start", "years"]]]
        )
        y = v[
            ["change", "upper_gap_change", "upper_poor_gain", "upper_rich_gain"]
        ].to_numpy()
        if (
            len(v) < 15
            or v.region.nunique() < 2
            or v.change.nunique() < 4
            or len(v) - np.linalg.matrix_rank(z) < 8
        ):
            continue
        res = y - z @ np.linalg.lstsq(z, y, rcond=None)[0]
        if (res.std(axis=0) < 1e-8).any():
            continue
        vals = np.corrcoef(res.T)[0, 1:]
        associations.append(
            dict(
                selection=selection,
                timing=timing,
                indicator=indicator,
                n=len(v),
                regions=v.region.nunique(),
                gap_r=vals[0],
                poor_gain_r=vals[1],
                rich_gain_r=vals[2],
            )
        )
pd.DataFrame(coverage).to_csv(out / "coverage.csv", index=False, float_format="%.3f")
pd.DataFrame(associations).to_csv(
    out / "associations.csv", index=False, float_format="%.3f"
)

# Summaries keep matched subsets distinct from the full regional samples.
pairs_summary = []
for (sample, reg, tol), matched in matches.groupby(["sample", "region", "caliper"]):
    frame = upper[upper["sample"] == sample]
    raw_difference = (
        frame[frame.region == regions[0]].gap_change.mean()
        - frame[frame.region == reg].gap_change.mean()
    )
    pairs_summary.append(
        dict(
            sample=sample,
            region=reg,
            caliper=tol,
            pairs=len(matched),
            unmatched_region_mean_difference=raw_difference,
            matched_mean_difference=matched.change_difference.mean(),
            matched_median_difference=matched.change_difference.median(),
            matched_mean_difference_per_decade=matched.difference_per_decade.mean(),
        )
    )
pd.DataFrame(pairs_summary).to_csv(
    out / "starting_level_summary.csv", index=False, float_format="%.3f"
)

timing_summary = []
for (s, reg), g in cohorts.groupby(["sample", "region"]):
    for label, sub in [
        ("all", g),
        ("stable_reported_structure", g[g.stable_observed_definition]),
    ]:
        nominal = sub.dropna(subset=["additional_change"])
        timing_summary.append(
            dict(
                sample=s,
                region=reg,
                restriction=label,
                n_available=len(nominal),
                total=len(sub),
                mean_lower=nominal.lower_change.mean(),
                mean_upper=nominal.upper_change.mean(),
                mean_additional=nominal.additional_change.mean(),
            )
        )
pd.DataFrame(timing_summary).to_csv(
    out / "cohort_summary.csv", index=False, float_format="%.3f"
)


bands = []
for (sample, reg), g in upper.groupby(["sample", "region"]):
    for cut in [50, 60, 70, 80]:
        for side, sel in [
            ("below", g.rich_start < cut),
            ("at_or_above", g.rich_start >= cut),
        ]:
            v = g[sel]
            bands.append(
                dict(
                    sample=sample,
                    region=reg,
                    starting_rich_cut=cut,
                    side=side,
                    n=len(v),
                    widened_over_2=(v.gap_change > 2).sum(),
                    narrowed_over_2=(v.gap_change < -2).sum(),
                    median_gap_change=v.gap_change.median(),
                    codes=" ".join(v.code),
                )
            )
pd.DataFrame(bands).to_csv(
    out / "baseline_sensitivity.csv", index=False, float_format="%.3f"
)
