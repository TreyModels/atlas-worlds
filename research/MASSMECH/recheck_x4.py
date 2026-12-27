"""Recheck the November X4 primary specification using the pinned input.

Run with python3 research/MASSMECH/recheck_x4.py from the Atlas checkout.
Requires NumPy and the November commit in the local Git object database.
"""
import csv
import io
import json
import subprocess

import numpy as np

RECORD = (
    "f592baef447a2447d5d9e8242265d895c7eb56c5:"
    "research/records/2026-11-24-masseng-staging-x2/"
)
SEED = 20261125
DRAWS = 4000
COLUMNS = (
    "edu_1991", "edu_1998", "edu_2004",
    "job_1991", "job_1998", "job_2004",
    "out_2004", "out_2018",
)


def read(path):
    return subprocess.check_output(["git", "show", RECORD + path], text=True)


def paired_interval(loss_difference, rng):
    samples = rng.choice(loss_difference, (DRAWS, len(loss_difference)))
    return np.quantile(samples.mean(axis=1), [0.05, 0.95])


def check(rows, archived, reproduce):
    values = np.array([[float(row[key]) for key in COLUMNS] for row in rows])
    education = 2 * values[:, 1] - values[:, 0] - values[:, 2]
    jobs = 2 * values[:, 4] - values[:, 3] - values[:, 5]
    change = values[:, 7] - values[:, 6]
    valid = np.array([row["iso3"] in archived["split"]["validation"] for row in rows])
    train = ~valid

    def standardize(series):
        return (series - series[train].mean()) / series[train].std()

    if reproduce:
        print("Archived implementation")
        score = standardize(education - jobs)
        baseline = values[:, 7]
    else:
        print("Declared specification")
        score = standardize(education) - standardize(jobs)
        baseline = values[:, 6]

    design = np.column_stack([np.ones(len(rows)), score, baseline])
    x, y = design[train], change[train]
    coef = np.linalg.lstsq(x, y, rcond=None)[0]
    predictions = design[valid] @ coef
    if reproduce:
        original = archived["results"]["primary_S_order"]
        assert [row["iso3"] for row, use in zip(rows, valid) if use] == [
            row["iso3"] for row in original["validation"]
        ]
        np.testing.assert_allclose(predictions, [r["pred_model"] for r in original["validation"]])
        np.testing.assert_allclose(coef, original["coef"])

    rng = np.random.default_rng(SEED)
    slopes = []
    for _ in range(DRAWS):
        sample = rng.integers(0, len(y), size=len(y))
        slopes.append(np.linalg.lstsq(x[sample], y[sample], rcond=None)[0][1])
    print("Order coefficient and 90% interval", coef[1], np.quantile(slopes, [0.05, 0.95]))
    observed = change[valid]
    errors = np.abs(predictions - observed)
    print("Model MAE", errors.mean())
    for label, forecast in [("Persistence", 0), ("Pooled trend", y.mean())]:
        benchmark = np.abs(forecast - observed)
        difference = errors - benchmark
        print(label, benchmark.mean(), "MAE difference", difference.mean(),
              paired_interval(difference, rng))

    if not reproduce:
        # Additional diagnostic outside the original decision rule.
        reduced = design[:, [0, 2]]
        fit = np.linalg.lstsq(reduced[train], y, rcond=None)[0]
        benchmark = np.abs(reduced[valid] @ fit - observed)
        difference = errors - benchmark
        print("Baseline only", benchmark.mean(), "MAE difference", difference.mean(),
              paired_interval(difference, np.random.default_rng(SEED)))


if __name__ == "__main__":
    archive = json.loads(read("results_x4.json"))
    panel = csv.DictReader(io.StringIO(read("x4_input/x4_panel.csv")))
    rows = sorted((r for r in panel if all(r[k] for k in COLUMNS)), key=lambda r: r["iso3"])
    print("Complete cases", len(rows))
    print("Exact dates", sum(all(r[k + "_year_used"] == k[-4:] for k in COLUMNS) for r in rows))
    print("Baseline after 2004", sum(int(r["out_2004_year_used"]) > 2004 for r in rows))
    check(rows, archive, reproduce=True)
    check(rows, archive, reproduce=False)
