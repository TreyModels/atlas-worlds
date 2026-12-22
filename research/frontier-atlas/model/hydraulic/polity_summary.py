"""Verify paired political runs and report endpoint and factorial contrasts."""
import csv
from collections import defaultdict
from itertools import product
from statistics import mean

from polity_experiment import ARMS, DISTRICTS, OUTPUT, PERIODS, REGIONS, write


def read(name):
    with (OUTPUT / name).open(newline="") as handle:
        return list(csv.DictReader(handle))


def main():
    endpoints = read("endpoints.csv")
    seeds = sorted({int(row["seed"]) for row in endpoints})
    indexed = {(r["region"], int(r["starting_states"]), int(r["seed"]), r["arm"]): r
               for r in endpoints}
    assert len(indexed) == len(endpoints)
    assert set(indexed) == set(product(REGIONS, (1, 2, 3), seeds, ARMS))
    changes = defaultdict(list)
    for row in read("trajectories.csv"):
        key = row["region"], int(row["starting_states"]), int(row["seed"]), row["arm"]
        states = [list(map(int, s.split(","))) for s in row["partition"].split("|")]
        assert len(states) == int(row["states"])
        assert sorted(i for state in states for i in state) == list(range(DISTRICTS))
        changes[key].append(row)
    assert set(changes) == set(indexed)
    for key, rows in changes.items():
        assert [int(row["year"]) for row in rows] == list(range(PERIODS))
        before = key[1]
        for row in rows:
            delta = {"none": 0, "merger": -1, "split": 1}[row["event"]]
            assert int(row["states"]) == before + delta
            before = int(row["states"])
            if not ARMS[key[3]][2]:
                assert int(row["agreements"]) == 0
        assert before == int(indexed[key]["final_states"])

    metrics = ("final_states", "final_largest_share", "average_agreements", "mergers",
               "splits", "final_fiscal_capacity")

    def array(region, count, arm, metric):
        return [float(indexed[region, count, seed, arm][metric]) for seed in seeds]

    summary, paired, factorial = [], [], []
    for region, count in product(REGIONS, (1, 2, 3)):
        for arm in ARMS:
            states = array(region, count, arm, "final_states")
            summary.append(dict(region=region, starting_states=count, arm=arm,
                                ending_one=sum(s == 1 for s in states),
                                **{metric: mean(array(region, count, arm, metric)) for metric in metrics}))
            if arm != "baseline":
                for metric in metrics:
                    diff = [a - b for a, b in zip(array(region, count, arm, metric),
                                                 array(region, count, "baseline", metric))]
                    paired.append(dict(region=region, starting_states=count, arm=arm, metric=metric,
                                       mean=mean(diff), positive=sum(d > 1e-10 for d in diff),
                                       negative=sum(d < -1e-10 for d in diff)))
        binary = {flags: name for name, flags in ARMS.items() if 2 not in flags}
        for index, name in enumerate(("frontier", "tilly", "hydraulic")):
            for metric in metrics:
                differences = []
                for context in product((0, 1), repeat=2):
                    on, off = list(context), list(context)
                    on.insert(index, 1)
                    off.insert(index, 0)
                    differences.extend(a - b for a, b in
                                       zip(array(region, count, binary[tuple(on)], metric),
                                           array(region, count, binary[tuple(off)], metric)))
                factorial.append(dict(region=region, starting_states=count, mechanism=name,
                                      metric=metric, mean=mean(differences),
                                      comparisons=len(differences)))
    write(OUTPUT / "summary.csv", summary)
    write(OUTPUT / "paired-contrasts.csv", paired)
    write(OUTPUT / "factorial-effects.csv", factorial)
    print(f"Verified {len(endpoints)} trajectories with {len(seeds)} common seeds per cell")

if __name__ == "__main__":
    main()
