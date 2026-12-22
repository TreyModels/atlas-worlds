"""Paired political transitions on HydroBASINS geography for Europe and China."""
import argparse
import csv
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.sparse.csgraph import minimum_spanning_tree
from scipy.spatial.distance import cdist

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "polity-results"
REGIONS = ("europe", "china")
PERIODS = 30
DISTRICTS = 12
ARMS = {
    "baseline": (0, 0, 0), "frontier": (1, 0, 0), "tilly": (0, 1, 0),
    "hydraulic": (0, 0, 1), "frontier_tilly": (1, 1, 0),
    "frontier_hydraulic": (1, 0, 1), "tilly_hydraulic": (0, 1, 1),
    "combined": (1, 1, 1), "dispersed_frontier": (2, 0, 0),
    "dispersed_combined": (2, 1, 1),
}


def cut_options(nodes, edges):
    """Yield the two connected components from removing each internal tree edge."""
    links = {node: [] for node in nodes}
    for a, b in edges:
        if a in nodes and b in nodes:
            links[a].append(b)
            links[b].append(a)
    for a, b in edges:
        if a not in nodes or b not in nodes:
            continue
        side = {a}
        stack = [a]
        while stack:
            current = stack.pop()
            for other in links[current]:
                if (current == a and other == b) or other in side:
                    continue
                side.add(other)
                stack.append(other)
        yield frozenset(side), frozenset(nodes - side)


def partition(nodes, edges, weights, count, rng=None):
    divisions = [frozenset(nodes)]
    while len(divisions) < count:
        group = max((p for p in divisions if len(p) > 1), key=lambda p: sum(weights[list(p)]))
        options = list(cut_options(group, edges))
        def imbalance(pair):
            share = sum(weights[list(pair[0])]) / sum(weights[list(group)])
            return abs(share - .5) + (rng.uniform(0, .12) if rng is not None else 0)
        first, second = min(options, key=imbalance)
        divisions.remove(group)
        divisions.extend((first, second))
    return sorted(divisions, key=min)


@dataclass
class Geography:
    region: str
    catchments: np.ndarray
    groups: list
    edges: tuple
    weight: np.ndarray
    income: np.ndarray
    market: np.ndarray
    distance: np.ndarray
    exposure: tuple
    water: np.ndarray

    @classmethod
    def load(cls, region):
        table = np.genfromtxt(HERE / f"{region}-catchments.csv", names=True, delimiter=",")
        lng, lat = np.deg2rad([table["lon"], table["lat"]])
        points = 6371 * np.column_stack((np.cos(lat) * np.cos(lng), np.cos(lat) * np.sin(lng), np.sin(lat)))
        radius = cdist(points, points)
        tree = tuple(zip(*minimum_spanning_tree(radius).nonzero()))
        area = table["area_km2"]
        endowment = (.15 + table["farm_index"]) * np.sqrt(area / np.median(area))
        # Equal-area and productive-potential blend is a population proxy.
        pop = .5 * area / area.sum() + .5 * endowment / endowment.sum()
        groups = partition(set(range(len(table))), tree, pop, DISTRICTS)
        district = np.empty(len(table), dtype=int)
        for i, group in enumerate(groups):
            district[list(group)] = i
        edges = tuple(sorted({tuple(sorted((district[a], district[b]))) for a, b in tree
                              if district[a] != district[b]}))
        assert len(edges) == DISTRICTS - 1
        weight = np.bincount(district, weights=pop)
        income = np.bincount(district, weights=endowment)
        income /= income.sum()
        centroids = np.array([np.average(points[list(group)], axis=0, weights=pop[list(group)])
                              for group in groups])
        distance = cdist(centroids, centroids) / 1500
        x = (table["lon"] - min(table["lon"])) / np.ptp(table["lon"])
        y = (table["lat"] - min(table["lat"])) / np.ptp(table["lat"])
        directional = np.exp(-3 * np.array([1 - y, y, x, 1 - x]))
        raw_pressure = [directional[0], directional.mean(axis=0)]
        exposure = [np.zeros(DISTRICTS)]
        for pressure in raw_pressure:
            load = np.bincount(district, weights=pressure * pop)
            exposure.append(load / load.sum())
        # Distance and coastline access proxy a district's commercial access.
        access = np.bincount(district, weights=pop * (table["coastal"] > 0)) / weight
        market = np.clip(.35 + .65 * access + .3 * (income / weight - 1), .1, 1)
        water = np.zeros((DISTRICTS, DISTRICTS))
        ids = {int(key): i for i, key in enumerate(table["id"])}
        linked = []
        for i, key in enumerate(table["downstream"]):
            j = ids.get(int(key))
            if j is not None and district[i] != district[j]:
                linked.append((i, j))
        total = sum(endowment[j] for _, j in linked)
        for i, j in linked:
            water[district[i], district[j]] += endowment[j] / total
        return cls(region, table, groups, edges, weight, income, market, distance,
                   tuple(exposure), water)


