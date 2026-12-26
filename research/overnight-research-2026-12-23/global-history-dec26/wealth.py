"""Compare the wealthiest and poorest fifths in repeated UIS household surveys."""

import re
import sys
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
archive = Path(sys.argv[1]) / "comparative-transitions-dec26/sdg202611.zip"
indicators = [f"CR.{stage}.Q{quintile}" for stage in [1, 2, 3] for quintile in [1, 5]]


def subset(z, member):
    with z.open(member) as f:
        return pd.concat(
            [
                c[c.INDICATOR_ID.isin(indicators)]
                for c in pd.read_csv(f, chunksize=150000, low_memory=False)
            ]
        )


with ZipFile(archive) as z:
    data = subset(z, "SDG_DATA_NATIONAL.csv")
    meta = subset(z, "SDG_METADATA.csv")
keys = ["COUNTRY_ID", "YEAR", "INDICATOR_ID"]
notes = meta[meta.TYPE.eq("Source:Data sources")][keys + ["METADATA"]].drop_duplicates()
data = data.merge(notes, how="left", on=keys, validate="one_to_one")
assert data.VALUE.dropna().between(0, 100).all()
values = data.pivot(index=keys[:2], columns=keys[2], values="VALUE").dropna()


def family(note):
    match = re.search(r"\b(DHS|MICS|EU-SILC|PNAD|ENAHO|LFS)\b", str(note), re.I)
    return match.group().upper() if match else None


families = data.assign(family=data.METADATA.map(family)).pivot(
    index=keys[:2], columns=keys[2], values="family"
)
values["family"] = families.apply(
    lambda r: r.iloc[0] if r.notna().all() and r.nunique() == 1 else None, axis=1
)
notes = data.pivot(index=keys[:2], columns=keys[2], values="METADATA")
values["source"] = notes["CR.1.Q1"]
values["same_description_all_cells"] = notes.apply(
    lambda r: r.notna().all() and r.nunique() == 1, axis=1
)
levels = {1: "primary", 2: "lower_secondary", 3: "upper_secondary"}
sample = []
for code, group in values.reset_index().groupby("COUNTRY_ID"):
    early = group[group.YEAR.between(2000, 2010)]
    late = group[group.YEAR.between(2015, 2024)]
    for same in [False, True]:
        eligible = [
            (a, b)
            for _, a in early.iterrows()
            for _, b in late.iterrows()
            if b.YEAR - a.YEAR >= 10
            and (not same or (pd.notna(a.family) and a.family == b.family))
        ]
        if not eligible:
            continue
        a, b = min(
            eligible,
            key=lambda pair: (
                abs(pair[0].YEAR - 2005) + abs(pair[1].YEAR - 2020),
                abs(pair[0].YEAR - 2005),
                pair[0].YEAR,
                pair[1].YEAR,
            ),
        )
        for n, name in levels.items():
            p, r = f"CR.{n}.Q1", f"CR.{n}.Q5"
            sample.append(
                dict(
                    code=code,
                    sample="same_family" if same else "all",
                    stage=name,
                    start=a.YEAR,
                    end=b.YEAR,
                    source_start=a.source,
                    source_end=b.source,
                    uniform_notes_start=a.same_description_all_cells,
                    uniform_notes_end=b.same_description_all_cells,
                    family_start=a.family,
                    family_end=b.family,
                    poor_start=a[p],
                    poor_end=b[p],
                    rich_start=a[r],
                    rich_end=b[r],
                    poor_gain=b[p] - a[p],
                    rich_gain=b[r] - a[r],
                    gap_change=(b[r] - b[p]) - (a[r] - a[p]),
                )
            )
rows = pd.DataFrame(sample)
rows.to_csv(out / "wealth_pairs.csv", index=False, float_format="%.4f")
stats = []
for (selection, stage), g in rows.groupby(["sample", "stage"]):
    for threshold in [0, 2, 5]:
        pg, rg = g.poor_gain, g.rich_gain
        stats.append(
            dict(
                sample=selection,
                stage=stage,
                threshold=threshold,
                n=len(g),
                mean_poor_gain=pg.mean(),
                mean_rich_gain=rg.mean(),
                median_gap_start=(g.rich_start - g.poor_start).median(),
                median_gap_end=(g.rich_end - g.poor_end).median(),
                median_gap_change=g.gap_change.median(),
                gap_narrowed=(g.gap_change < -threshold).sum(),
                gap_widened=(g.gap_change > threshold).sum(),
                rich_up_poor_down=((rg > threshold) & (pg < -threshold)).sum(),
                poor_up_rich_down=((pg > threshold) & (rg < -threshold)).sum(),
                both_up=((pg > threshold) & (rg > threshold)).sum(),
                both_down=((pg < -threshold) & (rg < -threshold)).sum(),
                either_flat=((pg.abs() <= threshold) | (rg.abs() <= threshold)).sum(),
            )
        )
