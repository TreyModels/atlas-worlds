"""Usage: python history.py RAW_DIRECTORY. See inputs.json for source vintages."""

import json
import sys
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import pymupdf

out = Path(__file__).resolve().parent
raw = Path(sys.argv[1])
panel_path = raw / "education-onset/history/LeeLee_v1.dta"
pdf_path = raw / "global-history-dec26/enroll_source.pdf"
gdp_path = (
    raw / "historical/anchors/gdp-per-capita-maddison-project-database-2026-12-23.csv"
)
codes_path = out.parent / "education-onset/history/episodes.csv"
codes = pd.read_csv(codes_path)[["country", "code"]].drop_duplicates()
panel = (
    pd.read_stata(panel_path).query("sex == 'MF'").merge(codes, validate="many_to_one")
)
panel["year"] = panel.year.astype(int)
levels = ["pri", "sec", "ter"]


# Reassign the economic "Advanced Economies" category to geography before comparisons.
def geography(country, original):
    if country in ["Australia", "New Zealand", "Fiji"]:
        return "Oceania"
    if country in ["USA", "Canada"]:
        return "Northern America"
    if country in ["China", "Hong Kong, China", "Japan", "Republic of Korea", "Taiwan"]:
        return "Eastern Asia"
    if country in [
        "Afghanistan",
        "Bangladesh",
        "India",
        "Nepal",
        "Pakistan",
        "Sri Lanka",
    ]:
        return "Southern Asia"
    if original == "Asia and the Pacific":
        return "South-eastern Asia"
    if country == "Turkey":
        return "Middle East and North Africa"
    if original in ["Advanced Economies", "Eastern Europe"] or country == "Malta":
        return "Europe"
    return str(original)


panel["region"] = [geography(c, r) for c, r in zip(panel.country, panel.region_code)]
panel[["country", "code", "region"]].drop_duplicates().to_csv(
    out / "historical_membership.csv", index=False
)

# The authors give a source chart for each five-year cell. Read the first token in
# each of the three total-enrolment columns; Estab. means institutional existence.
source_rows = []
with pymupdf.open(pdf_path) as doc:
    for page in doc:
        words = page.get_text("words", sort=True)
        dates = [
            w
            for w in words
            if 100 < w[0] < 125
            and w[4].isdigit()
            and len(w[4]) == 4
            and 1820 <= int(w[4]) <= 2010
        ]
        for date in dates:
            row = sorted(
                (w for w in words if abs(w[1] - date[1]) < 1), key=lambda w: w[0]
            )
            country = " ".join(w[4] for w in row if w[0] < date[0] - 0.5)
            for stage, left in zip(levels, [133, 195, 256]):
                lead = [w[4] for w in row if abs(w[0] - left) < 1]
                assert len(lead) <= 1
                source_rows.append(
                    (country, int(date[4]), stage, lead[0] if lead else "blank")
                )
sources = pd.DataFrame(
    source_rows, columns=["country", "year", "stage", "source_token"]
)
long = panel.melt(
    id_vars=["country", "code", "year", "region"],
    value_vars=levels,
    var_name="stage",
    value_name="enrolment",
)
long = long.merge(sources, how="outer", validate="one_to_one", indicator=True)
assert long._merge.eq("both").all() and len(long) == 111 * 39 * 3
long["named"] = ~long.source_token.isin(["Estab.", "blank"])
long = long.drop(columns="_merge")
long.to_csv(out / "historical_cells.csv", index=False, float_format="%.5f")

regional = []
for region, data in [("All systems", long), *long.groupby("region")]:
    for (year, stage), group in data.groupby(["year", "stage"]):
        valid = group.dropna(subset=["enrolment"])
        named = valid[valid.named]
        regional.append(
            dict(
                region=region,
                year=year,
                stage=stage,
                n=len(valid),
                named_n=len(named),
                median=valid.enrolment.median(),
                named_median=named.enrolment.median(),
                at50=(valid.enrolment >= 50).sum(),
                named_at50=(named.enrolment >= 50).sum(),
            )
        )
pd.DataFrame(regional).to_csv(
    out / "regional_history.csv", index=False, float_format="%.3f"
)

# Income ranks are set at baseline, once per period, before selecting stages.
gdp = pd.read_csv(gdp_path).rename(
    columns={"Code": "code", "Year": "year", "GDP per capita": "gdp"}
)


def stratify(frame, year):
    income = gdp.loc[gdp.year.eq(year), ["code", "gdp"]].dropna()
    matched = frame.merge(income, on="code", validate="many_to_one")
    per = matched[["code", "gdp"]].drop_duplicates()
    per["income_group"] = pd.qcut(per.gdp, 3, labels=["bottom", "middle", "top"])
    return matched.merge(
        per[["code", "income_group"]], on="code", validate="many_to_one"
    )


