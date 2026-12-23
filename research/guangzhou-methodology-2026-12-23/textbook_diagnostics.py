"""Descriptive regional sensitivity and paired placement-gap precision checks.

Uses only archived synthetic outputs. No model or calibration changes.
Run from any directory with ATLAS_MODEL_REPO set to the frozen model checkout.
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RESEARCH = Path(os.environ.get("ATLAS_MODEL_REPO", str(Path.home() / "code/atlas-of-education"))) / "research"

sweep = pd.read_csv(RESEARCH / "guangzhou-revision-2.6/rev26_results_0_20480.csv")
accepted = (sweep.rev26_accepted4 == 1) & (sweep.local_demand < 0.9)
inputs = sweep[[column for column in sweep if column.startswith("in_")]]
distances = {}
for column in inputs:
    retained = np.sort(inputs.loc[accepted, column])
    rejected = np.sort(inputs.loc[~accepted, column])
    points = np.sort(np.concatenate([retained, rejected]))
    retained_cdf = np.searchsorted(retained, points, side="right") / len(retained)
    rejected_cdf = np.searchsorted(rejected, points, side="right") / len(rejected)
    distances[column.removeprefix("in_")] = float(np.max(np.abs(retained_cdf - rejected_cdf)))

def correlations(frame):
    matrix = frame.corr()
    return {
        left.removeprefix("in_") + "/" + right.removeprefix("in_"): float(matrix.loc[left, right])
        for left in matrix for right in matrix if left < right
    }

def paired_precision(filename, arm):
    rows = pd.read_csv(RESEARCH / "guangzhou-final" / filename)
    rows["baseline"] = 100 * (rows.base_rich40 - rows.base_poor40)
    rows["alternative"] = 100 * (rows[f"{arm}_rich40"] - rows[f"{arm}_poor40"])
    rows["contrast"] = rows.baseline - rows.alternative
    settings = []
    for draw, group in rows.groupby("draw"):
        correlation = group.baseline.corr(group.alternative)
        variance_ratio = group.contrast.var() / (group.baseline.var() + group.alternative.var())
        settings.append({
            "draw": int(draw),
            "replicates": len(group),
            "mean_gap_contrast_pp": float(group.contrast.mean()),
            "mcse_pp": float(group.contrast.std() / np.sqrt(len(group))),
            "paired_correlation": float(correlation),
            "paired_to_independent_variance_ratio": float(variance_ratio),
        })
    return {
        "settings": settings,
        "median_mcse_pp": float(np.median([setting["mcse_pp"] for setting in settings])),
        "median_paired_correlation": float(np.median([setting["paired_correlation"] for setting in settings])),
        "negative_correlations": sum(setting["paired_correlation"] < 0 for setting in settings),
        "median_variance_ratio": float(np.median([setting["paired_to_independent_variance_ratio"] for setting in settings])),
    }

out = {
    "retained": int(accepted.sum()),
    "rejected": int((~accepted).sum()),
    "marginal_cdf_distances": distances,
    "correlations_all": correlations(inputs),
    "correlations_retained": correlations(inputs[accepted]),
    "restriction_removal": paired_precision("final_repeat_ban.csv", "nored"),
    "delayed_boarding": paired_precision("final_repeat_full.csv", "boardlag"),
}

(HERE / "textbook_diagnostics.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
print("Retained/rejected:", out["retained"], out["rejected"])
print("Largest CDF distances:", sorted(distances.items(), key=lambda item: -item[1])[:5])
for key in ("restriction_removal", "delayed_boarding"):
    print(key, {name: value for name, value in out[key].items() if name != "settings"})
