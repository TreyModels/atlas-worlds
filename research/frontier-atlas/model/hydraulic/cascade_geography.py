"""Crossed frontier pressure and geographic reach sensitivity for the cascade model."""
import argparse
from itertools import product
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import minimum_spanning_tree, shortest_path
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist

from cascade_experiment import D, Geography, REGIONS, compile_network, layers, scenarios, simulate, starts, write

OUT = Path(__file__).resolve().parent / "geography-results"
WINDOWS = {"europe": (-25, 42, 34, 72), "china": (98, 123, 21, 42)}
MODES = {"flat": (0, 0), "distance": (0, .34), "terrain": (1, .34)}
PRESSURES = {"concentrated": [1, 0, 0, 0], "distributed": [.25]*4}
SEVERITY = {"moderate": .75, "severe": 1.30}
THETA = .42
DELTA = .60


def physical_graph(geo, terrain):
    table = geo.catchments
    lon, lat = np.deg2rad([table["lon"], table["lat"]])
    xyz = 6371 * np.column_stack((np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat)))
    distances = cdist(xyz, xyz)
    close, indexes = cKDTree(xyz).query(xyz, k=7)
    pairs = {tuple(sorted((i, int(j)))) for i in range(len(table))
             for dist, j in zip(close[i, 1:], indexes[i, 1:]) if dist <= 190}
    pairs |= {tuple(sorted((a, b))) for a, b in zip(*minimum_spanning_tree(distances).nonzero())}
    by_id = {int(x): i for i, x in enumerate(table["id"])}
    rivers = {tuple(sorted((i, by_id[int(j)]))) for i, j in enumerate(table["downstream"])
              if int(j) in by_id and by_id[int(j)] != i}
    pairs |= rivers
    a, b = np.array(sorted(pairs)).T
    edge = distances[a, b]
    rise = abs(table["elevation_m"][a]-table["elevation_m"][b])
    relief = (table["relief_m"][a] + table["relief_m"][b]) / 2
    river = np.array([(i, j) in rivers for i, j in zip(a, b)])
    fraction = (1 + terrain * (np.minimum(relief/1100, 2) + np.minimum(rise/1300, 2)))
    fraction *= np.where(river, 1 - .30 * terrain * np.exp(-rise/400), 1)
    # Long links needed to connect islands/coasts carry a crossing surcharge.
    fraction *= 1 + terrain * .35 * (edge > 190)
    network = coo_matrix((edge*fraction, (a, b)), shape=distances.shape).tocsr()
    anchors = []
    for group in geo.groups:
        indices = np.array(sorted(group))
        center = xyz[indices].mean(axis=0)
        anchors.append(indices[np.argmin(np.linalg.norm(xyz[indices]-center, axis=1))])
    return shortest_path(network, directed=False, indices=anchors), anchors


