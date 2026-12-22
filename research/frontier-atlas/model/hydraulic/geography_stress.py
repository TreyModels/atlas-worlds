"""Out-of-seed stress tests of the spatial frontier model."""
import argparse
from pathlib import Path

import numpy as np

from cascade_geography import SpatialDefense, physical_graph
from cascade_experiment import Geography, REGIONS, compile_network, layers, scenarios, simulate, starts, write

OUT = Path(__file__).resolve().parent / "geography-stress-results"
# Each case changes one assumption relative to the corresponding reference.
CASES = {
    "reference": (7, 1.0, .60, False),
    "three_states": (3, 1.0, .60, False),
    "unified_start": (1, 1.0, .60, False),
    "low_distance_penalty": (7, .50, .60, False),
    "high_distance_penalty": (7, 1.50, .60, False),
    "low_coverage": (7, 1.0, .45, False),
    "high_coverage": (7, 1.0, .75, False),
    "equal_route_scale": (7, 1.0, .60, True),
}


def run(region, draws, years):
    seeds = list(range(1007, 1007 + draws))
    world = scenarios(seeds, years)
    geo = Geography.load(region)
    regional = layers(geo)
    components = compile_network(regional[2])
    paths, anchors = physical_graph(geo, 1)
    tri = np.triu_indices(len(anchors), 1)
    native_median = np.median(paths[:, anchors][tri])
    equal_scale = 2000 / native_median
    initials = {count: starts(geo, seeds, count) for count in (1, 3, 7)}
    endpoints = []
    for case, (count, scale, delta, equal) in CASES.items():
        for profile in ("concentrated", "distributed"):
            spatial = SpatialDefense(geo, paths * (equal_scale if equal else 1), anchors, "terrain",
                                     profile, "severe", world[0]["frontier"],
                                     projection_scale=scale, protected_share=delta)
            result, _, _ = simulate(geo, regional, components, initials[count], world, 1, 1, 1, spatial)
            key = dict(region=region, case=case, profile=profile, start=count,
                       projection_scale=scale, coverage=delta, route_scale=equal_scale if equal else 1,
                       horizon=years)
            endpoints.extend(dict(**key, seed=seed, **{name: vals[i] for name, vals in result.items()})
                             for i, seed in enumerate(seeds))
        print(f"{region}: {case} complete", flush=True)
    OUT.mkdir(exist_ok=True)
    write(OUT / f"{region}.csv", endpoints)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", required=True, choices=REGIONS)
    parser.add_argument("--draws", type=int, default=24)
    parser.add_argument("--years", type=int, default=2000)
    args = parser.parse_args()
    if args.draws < 1 or args.years < 1:
        parser.error("years and draws must be positive")
    run(args.region, args.draws, args.years)