class Simulation:
    def __init__(self, geography, seed, initial_count, arm):
        self.geo = geography
        self.pressure, self.tilly, self.hydraulic = ARMS[arm]
        rng = np.random.default_rng(seed)
        self.initial = partition(set(range(DISTRICTS)), geography.edges,
                                 geography.weight, initial_count, rng)
        self.states = list(self.initial)
        # Separate random stream for shocks, so initial partition construction
        # cannot change the shocks in another arm or starting-state count.
        rng = np.random.default_rng(seed + 10000)
        self.harvest = rng.uniform(.85, 1.15, (PERIODS, DISTRICTS))
        self.harvest[11:14] *= .65
        self.frontier_shock = rng.uniform(.55, 1.45, PERIODS)
        self.flood = rng.uniform(.5, 1.5, PERIODS)
        self.overhead = rng.uniform(.006, .025)
        self.reach_cost = rng.uniform(.025, .12)
        self.pressure_scale = rng.uniform(.06, .20)
        self.works_value = rng.uniform(.01, .07)
        self.agreement_friction = rng.uniform(.20, .65)
        self.reform_cost = rng.uniform(.004, .024)
        self.learning = rng.uniform(.03, .20)
        self.capacity = np.full(DISTRICTS, .10)

    def context(self, year):
        return (self.geo.income * self.harvest[year],
                self.geo.exposure[self.pressure] * self.pressure_scale * self.frontier_shock[year],
                self.geo.water * self.works_value * self.flood[year] * self.hydraulic)

    def value(self, states, context):
        income, external, water = context
        geo = self.geo
        owner = np.empty(DISTRICTS, dtype=int)
        net = np.zeros(len(states))
        for index, territory in enumerate(states):
            members = sorted(territory)
            owner[members] = index
            weight = geo.weight[members].sum()
            # Choose the district minimizing weighted administrative distance.
            reach = (geo.distance[np.ix_(members, members)] @ geo.weight[members]).min()
            capacity = np.average(self.capacity[members], weights=geo.weight[members])
            revenue = income[members].sum() * (.20 + capacity)
            external_cost = external[members].sum() / np.sqrt(.22 + weight)
            net[index] = revenue - self.overhead - self.reach_cost * reach - external_cost
        for a, b in geo.edges:
            if self.tilly and owner[a] != owner[b]:
                contest_cost = .025 * (income[a] + income[b])
                net[owner[a]] -= contest_cost / 2
                net[owner[b]] -= contest_cost / 2
        agreements = 0
        for a, b in zip(*np.nonzero(water)):
            left, right = owner[a], owner[b]
            benefit = water[a, b]
            if left == right:
                net[right] += .72 * benefit
            else:
                gain = (.72 - self.agreement_friction) * benefit
                if gain > 0 and min(net[left], net[right]) > .1 * benefit:
                    net[left] += gain / 2
                    net[right] += gain / 2
                    agreements += 1
        return net, agreements, owner

    def candidates(self):
        for i, j in combinations(range(len(self.states)), 2):
            a, b = self.states[i], self.states[j]
            if any((x in a and y in b) or (y in a and x in b) for x, y in self.geo.edges):
                others = [p for k, p in enumerate(self.states) if k not in (i, j)]
                yield "merger", others + [a | b], len(a) + len(b)
        for i, state in enumerate(self.states):
            others = [p for k, p in enumerate(self.states) if k != i]
            for a, b in cut_options(state, self.geo.edges):
                yield "split", others + [a, b], len(state)

    def run(self):
        for year in range(PERIODS):
            context = self.context(year)
            current, _, owner = self.value(self.states, context)
            base = current.sum()
            best_gain = 0.0
            event = "none"
            selected = self.states
            for transition, candidate, size in self.candidates():
                result, _, _ = self.value(candidate, context)
                gain = result.sum() - base - self.reform_cost * (1 + size / DISTRICTS)
                if gain > best_gain:
                    best_gain, selected, event = gain, candidate, transition
            self.states = sorted(selected, key=min)
            net, agreements, owner = self.value(self.states, context)
            if self.tilly:
                contested = np.zeros(DISTRICTS)
                for a, b in self.geo.edges:
                    if owner[a] != owner[b]:
                        contested[[a, b]] = 1
                target = np.full(DISTRICTS, .10)
                for state in self.states:
                    members = sorted(state)
                    # Boundary rivalry raises the opportunity to learn, with
                    # market access limiting the modeled fiscal benefit.
                    pressure = np.average(contested[members], weights=self.geo.weight[members])
                    target[members] += self.geo.market[members] * pressure * .28
                self.capacity += self.learning * (target - self.capacity)
            assert sorted(p for state in self.states for p in state) == list(range(DISTRICTS))
            yield dict(year=year, states=len(self.states),
                       largest_share=max(sum(self.geo.weight[list(s)]) for s in self.states),
                       agreements=agreements, event=event, fiscal_surplus=net.sum(),
                       fiscal_capacity=self.capacity @ self.geo.weight,
                       partition="|".join(",".join(str(i) for i in sorted(state)) for state in self.states))


