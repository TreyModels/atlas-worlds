"""Paired European hydraulic-cooperation experiment, run without a browser."""
import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ARMS = ("observed_geography", "shuffled_farms", "no_spillovers", "shuffled_no_spillovers")


@dataclass
class Network:
    table: np.ndarray
    a: np.ndarray
    b: np.ndarray
    upstream: np.ndarray
    downstream: np.ndarray
    distance: np.ndarray
    capacity: np.ndarray

    @classmethod
    def load(cls):
        table = np.genfromtxt(HERE / "europe-catchments.csv", names=True, delimiter=",")
        ids = {int(key): i for i, key in enumerate(table["id"])}
        n = len(table)
        lat, lon = np.deg2rad([table["lat"], table["lon"]])
        xyz = 6371 * np.column_stack((np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)))
        pairs = set()
        distance, neighbors = cKDTree(xyz).query(xyz, k=5)
        for i in range(n):
            for dist, j in zip(distance[i, 1:], neighbors[i, 1:]):
                if dist <= 165:
                    pairs.add(tuple(sorted((i, int(j)))))
        # HydroBASINS may aggregate neighboring coastal drainage into a single record.
        # A recorded downstream link, rather than centroid proximity, defines direction.
        flow = {}
        for i, link in enumerate(table["downstream"]):
            j = ids.get(int(link))
            if j is None or i == j:
                continue
            pair = tuple(sorted((i, j)))
            if pair in flow:
                raise ValueError("Reciprocal downstream link")
            flow[pair] = (i, j)
            pairs.add(pair)
        a, b = np.array(sorted(pairs)).T
        upstream, downstream = np.array([flow.get((i, j), (-1, -1)) for i, j in zip(a, b)]).T
        dist = np.linalg.norm(xyz[a] - xyz[b], axis=1)
        incoming = np.bincount(downstream[downstream >= 0], minlength=n)
        capacity = np.log1p(table["upstream_km2"] / 3000)
        capacity = np.clip(capacity / 5, .05, 1)
        channel = np.zeros(len(a))
        routed = downstream >= 0
        channel[routed] = capacity[upstream[routed]] / incoming[downstream[routed]]
        return cls(table, a, b, upstream, downstream, dist, channel)

    @property
    def size(self):
        return len(self.table)


def world(network, seed, years):
    rng = np.random.default_rng(seed)
    table = network.table
    farm = table["farm_index"]
    shuffled = farm.copy()
    bands = np.floor(table["temp_c"] / 3).astype(int)
    for band in np.unique(bands):
        indices = np.flatnonzero(bands == band)
        shuffled[indices] = rng.permutation(farm[indices])
    # Common random numbers across all policies and counterfactuals.
    storms = np.clip(rng.lognormal(-.12, .46, size=(years, network.size)), .35, 2.6)
    for basin in np.unique(table["main_basin"]):
        mask = table["main_basin"] == basin
        storms[:, mask] *= rng.uniform(.7, 1.3, (years, 1))
    shock = np.ones(years)
    shock[12:15] = .55
    return (farm, shuffled, storms, shock, rng.uniform(.06, .20), rng.uniform(.07, .18),
            rng.uniform(.22, .60), rng.uniform(.035, .135))