class SpatialDefense:
    def __init__(self, geo, paths, anchors, mode, profile, severity, frontier_draw, *, projection_scale=1, protected_share=DELTA):
        if not 0 < protected_share <= 1 or projection_scale < 0:
            raise ValueError("Invalid protection or projection parameter")
        self.protected_share = protected_share
        self.projection = MODES[mode][1] * projection_scale
        self.distance = paths[:, anchors] / 1500
        beta = self.projection * .33
        self.location_penalty = beta * self.distance**2
        self.weights = geo.weight
        table = geo.catchments
        lon, lat = table["lon"], table["lat"]
        west, east, south, north = WINDOWS[geo.region]
        entries = [lat >= north-3, lat <= south+3,
                   lon <= max(west+4, np.quantile(lon,.09)), lon >= east-4]
        pulse = np.zeros(D)
        for entry, fraction in zip(entries, PRESSURES[profile]):
            if not fraction:
                continue
            if not entry.any():
                raise ValueError("The selected frontier has no entry district")
            decay = np.exp(-paths[:, entry].min(axis=1) / 1050)
            pulse += fraction * decay / (decay @ geo.weight)
        # Equal population-weighted incoming pressure across each profile/map
        # before any government chooses a center or pays a protection cost.
        self.incoming = (.24 * SEVERITY[severity] * frontier_draw / .10)[:, None] * pulse
        np.testing.assert_allclose(self.incoming @ geo.weight,
                                   .24 * SEVERITY[severity] * frontier_draw / .10)
        self.cache = {}
        self.n = len(frontier_draw)

    def defense(self, masks):
        costs = np.zeros(masks.shape)
        seats = np.zeros(masks.shape, dtype=int)
        for mask in np.unique(masks):
            mask = int(mask)
            if not mask:
                continue
            if mask not in self.cache:
                members = np.flatnonzero(mask & (1 << np.arange(D)))
                weights = self.weights[members]
                needs = self.incoming[:, None, members] + self.location_penalty[np.ix_(members, members)]
                order = np.argsort(needs, axis=-1)
                cumulative = np.cumsum(weights[order], axis=-1)
                index = np.minimum(len(members)-1, (cumulative < self.protected_share*weights.sum()).sum(axis=-1))
                expense = np.take_along_axis(np.take_along_axis(needs, order, axis=-1),
                                             index[:, :, None], axis=-1).squeeze(-1)
                travel = self.distance[np.ix_(members, members)] @ weights
                minimum = expense.min(axis=1, keepdims=True)
                ties = np.isclose(expense, minimum, atol=1e-12, rtol=0)
                cheapest = np.where(ties, travel, np.inf).argmin(axis=1)
                row = np.arange(self.n)
                self.cache[mask] = THETA * expense[row, cheapest]**2, members[cheapest]
            r, c = np.where(masks == mask)
            cost, city = self.cache[mask]
            costs[r, c], seats[r, c] = cost[r], city[r]
        return costs, seats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", choices=REGIONS, required=True)
    parser.add_argument("--draws", type=int, default=24)
    parser.add_argument("--years", type=int, default=2000)
    args = parser.parse_args()
    if args.draws < 1 or args.years < 1:
        parser.error("years and draws must be positive")
    seeds = list(range(7, 7+args.draws))
    world = scenarios(seeds, args.years)
    geo = Geography.load(args.region)
    regional = layers(geo)
    components = compile_network(regional[2])
    matrix = {terrain: physical_graph(geo, terrain) for terrain in (0, 1)}
    initial = starts(geo, seeds, 7)
    endpoints, paths, summaries = [], [], []
    for mode, profile, severity in product(MODES, PRESSURES, SEVERITY):
        distance, anchors = matrix[MODES[mode][0]]
        spatial = SpatialDefense(geo, distance, anchors, mode, profile, severity, world[0]["frontier"])
        result, path, _ = simulate(geo, regional, components, initial, world, 1, 1, 1, spatial)
        key = dict(region=args.region, geography=mode, pressure=profile, severity=severity)
        endpoints.extend(dict(**key, seed=seed, **{k: v[i] for k, v in result.items()})
                         for i, seed in enumerate(seeds))
        paths.extend(dict(**key, **row) for row in path)
        first = np.asarray(result["first_unified"])
        finals = np.asarray(result["final_states"])
        summary = dict(**key, pairs=args.draws, ever_unified=int(sum(first>0)),
                       ending_unified=int(sum(finals==1)), mean_end_states=float(finals.mean()),
                       by_250=int(sum((first>0)&(first<=250))),
                       median_unification_among_unified=float(np.median(first[first>0])) if first.any() else "",
                       **{k: int(sum(result[k])) for k in
                          ("qin_like", "succession_assessable", "retained_after_succession")})
        summaries.append(summary)
        print(summary, flush=True)
    OUT.mkdir(exist_ok=True)
    for name, values in (("summary", summaries), ("endpoints", endpoints), ("trajectories", paths)):
        write(OUT/f"{args.region}-{name}.csv", values)


if __name__ == "__main__":
    main()
