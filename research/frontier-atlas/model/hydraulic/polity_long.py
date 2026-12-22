"""Run and verify 1,000- and 2,000-year paired polity experiments."""
import argparse
import ctypes
from dataclasses import dataclass
from itertools import product
from pathlib import Path
import subprocess
import tempfile

import matplotlib.pyplot as plt
import numpy as np
from numpy.ctypeslib import ndpointer

from polity_experiment import ARMS, DISTRICTS, Geography, HERE, PERIODS, REGIONS, Simulation, write

OUT = HERE / "long-results"
EDGES = DISTRICTS - 1


@dataclass
class Transitions:
    owners: np.ndarray
    counts: np.ndarray
    moves: np.ndarray
    sizes: np.ndarray
    edges: np.ndarray
    geometry: np.ndarray
    lookup: dict
    names: list
    largest: np.ndarray

    @classmethod
    def load(cls, geo):
        sim = Simulation(geo, 7, 1, "baseline")
        edges = np.asarray(geo.edges, dtype=np.int32)
        lookup, names = {}, []
        state_count = 1 << EDGES
        owners = np.zeros((state_count, DISTRICTS), np.int32)
        counts = np.zeros(state_count, np.int32)
        moves = np.zeros((state_count, EDGES), np.int32)
        sizes = np.zeros_like(moves)
        geometry = np.zeros((state_count, DISTRICTS * 2))
        largest = np.zeros(state_count)
        partitions = []
        for mask in range(state_count):
            parent = list(range(DISTRICTS))

            def find(i):
                while parent[i] != i:
                    i = parent[i]
                return i

            for j, (a, b) in enumerate(geo.edges):
                if not mask & (1 << j):
                    parent[find(b)] = find(a)
            components = {}
            for i in range(DISTRICTS):
                components.setdefault(find(i), set()).add(i)
            states = sorted(map(frozenset, components.values()), key=min)
            canonical = tuple(tuple(sorted(s)) for s in states)
            lookup[canonical] = mask
            names.append("|".join(",".join(map(str, s)) for s in canonical))
            partitions.append(states)
            counts[mask] = len(states)
            largest[mask] = max(sum(geo.weight[list(s)]) for s in states)
            geometry[mask, :DISTRICTS] = geo.weight
            for i, state in enumerate(canonical):
                members = list(state)
                owners[mask, members] = i
                geometry[mask, DISTRICTS+i] = (
                    geo.distance[np.ix_(members, members)] @ geo.weight[members]
                ).min()
        for current, states in enumerate(partitions):
            sim.states = states
            for i, (_, candidate, size) in enumerate(sim.candidates()):
                key = tuple(sorted(tuple(sorted(s)) for s in candidate))
                moves[current, i] = lookup[key]
                sizes[current, i] = size
            assert len(set(moves[current])) == EDGES
            assert all((current ^ dest).bit_count() == 1 for dest in moves[current])
        return cls(owners, counts, moves, sizes, edges, geometry, lookup, names, largest)


def kernel(directory):
    library = Path(directory) / "polity_kernel.so"
    subprocess.run(["cc", "-O3", "-std=c11", "-fPIC", "-shared",
                    str(HERE / "polity_kernel.c"), "-lm", "-o", str(library)], check=True)
    function = ctypes.CDLL(str(library)).simulate
    integer = ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
    real = ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")
    function.argtypes = [ctypes.c_int] * 3 + [integer] * 5 + [real] * 8 + [integer] * 2 + [real] * 2
    function.restype = None
    return function


def inputs(sim, seed, years):
    """Preserve the original first 30 years and append paired stationary draws."""
    if years < PERIODS:
        raise ValueError("years must include the original 30-year benchmark")
    rng = np.random.default_rng(seed + 20000)
    tail = years - PERIODS
    harvest = np.concatenate((sim.harvest, rng.uniform(.85, 1.15, (tail, DISTRICTS))))
    pressure = np.concatenate((sim.frontier_shock, rng.uniform(.55, 1.45, tail)))
    flood = np.concatenate((sim.flood, rng.uniform(.5, 1.5, tail)))
    events = [11]
    beginning = PERIODS + rng.integers(10, 36)
    while beginning < years:
        events.append(int(beginning))
        harvest[beginning:beginning + 3] *= rng.uniform(.55, .80)
        beginning += rng.integers(25, 71)
    return harvest, pressure, flood, events


def run(function, graph, sim, seed, years):
    harvest, pressure, flood, events = inputs(sim, seed, years)
    key = tuple(tuple(sorted(s)) for s in sim.initial)
    history = np.empty(years, np.int32)
    agreements = np.empty_like(history)
    capacity = np.empty(years)
    surplus = np.empty_like(capacity)
    function(years, graph.lookup[key], sim.tilly, graph.owners, graph.counts, graph.moves,
             graph.sizes, graph.edges, graph.geometry, harvest * sim.geo.income,
             sim.geo.exposure[sim.pressure] * sim.pressure_scale, pressure,
             flood * sim.works_value * sim.hydraulic, sim.geo.water, sim.geo.market,
             np.array([sim.overhead, sim.reach_cost, sim.agreement_friction,
                       sim.reform_cost, sim.learning]), history, agreements, capacity, surplus)
    counts = graph.counts[history]
    changes = np.diff(counts, prepend=len(sim.initial))
    assert np.all(np.abs(changes) <= 1)
    return history, counts, changes, agreements, capacity, surplus, events