def evaluate(net, draws, arm, regime):
    farm, shuffled, storms, shock, works_cost, trade_value, spill_value, dues = draws
    spill = 0 if arm.endswith("no_spillovers") else spill_value
    area_scale = np.sqrt(net.table["area_km2"] / np.median(net.table["area_km2"]))
    baseline_income = np.clip((.15 + farm) * area_scale, .08, 2.5)
    if arm.startswith("shuffled"):
        income = np.clip((.15 + shuffled) * area_scale, .08, 2.5)
        income *= baseline_income.sum() / income.sum()
        assert np.isclose(income.sum(), baseline_income.sum())
    else:
        income = baseline_income
    hazard = np.clip(np.log1p(net.table["upstream_km2"] / 1000) / 7, .12, 1) * .30
    local_cost = works_cost * .55 * income
    trade = trade_value * np.sqrt(income[net.a] * income[net.b]) * np.exp(-net.distance / 145)
    # Keep the low-gradient river transport proxy in every counterfactual.
    slope = abs(net.table["elevation_m"][net.a] - net.table["elevation_m"][net.b]) / np.maximum(net.distance, 1)
    trade *= 1 + (net.upstream >= 0) * .5 * np.exp(-slope / 5)
    flow = net.downstream >= 0
    spill_bonus = np.zeros(len(net.a))
    dest = net.downstream[flow]
    spill_bonus[flow] = spill * net.capacity[flow] * hazard[dest] * income[dest]
    base_cost = works_cost * .39 * (income[net.a] + income[net.b]) * (1 + net.distance / 550)

    active = np.zeros(len(net.a), dtype=bool)
    before = active.copy()
    records = []
    for year, harvest in enumerate(shock):
        funding = dues * income * harvest
        local_benefit = .38 * hazard * income * harvest
        if regime == "pooled":
            local = local_benefit >= local_cost
        else:
            local = (local_benefit >= local_cost) & (funding >= local_cost)
        spent = np.where(local, local_cost, 0.0)
        budget = np.maximum(0, funding - spent)

        # Endpoints receive equal trade benefits; flood protection benefits the
        # downstream endpoint. Transfers may fund any mutually beneficial split.
        benefit_a = trade * harvest / 2 + np.where(net.downstream == net.a, spill_bonus * harvest, 0)
        benefit_b = trade * harvest / 2 + np.where(net.downstream == net.b, spill_bonus * harvest, 0)
        cost = base_cost * np.where(active, 1, 1.28)
        surplus = benefit_a + benefit_b - cost
        selected = np.zeros_like(active)
        candidates = np.argsort(-surplus, kind="stable")
        if regime == "federated":
            for k in candidates:
                if surplus[k] < 0:
                    break
                i, j = net.a[k], net.b[k]
                max_a = min(budget[i], benefit_a[k])
                max_b = min(budget[j], benefit_b[k])
                if max_a + max_b < cost[k]:
                    continue
                pay_a = cost[k] * max_a / (max_a + max_b)
                budget[i] -= pay_a
                budget[j] -= cost[k] - pay_a
                selected[k] = True
        elif regime == "pooled":
            # Common revenue ceiling; projects are ranked greedily by surplus.
            # Local projects are funded first, in descending net-benefit order.
            ceiling = funding.sum()
            if spent.sum() > ceiling:
                spent[:] = 0
                local[:] = False
                for k in np.argsort(-(local_benefit - local_cost), kind="stable"):
                    if local_benefit[k] < local_cost[k]:
                        break
                    if local_cost[k] <= ceiling:
                        local[k] = True
                        spent[k] = local_cost[k]
                        ceiling -= local_cost[k]
            else:
                ceiling -= spent.sum()
            for k in candidates:
                if surplus[k] < 0:
                    break
                if cost[k] <= ceiling:
                    selected[k] = True
                    ceiling -= cost[k]
        active = selected

        upstream_fraction = np.bincount(dest, weights=(spill * net.capacity * active)[flow], minlength=net.size)
        uncovered = np.maximum(0, 1 - .38 * local - upstream_fraction)
        flood_loss = (hazard * income * harvest * storms[year] * uncovered).sum()
        net_output = income.sum() * harvest - flood_loss + trade[active].sum() * harvest - spent.sum() - cost[active].sum()

        a, b = net.a[active], net.b[active]
        graph = coo_matrix((np.ones(len(a)), (a, b)), shape=(net.size, net.size)).tocsr()
        _, labels = connected_components(graph, directed=False)
        sizes = np.bincount(labels)
        within = net.table["main_basin"][a] == net.table["main_basin"][b]
        if year == 11:
            before = active.copy()
        records.append(dict(year=year, aggregate_endowment=income.sum(), active_links=int(active.sum()),
                            shared_river_links=int((active & flow).sum()),
                            within_basin_links=int(within.sum()),
                            communities_in_network=int((sizes[labels] > 1).sum()),
                            largest_network=int(sizes.max()),
                            pre_shock_links_retained=int((before & active).sum()),
                            local_projects=int(local.sum()), flood_loss=flood_loss,
                            net_output=net_output))
    return records, before


def write_csv(path, records):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=records[0])
        writer.writeheader()
        writer.writerows(records)


def plot_map(net, maps, output):
    fig, axes = plt.subplots(2, 2, figsize=(13, 10), layout="constrained")
    coords = np.column_stack((net.table["lon"], net.table["lat"]))
    flow = net.upstream >= 0
    land = json.loads((HERE.parent / "data/ne_110m_land.geojson").read_text())
    outlines = []
    for feature in land["features"]:
        geo = feature["geometry"]
        polygons = [geo["coordinates"]] if geo["type"] == "Polygon" else geo["coordinates"]
        for polygon in polygons:
            outlines.extend(polygon)
    for arm, ax in zip(ARMS, axes.flat):
        active = maps[arm]
        background = LineCollection(np.stack((coords[net.a[flow]], coords[net.b[flow]]), axis=1),
                                    colors="#95abc4", linewidths=.4, alpha=.48)
        ax.add_collection(LineCollection(outlines, colors="#b7b6a6", linewidths=.45))
        ax.add_collection(background)
        ax.scatter(*coords.T, s=3, color="#777c6c", alpha=.6)
        foreground = LineCollection(np.stack((coords[net.a[active]], coords[net.b[active]]), axis=1),
                                    colors="#a44229", linewidths=.9, alpha=.83)
        ax.add_collection(foreground)
        ax.set(xlim=(-25, 43), ylim=(34, 72), title=arm.replace("_", " ").capitalize(),
               xlabel="Longitude", ylabel="Latitude")
        ax.set_aspect(1.55)
    fig.suptitle("European catchment agreements · seed 7 at year 11\nBlue: downstream connections · rust: active agreements")
    fig.savefig(output, dpi=165)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draws", type=int, default=32)
    args = parser.parse_args()
    if args.draws < 1:
        parser.error("--draws must be positive")
    output = HERE / "results"
    output.mkdir(exist_ok=True)
    network = Network.load()
    records, maps = [], {}
    for seed in range(7, 7 + args.draws):
        draws = world(network, seed, 24)
        for arm in ARMS:
            for regime in ("local", "federated", "pooled"):
                data, snapshot = evaluate(network, draws, arm, regime)
                for row in data:
                    records.append(dict(seed=seed, arm=arm, regime=regime, **row))
                if seed == 7 and regime == "federated":
                    maps[arm] = snapshot
    write_csv(output / "paired-years.csv", records)
    plot_map(network, maps, output / "agreements.png")
    print(f"{network.size} catchments, {sum(network.upstream >= 0)} downstream links, "
          f"{len(network.a)} potential agreements, {len(records)} run-years")


if __name__ == "__main__":
    main()
