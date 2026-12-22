"""Summarize paired contrasts at the last pre-shock year and check experiment invariants."""
import csv
from pathlib import Path
import statistics
import math

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"


def main():
    with (OUT / "paired-years.csv").open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    indexed = {(int(r["seed"]), r["arm"], r["regime"], int(r["year"])): r for r in rows}
    assert len(indexed) == len(rows)
    seeds = sorted({key[0] for key in indexed})
    arms = ["observed_geography", "shuffled_farms", "no_spillovers", "shuffled_no_spillovers"]
    regimes = ["local", "federated", "pooled"]
    assert set(indexed) == {(seed, arm, regime, year) for seed in seeds for arm in arms
                            for regime in regimes for year in range(24)}

    def value(seed, arm, regime, year, name):
        return float(indexed[seed, arm, regime, year][name])

    for seed in seeds:
        for year in range(24):
            reference = value(seed, arms[0], "local", year, "aggregate_endowment")
            for arm in arms:
                for regime in regimes:
                    assert math.isclose(
                        value(seed, arm, regime, year, "aggregate_endowment"), reference
                    )
            for actual, no_spill in [(arms[0], arms[2]), (arms[1], arms[3])]:
                for metric in ("net_output", "flood_loss", "local_projects"):
                    assert value(seed, actual, "local", year, metric) == value(
                        seed, no_spill, "local", year, metric
                    )
    aggregates = []
    metrics = ["active_links", "shared_river_links", "within_basin_links", "largest_network",
               "communities_in_network", "local_projects", "flood_loss", "net_output"]
    for arm in arms:
        for regime in regimes:
            summary = {"arm": arm, "regime": regime}
            for metric in metrics:
                summary[metric] = statistics.mean(value(seed, arm, regime, 11, metric) for seed in seeds)
            summary["basin_share_pct"] = (100 * summary["within_basin_links"] / summary["active_links"]
                                           if summary["active_links"] else 0)
            for year in (14, 20):
                pre = summary["active_links"]
                retained = statistics.mean(value(seed, arm, regime, year, "pre_shock_links_retained")
                                           for seed in seeds)
                summary[f"retained_year_{year}_pct"] = 100 * retained / pre if pre else 0
            aggregates.append(summary)

    contrasts = []
    for alternative in arms[1:]:
        for metric in metrics:
            delta = [value(seed, arms[0], "federated", 11, metric) -
                     value(seed, alternative, "federated", 11, metric) for seed in seeds]
            contrasts.append(dict(control=alternative, metric=metric, mean_difference=statistics.mean(delta),
                                  minimum=min(delta), maximum=max(delta),
                                  positive_pairs=sum(x > 0 for x in delta),
                                  negative_pairs=sum(x < 0 for x in delta)))
    for name, data in [("summary.csv", aggregates), ("paired-contrasts.csv", contrasts)]:
        with (OUT / name).open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=data[0])
            writer.writeheader()
            writer.writerows(data)


if __name__ == "__main__":
    main()