def write(path, rows):
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draws", type=int, default=24)
    args = parser.parse_args()
    if args.draws < 1:
        parser.error("draws must be positive")
    records, summary, starts, districts = [], [], [], []
    OUTPUT.mkdir(exist_ok=True)
    for region in REGIONS:
        geo = Geography.load(region)
        for district, group in enumerate(geo.groups):
            for index in sorted(group):
                row = geo.catchments[index]
                districts.append(dict(region=region, district=district, catchment=int(row["id"]),
                                      lon=row["lon"], lat=row["lat"]))
        for count, seed in product((1, 2, 3), range(7, 7 + args.draws)):
            expected = None
            for arm in ARMS:
                simulation = Simulation(geo, seed, count, arm)
                if expected is None:
                    expected = simulation.initial
                    for index, group in enumerate(expected):
                        starts.append(dict(region=region, starting_states=count, seed=seed,
                                           state=index, districts=",".join(map(str, sorted(group))),
                                           population_share=sum(geo.weight[list(group)])))
                assert simulation.initial == expected
                identity = dict(region=region, starting_states=count, seed=seed, arm=arm)
                trajectory = list(simulation.run())
                records.extend(dict(**identity, **record) for record in trajectory)
                summary.append(dict(**identity, final_states=trajectory[-1]["states"],
                                    final_largest_share=trajectory[-1]["largest_share"],
                                    average_agreements=float(np.mean([row["agreements"] for row in trajectory])),
                                    mergers=sum(row["event"] == "merger" for row in trajectory),
                                    splits=sum(row["event"] == "split" for row in trajectory),
                                    final_fiscal_capacity=trajectory[-1]["fiscal_capacity"]))
        print(f"{region}: {len(geo.catchments)} catchments, {len(geo.groups)} districts", flush=True)
    for name, rows in (("trajectories.csv", records), ("endpoints.csv", summary),
                       ("starting-partitions.csv", starts), ("catchment-districts.csv", districts)):
        write(OUTPUT / name, rows)
    plot(records)
    print(f"{len(summary)} trajectories, {len(records)} years")


def plot(records):
    fig, axes = plt.subplots(3, 2, figsize=(11, 9), sharex=True, sharey=True, layout="constrained")
    for region_index, region in enumerate(REGIONS):
        for count in (1, 2, 3):
            ax = axes[count - 1, region_index]
            for arm in ("baseline", "frontier", "tilly", "hydraulic", "combined", "dispersed_combined"):
                data = [r["states"] for r in records
                        if (r["region"], r["starting_states"], r["arm"]) == (region, count, arm)]
                ax.plot(np.arange(1, PERIODS + 1), np.reshape(data, (-1, PERIODS)).mean(axis=0),
                        label=arm.replace("_", " ").capitalize())
            ax.axvspan(12, 14, color="#d8d8d0", alpha=.5)
            ax.set_title(f"{region.title()} · start with {count}")
            ax.set_ylabel("Mean number of states")
    for ax in axes[-1]:
        ax.set_xlabel("Model year")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3, frameon=False)
    fig.savefig(OUTPUT / "state-trajectories.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    main()
