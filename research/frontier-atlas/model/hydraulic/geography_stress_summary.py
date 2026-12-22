"""Summarize and check the out-of-seed geographic stress cases."""
import csv
from itertools import product

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from geography_stress import CASES, OUT, REGIONS, write

PROFILES = ("concentrated", "distributed")


def main():
    results, index = [], {}
    for region in REGIONS:
        with (OUT / f"{region}.csv").open(newline="") as handle:
            results.extend(csv.DictReader(handle))
    for row in results:
        key = row["region"], row["case"], row["profile"], int(row["seed"])
        assert key not in index
        assert int(row["start"]) == CASES[row["case"]][0]
        index[key] = row
    seeds = sorted({key[-1] for key in index})
    assert len(seeds) > 0 and min(seeds) >= 1007
    assert set(index) == set(product(REGIONS, CASES, PROFILES, seeds))
    summary = []
    for case, profile in product(CASES, PROFILES):
        region_pairs = {r: [index[r,case,profile,s] for s in seeds] for r in REGIONS}
        metrics = {}
        for r, rows in region_pairs.items():
            first = np.array([int(row["first_unified"]) for row in rows])
            final = np.array([int(row["final_states"]) for row in rows])
            metrics[r] = (first, final)
        for r, (first, final) in metrics.items():
            summary.append(dict(region=r, case=case, profile=profile, draws=len(seeds),
                                unified_by_250="" if CASES[case][0]==1 else int(sum((first>0)&(first<=250))),
                                ending_unified=int(sum(final==1)), mean_final_states=float(final.mean())))
    write(OUT/"summary.csv", summary)
    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(12, 6), layout="constrained")
    labels = [x.replace("_", " ").capitalize() for x in CASES]
    y = np.arange(len(labels))
    for ax, profile in zip(axes, PROFILES):
        for i, region in enumerate(REGIONS):
            cells = [r for r in summary if r["region"]==region and r["profile"]==profile]
            ax.barh(y+.18*(2*i-1), [r["ending_unified"] for r in cells], height=.30,
                    label=region.title())
        ax.set(title=profile.capitalize()+" pressure", yticks=y, yticklabels=labels,
               xlim=(0,len(seeds)), xlabel=f"Unified at end of run (of {len(seeds)})")
    axes[0].invert_yaxis()
    axes[1].legend(frameon=False)
    fig.savefig(OUT/"stress-results.png",dpi=170)
    print(f"Verified {len(results)} trajectories across {len(seeds)} new paired seeds")


if __name__ == "__main__":
    main()