pd.DataFrame(stats).to_csv(out / "wealth_summary.csv", index=False, float_format="%.3f")

# Compare absolute gains with the share of the initial distance to 100 closed.
# Restrict both groups to the same headroom criterion to avoid tiny denominators.
headroom = []
for (selection, stage), group in rows.groupby(["sample", "stage"]):
    for minimum in [5, 10, 20]:
        g = group[
            (100 - group.rich_start >= minimum) & (100 - group.poor_start >= minimum)
        ]
        pg = g.poor_gain / (100 - g.poor_start)
        rg = g.rich_gain / (100 - g.rich_start)
        headroom.append(
            dict(
                sample=selection,
                stage=stage,
                min_headroom=minimum,
                n=len(g),
                median_poor_gain=g.poor_gain.median(),
                median_rich_gain=g.rich_gain.median(),
                median_gap_change=g.gap_change.median(),
                median_poor_fraction=pg.median(),
                median_rich_fraction=rg.median(),
                median_poor_minus_rich_fraction=(pg - rg).median(),
            )
        )
pd.DataFrame(headroom).to_csv(
    out / "wealth_headroom.csv", index=False, float_format="%.4f"
)

joint = []
for selection, g in rows.groupby("sample"):
    wide = g.pivot(index="code", columns="stage", values="gap_change")
    for cut in [0, 2, 5]:
        joint.append(
            dict(
                sample=selection,
                threshold=cut,
                n=len(wide),
                primary_narrowed_upper_widened=(
                    (wide.primary < -cut) & (wide.upper_secondary > cut)
                ).sum(),
                primary_widened_upper_narrowed=(
                    (wide.primary > cut) & (wide.upper_secondary < -cut)
                ).sum(),
            )
        )
pd.DataFrame(joint).to_csv(out / "wealth_joint.csv", index=False)

regions = [
    "Eastern Asia",
    "South-Eastern Asia",
    "Southern Asia",
    "Central Asia",
    "Western Asia",
    "Northern Africa",
    "Sub-Saharan Africa",
    "Europe",
    "Northern America",
    "Oceania",
    "Latin America and the Caribbean",
]
with ZipFile(archive) as z:
    members = pd.read_csv(z.open("SDG_REGION.csv"))
members["region"] = members.REGION_ID.str.removeprefix("SDG: ")
members = members[
    members.region.isin(regions) & members.REGION_ID.str.startswith("SDG: ")
][["COUNTRY_ID", "region"]]
geo = rows.merge(
    members, left_on="code", right_on="COUNTRY_ID", how="left", validate="many_to_one"
)
assert geo.region.notna().all()
geo.groupby(["sample", "stage", "region"]).agg(
    systems=("code", "size"),
    median_gap_change=("gap_change", "median"),
    mean_poor_gain=("poor_gain", "mean"),
    mean_rich_gain=("rich_gain", "mean"),
).to_csv(out / "wealth_regions.csv", float_format="%.3f")
contrast = []
rng = np.random.default_rng(20261226)
for selection, g in rows.groupby("sample"):
    wide = g.pivot(index="code", columns="stage", values="gap_change")
    diff = (wide.upper_secondary - wide.primary).to_numpy()
    boot = np.median(rng.choice(diff, (5000, len(diff)), replace=True), axis=1)
    contrast.append(
        dict(
            sample=selection,
            n=len(diff),
            upper_minus_primary_median=np.median(diff),
            systems_positive=(diff > 0).sum(),
            resample_p025=np.quantile(boot, 0.025),
            resample_p975=np.quantile(boot, 0.975),
        )
    )
pd.DataFrame(contrast).to_csv(
    out / "wealth_stage_contrast.csv", index=False, float_format="%.3f"
)