def check(graph, sim, data):
    history, counts, _, agreements, capacity, surplus, _ = data
    original = list(sim.run())
    assert [graph.names[i] for i in history[:PERIODS]] == [r["partition"] for r in original]
    for actual, column in [(counts, "states"), (agreements, "agreements"),
                           (capacity, "fiscal_capacity"), (surplus, "fiscal_surplus")]:
        np.testing.assert_allclose(actual[:PERIODS], [row[column] for row in original], atol=1e-12)


def plot(checkpoints):
    fig, axes = plt.subplots(3, 2, sharex=True, sharey=True, figsize=(12, 9), layout="constrained")
    arms = ["baseline", "frontier", "tilly", "hydraulic", "combined", "dispersed_combined"]
    for j, region in enumerate(REGIONS):
        for count in (1, 2, 3):
            ax = axes[count-1, j]
            for arm in arms:
                series = [r for r in checkpoints if (r["region"], r["start"], r["arm"]) == (region, count, arm)]
                ax.plot([r["year"] for r in series], [r["mean_states"] for r in series],
                        label=arm.replace("_", " ").capitalize())
            ax.set(title=f"{region.title()} · {count}-state start", ylabel="Mean states")
    for ax in axes[-1]:
        ax.set_xlabel("Synthetic year")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3, frameon=False)
    fig.savefig(OUT / "long-trajectories.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draws", type=int, default=24)
    parser.add_argument("--years", type=int, default=2000)
    args = parser.parse_args()
    if args.draws < 1 or args.years < 1000:
        parser.error("Use at least one draw and at least 1,000 years")
    OUT.mkdir(exist_ok=True)
    years = sorted({1, 10, 30, 50, *range(100, args.years + 1, 100), args.years})
    endpoints, summaries, checkpoints, events = [], [], [], []
    build = tempfile.TemporaryDirectory(dir=OUT)
    function = kernel(build.name)
    for region in REGIONS:
        geo = Geography.load(region)
        graph = Transitions.load(geo)
        for count, arm in product((1, 2, 3), ARMS):
            subset = []
            for seed in range(7, 7 + args.draws):
                sim = Simulation(geo, seed, count, arm)
                data = run(function, graph, sim, seed, args.years)
                if seed in (7, 8):
                    check(graph, sim, data)
                history, counts, changes, agreements, capacity, _, shocks = data
                identity = dict(region=region, start=count, arm=arm, seed=seed)
                subset.append(counts)
                for checkpoint in (1000, args.years) if args.years > 1000 else (1000,):
                    stop = slice(0, checkpoint)
                    unified = np.flatnonzero(counts[stop] == 1)
                    endpoints.append(dict(**identity, year=checkpoint, states=counts[checkpoint-1],
                                          largest_share=graph.largest[history[checkpoint-1]],
                                          mergers=sum(changes[stop] < 0), splits=sum(changes[stop] > 0),
                                          first_unified_year=0 if count == 1 else (unified[0] + 1 if unified.size else ""),
                                          unified_years=unified.size, fiscal_capacity=capacity[checkpoint-1],
                                          mean_agreements=float(agreements[stop].mean()),
                                          shock_count=sum(s < checkpoint for s in shocks)))
                for index in np.flatnonzero(changes):
                    events.append(dict(**identity, year=index+1, event="merger" if changes[index] < 0 else "split",
                                       states=counts[index], partition=graph.names[history[index]]))
            states = np.asarray(subset)
            stop_years = sorted({30, 1000, args.years})
            for year in years:
                checkpoints.append(dict(region=region, start=count, arm=arm, year=year,
                                        mean_states=states[:, year-1].mean()))
            for year in stop_years:
                summaries.append(dict(region=region, start=count, arm=arm, year=year,
                                      end_unified=int(sum(states[:, year-1] == 1)),
                                      ever_unified=int(sum(np.any(states[:, :year] == 1, axis=1))),
                                      mean_states=states[:, year-1].mean()))
        print(f"{region}: completed {3 * len(ARMS) * args.draws} runs", flush=True)
    build.cleanup()
    for name, rows in (("endpoints.csv", endpoints), ("summary.csv", summaries),
                       ("checkpoints.csv", checkpoints), ("events.csv", events)):
        if rows:
            write(OUT / name, rows)
    plot(checkpoints)
    print(f"Completed {2 * 3 * len(ARMS) * args.draws * args.years:,} modeled years")

if __name__ == "__main__":
    main()
