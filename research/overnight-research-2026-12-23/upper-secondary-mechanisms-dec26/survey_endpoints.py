"""Check sensitivity to ending before 2020. Run with the UIS November 2026 SDG ZIP path."""

import sys
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
old = pd.read_csv(out.parent / "global-history-dec26/wealth_pairs.csv").query(
    "sample=='all'"
)
systems = old.code.unique()
regions = pd.read_csv(out / "stage_comparison.csv").set_index("code").region.to_dict()
ids = [f"CR.{s}.Q{q}" for s in [1, 2, 3] for q in [1, 5]]
with ZipFile(sys.argv[1]) as archive, archive.open("SDG_DATA_NATIONAL.csv") as f:
    pieces = pd.read_csv(
        f, chunksize=200000, usecols=["COUNTRY_ID", "YEAR", "INDICATOR_ID", "VALUE"]
    )
    selected = pd.concat(
        [p[p.COUNTRY_ID.isin(systems) & p.INDICATOR_ID.isin(ids)] for p in pieces]
    )
panel = selected.pivot(
    index=["COUNTRY_ID", "YEAR"], columns="INDICATOR_ID", values="VALUE"
).dropna()
records = []
for code, g in panel.groupby(level=0):
    g = g.droplevel(0)
    for last in [2019, 2024]:
        dates = [
            (a, b)
            for a in g.index
            if 2000 <= a <= 2010
            for b in g.index
            if 2015 <= b <= last and b - a >= 10
        ]
        if not dates:
            continue
        a, b = min(
            dates,
            key=lambda years: (
                abs(years[0] - 2005) + abs(years[1] - 2020),
                abs(years[0] - 2005),
                *years,
            ),
        )
        for s, stage in enumerate(["primary", "lower_secondary", "upper_secondary"], 1):
            poorer, richer = ids[2 * (s - 1) : 2 * s]
            gap = g[richer] - g[poorer]
            records.append(
                dict(
                    code=code,
                    region=regions.get(code, "Other sampled regions"),
                    last=last,
                    start=a,
                    end=b,
                    stage=stage,
                    change=gap[b] - gap[a],
                )
            )
data = pd.DataFrame(records)
rep = data[data["last"] == 2024].merge(
    old, on=["code", "start", "end", "stage"], validate="one_to_one"
)
assert len(rep) == len(old) and np.allclose(rep.change, rep.gap_change, atol=0.00006)
data.to_csv(out / "endpoint_pairs.csv", index=False, float_format="%.3f")
common = set(data.loc[data["last"] == 2019, "code"])
rows = []
for sample, d in [
    ("available", data),
    ("common_systems", data[data.code.isin(common)]),
]:
    for (last, region), g in list(d.groupby(["last", "region"])) + [
        ((k, "All sampled systems"), v) for k, v in d.groupby("last")
    ]:
        stage = g.pivot(index="code", columns="stage", values="change")
        contrast = stage.upper_secondary - stage.primary
        rows.append(
            dict(
                sample=sample,
                last=last,
                region=region,
                systems=len(stage),
                median_primary=stage.primary.median(),
                median_lower=stage.lower_secondary.median(),
                median_upper=stage.upper_secondary.median(),
                median_paired_upper_minus_primary=contrast.median(),
                upper_minus_primary_positive=(contrast > 0).sum(),
            )
        )
pd.DataFrame(rows).to_csv(
    out / "endpoint_sensitivity.csv", index=False, float_format="%.3f"
)