series = []
for start, end in [(1870, 1910), (1910, 1950), (1950, 1980), (1980, 2010)]:
    keys = ["region", "code", "stage"]
    a = long[long.year == start].set_index(keys)
    b = long[long.year == end].set_index(keys)
    pairs = pd.DataFrame(
        {"initial": a.enrolment, "final": b.enrolment, "named_both": a.named & b.named}
    ).dropna()
    pairs = stratify(pairs.reset_index(), start)
    series.append(pairs.assign(start=start, end=end, measure="historical_enrolment"))

# Contemporary series use modelled primary/lower/upper completion plus tertiary GER.
prior = out.parent / "seven-systems-dec26"
completion = pd.read_csv(prior / "matched_stage_systems.csv").rename(
    columns={"COUNTRY_ID": "code"}
)
university = pd.read_csv(prior / "tertiary_matched_systems.csv").rename(
    columns={"COUNTRY_ID": "code"}
)
modern = []
for stage in ["primary_completion", "lower_completion", "upper_completion"]:
    q = completion[["code", "2000_" + stage, "2020_" + stage]].copy()
    q.columns = ["code", "initial", "final"]
    modern.append(q.assign(stage=stage, measure="modern_completion"))
q = university[["code", "2000", "2020"]].copy()
q.columns = ["code", "initial", "final"]
modern.append(q.assign(stage="tertiary_GER", measure="modern_GER"))
series.append(
    stratify(pd.concat(modern, ignore_index=True), 2000).assign(start=2000, end=2020)
)
pairs = pd.concat(series, ignore_index=True)
pairs["gain"] = pairs.final - pairs.initial
pairs.to_csv(out / "income_pairs.csv", index=False, float_format="%.5f")
stats = []
for (start, end, stage, measure), group in pairs.groupby(
    ["start", "end", "stage", "measure"]
):
    samples = [("all", group)]
    if measure == "historical_enrolment":
        samples.append(("named_both", group[group.named_both.eq(True)]))
    for sample, sub in samples:
        for label, g in sub.groupby("income_group", observed=True):
            stats.append(
                dict(
                    start=start,
                    end=end,
                    stage=stage,
                    measure=measure,
                    sample=sample,
                    income_group=label,
                    n=len(g),
                    mean_initial=g.initial.mean(),
                    mean_final=g.final.mean(),
                    mean_gain=g.gain.mean(),
                    median_gain=g.gain.median(),
                    fell_2pp=(g.gain < -2).sum(),
                )
            )
pd.DataFrame(stats).to_csv(out / "income_growth.csv", index=False, float_format="%.3f")
inputs = {
    str(p.relative_to(raw)): hashlib.sha256(p.read_bytes()).hexdigest()
    for p in (panel_path, pdf_path, gdp_path)
}
(out / "historical_hashes.json").write_text(json.dumps(inputs, indent=2) + "\n")

# Empirical speed at different levels of participation. Use disjoint decades.
decades = long[(long.year >= 1870) & long.year.mod(10).eq(0)].copy()
keys = ["code", "stage", "year"]
later = decades[keys + ["enrolment", "named"]].copy()
later["year"] -= 10
deltas = decades.merge(
    later, on=keys, suffixes=("_initial", "_final"), validate="one_to_one"
)
deltas = deltas.dropna(subset=["enrolment_initial", "enrolment_final"])
deltas["gain"] = deltas.enrolment_final - deltas.enrolment_initial
deltas["initial_band"] = pd.cut(
    deltas.enrolment_initial,
    bins=[-np.inf, 20, 40, 60, 80, 100, np.inf],
    right=False,
    labels=["under 20", "20-39", "40-59", "60-79", "80-99", "100+"],
)
bands = []
for sample, g in [
    ("reconstruction", deltas),
    ("named_both", deltas[deltas.named_initial & deltas.named_final]),
]:
    for (stage, band), cells in g.groupby(["stage", "initial_band"], observed=True):
        bands.append(
            dict(
                sample=sample,
                stage=stage,
                initial_band=band,
                decades=len(cells),
                systems=cells.code.nunique(),
                median_gain=cells.gain.median(),
                gain_p25=cells.gain.quantile(0.25),
                gain_p75=cells.gain.quantile(0.75),
            )
        )
pd.DataFrame(bands).to_csv(
    out / "decade_growth_by_level.csv", index=False, float_format="%.3f"
)
