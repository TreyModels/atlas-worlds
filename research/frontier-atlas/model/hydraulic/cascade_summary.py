"""Check matched runs and produce contrasts for the consolidation experiment."""
import csv
from collections import defaultdict
from itertools import product
from statistics import mean

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from cascade_experiment import OUT, REGIONS, SUCCESSION_DELAY, write


def read(region, kind):
    with (OUT / f"{region}-{kind}.csv").open(newline="") as handle:
        return list(csv.DictReader(handle))


def metric(row, key):
    if key == "unified":
        return int(int(row["first_unified"]) > 0)
    if key in ("rapid", "qin_like", "retained_after_succession"):
        return int(row[key] in ("True", "1"))
    return int(row[key])


def main():
    rows = [row for region in REGIONS for row in read(region, "endpoints")]
    path = [row for region in REGIONS for row in read(region, "trajectories")]
    scenarios = defaultdict(dict)
    for row in rows:
        key = (row["region"], int(row["starting_states"]), int(row["seed"]))
        factors = tuple(int(row[k]) for k in ("reinvest", "coalition", "natural_shocks"))
        assert factors not in scenarios[key]
        scenarios[key][factors] = row
        assert 1 <= int(row["final_states"]) <= 12
        assert int(row["whole_absorptions"]) <= int(row["territorial_gains"]) <= int(row["challenges"])
        if int(row["succession_year"]):
            assert int(row["succession_year"]) == int(row["first_unified"]) + SUCCESSION_DELAY
        assert row["retained_after_succession"] == "False" or row["succession_assessable"] == "True"
    assert all(len(group) == 8 for group in scenarios.values())
    contrasts = []
    for region, count in product(REGIONS, (2, 7)):
        matching = [group for key, group in scenarios.items() if key[:2] == (region, count)]
        for index, label in enumerate(("reinvest", "coalition", "natural_shocks")):
            for other in product((0, 1), repeat=2):
                a, b = list(other), list(other)
                a.insert(index, 1)
                b.insert(index, 0)
                for key in ("unified", "qin_like", "whole_absorptions", "breakaways", "territorial_gains",
                            "follow_on_gains_25_years", "retained_after_succession"):
                    pairs = [(g[tuple(a)], g[tuple(b)]) for g in matching]
                    pairs = [(x, y) for x, y in pairs if key not in x or (x[key] and y[key])]
                    deltas = [metric(x, key) - metric(y, key) for x, y in pairs]
                    contrasts.append(dict(region=region, starting_states=count, lever=label,
                                          on="".join(map(str, a)), off="".join(map(str, b)),
                                          metric=key, paired_draws=len(deltas),
                                          mean_difference=mean(deltas) if deltas else "",
                                          positive=sum(d>0 for d in deltas), negative=sum(d<0 for d in deltas)))
    write(OUT / "paired-contrasts.csv", contrasts)
    fig, axes = plt.subplots(2, 2, sharex=True, sharey=True, figsize=(11, 8), layout="constrained")
    for col, region in enumerate(REGIONS):
        for i, count in enumerate((2, 7)):
            ax = axes[i, col]
            for reinvest, coalition, natural, label in [
                (0, 1, 1, "No reinvestment"), (1, 0, 1, "No coalition"),
                (1, 1, 0, "No natural shocks"), (1, 1, 1, "All mechanisms")
            ]:
                subset = [r for r in path if (r["region"], int(r["starting_states"]),
                          int(r["reinvest"]), int(r["coalition"]), int(r["natural_shocks"])) ==
                          (region, count, reinvest, coalition, natural)]
                ax.plot([int(r["year"]) for r in subset], [float(r["mean_states"]) for r in subset],
                        label=label)
            ax.set(title=f"{region.title()} · {count} starting states",
                   ylabel="Mean number of states", xlabel="Synthetic year")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=2, loc="outside lower center", frameon=False)
    fig.savefig(OUT / "consolidation.png", dpi=170)
    timing, axes = plt.subplots(2, 2, sharex=True, sharey=True, figsize=(11, 8), layout="constrained")
    years = np.arange(0, 401)
    for col, region in enumerate(REGIONS):
        for i, count in enumerate((2, 7)):
            ax = axes[i, col]
            for reinvest, coalition, natural, label in [
                (0, 1, 1, "No reinvestment"), (1, 0, 1, "No coalition"),
                (1, 1, 0, "No natural shocks"), (1, 1, 1, "All mechanisms")
            ]:
                bucket = [int(r["first_unified"]) for r in rows if (r["region"],
                          int(r["starting_states"]), int(r["reinvest"]), int(r["coalition"]),
                          int(r["natural_shocks"])) == (region, count, reinvest, coalition, natural)]
                observed = np.array(bucket)
                line = ((observed[:, None] > 0) & (observed[:, None] <= years)).mean(axis=0)
                ax.step(years, line, label=label, where="post")
            ax.set(title=f"{region.title()} · {count} starting states",
                   ylabel="Share ever unified", xlabel="Synthetic year", ylim=(0, 1.02))
    handles, labels = axes[0, 0].get_legend_handles_labels()
    timing.legend(handles, labels, ncol=2, loc="outside lower center", frameon=False)
    timing.savefig(OUT / "first-consolidation.png", dpi=170)
    print(f"Verified {len(rows):,} trajectories and {len(contrasts)} matched comparisons")

if __name__ == "__main__":
    main()
