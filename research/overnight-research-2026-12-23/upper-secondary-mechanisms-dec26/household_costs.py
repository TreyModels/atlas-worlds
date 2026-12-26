"""Decode CEPALSTAT indicator 5729. Argument is the path to the downloaded JSON."""

import json
from pathlib import Path
import sys
import pandas as pd

out = Path(__file__).resolve().parent
body = json.loads(Path(sys.argv[1]).read_text())["body"]
d = pd.DataFrame(body["data"])
for dimension in body["dimensions"]:
    lookup = {m["id"]: m["name"] for m in dimension["members"]}
    d[dimension["name"]] = d["dim_" + str(dimension["id"])].map(lookup)
d = d[
    (d["Geographical area"] == "National")
    & (d["educational level expenditure"] == "Secondary education")
]
d = d[d.Quintile.isin(["Quintile 1", "Quintile 5"])].copy()
d["value"] = pd.to_numeric(d.value, errors="raise")
p = (
    d.pivot(index=["iso3", "Years__ESTANDAR"], columns="Quintile", values="value")
    .rename_axis(index=["code", "budget_year"], columns=None)
    .rename(
        columns={
            "Quintile 1": "bottom_income_pct_budget",
            "Quintile 5": "top_income_pct_budget",
        }
    )
    .reset_index()
)
upper = pd.read_csv(out.parent / "global-history-dec26/wealth_pairs.csv").query(
    "sample=='all' and stage=='upper_secondary'"
)
p.merge(
    upper[["code", "start", "end", "gap_change"]],
    how="left",
    on="code",
    validate="many_to_one",
).to_csv(out / "latin_household_budget_shares.csv", index=False, float_format="%.4f")
