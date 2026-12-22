"""Validate the matched runs and visualize the first 50 years after accession."""
import csv
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from control_experiment import MODES, OUT, PROFILES, REGIONS, TARGET, WINDOW


def read(file):
    with (OUT / file).open(newline="") as handle:
        return list(csv.DictReader(handle))


def main():
    endpoints = read("endpoints.csv")
    summary = read("summary.csv")
    trajectories = read("checkpoints.csv")
    years = max(int(r["year"]) for r in trajectories)
    matrix, groups = defaultdict(dict), defaultdict(list)
    for row in endpoints:
        matrix[row["region"], row["profile"], row["seed"]][row["mode"]] = row
    assert len(endpoints) == len(matrix) * len(MODES)
    for arms in matrix.values():
        assert set(arms) == set(MODES)
        assert len({r["flood_years"] for r in arms.values()}) == 1
        assert len({r["pandemic_years"] for r in arms.values()}) == 1
        assert float(arms["hard_instant"]["mean_local_share"]) == 0
    events = read("accessions.csv")
    for e in events:
        assert int(e["year"]) <= years
        if e["integration_year"] != "0":
            assert int(e["integration_year"]) - int(e["year"]) >= 5
        for age in (1, 5, 10, 20, 50):
            if e[f"tax_share_y{age}"]:
                assert 0 <= float(e[f"tax_share_y{age}"]) <= 1
                assert float(e[f"gross_tax_y{age}"]) > 0
        groups[e["region"], e["profile"], e["mode"]].append(e)
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), sharey=True, layout="constrained")
    colors = ["#4b785f", "#c98c3e", "#985441", "#d0bab4"]
    for region_index, region in enumerate(REGIONS):
        for i, profile in enumerate(PROFILES):
            ax = axes[i, region_index]
            for j, mode in enumerate(MODES):
                record = next(s for s in summary if (s["region"], s["profile"], s["mode"]) == (region, profile, mode))
                matching = groups[region, profile, mode]
                assert len(matching) == int(record["conquests"])
                assert sum(int(e["year"]) <= years-WINDOW for e in matching) == int(record["eligible_50_years"])
                denominator = int(record["eligible_50_years"])
                quantities = [int(record[k]) for k in ("retained_and_integrated_by_50",
                    "retained_without_integration_by_50", "reversed_by_50", "reversed_after_integration")]
                quantities[2] -= quantities[3]
                assert sum(quantities) == denominator
                offset = 0
                for k, count in enumerate(quantities):
                    share = 100 * count / denominator if denominator else 0
                    ax.bar(j, share, bottom=offset, width=.68, color=colors[k])
                    if share >= 8:
                        ax.text(j, offset+share/2, f"{share:.0f}%", ha="center", va="center", fontsize=9)
                    offset += share
                ax.text(j, 104, f"n={denominator}", ha="center", fontsize=9)
            ax.set(ylim=(0, 110), title=f"{region.title()} · {profile} pressure",
                   xticks=np.arange(3), xticklabels=["Hard instant", "Hard gradual", "Overlap"],
                   ylabel="Share of accessions with 50-year follow-up (%)")
    fig.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in colors],
               ["Integrated and held", "Held without integration", "Lost before integration",
                "Lost after integration"], ncol=2, loc="outside lower center", frameon=False)
    fig.savefig(OUT / "accession-outcomes.png", dpi=170)
    print(f"Verified {len(endpoints)} matched runs and {len(events)} accession episodes")

if __name__ == "__main__":
    main()
