"""Browser-free paired fiscal viability experiment on schematic historical grids."""
import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as Polygon
from matplotlib.colors import ListedColormap
import mesa
import numpy as np

ROOT = Path(__file__).resolve().parent
STEP = 1.25
WINDOWS = {"china": (98, 123, 21, 42), "europe": (-11, 41, 36, 68)}
PRESSURES = [0, .25, .5, .75, 1, 1.25, 1.5]


@dataclass(frozen=True)
class Seat:
    jurisdiction: str
    name: str
    lon: float
    lat: float


def load_geography(region):
    with (ROOT / "data/anchors.csv").open(newline="") as handle:
        seats = [
            Seat(row["jurisdiction"], row["seat"], float(row["lon"]), float(row["lat"]))
            for row in csv.DictReader(handle) if row["region"] == region
        ]
    west, east, south, north = WINDOWS[region]
    x, y = np.meshgrid(np.arange(west + STEP / 2, east, STEP),
                       np.arange(south + STEP / 2, north, STEP))
    points = np.column_stack((x.ravel(), y.ravel()))
    coast = json.loads((ROOT / "data/ne_110m_land.geojson").read_text())
    land = np.zeros(len(points), dtype=bool)
    for feature in coast["features"]:
        geometry = feature["geometry"]
        polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
        for outer, *holes in polygons:
            covered = Polygon(outer).contains_points(points)
            for hole in holes:
                covered &= ~Polygon(hole).contains_points(points)
            land |= covered
    lon = np.array([seat.lon for seat in seats])
    lat = np.array([seat.lat for seat in seats])
    distance = np.hypot((x.ravel()[:, None] - lon) * np.cos(np.deg2rad(lat)),
                        y.ravel()[:, None] - lat)
    # A radius clips distant hinterlands. Nearest seats are schematic jurisdiction labels.
    mask = (land & (distance.min(axis=1) <= 7)).reshape(x.shape)
    owner = distance.argmin(axis=1).reshape(x.shape)
    # Keep coastal capitals in the experiment even when the coarse raster misses their land.
    for index, seat in enumerate(seats):
        col = np.argmin(abs(x[0] - seat.lon))
        row = np.argmin(abs(y[:, 0] - seat.lat))
        mask[row, col] = True
        owner[row, col] = index
    return x, y, mask, owner, seats


class LandCell(mesa.Agent):
    def __init__(self, model, row, col):
        super().__init__(model)
        self.lon = model.x[row, col]
        self.lat = model.y[row, col]
        self.owner = model.owner[row, col]
        self.area_weight = np.cos(np.deg2rad(self.lat))
        model.grid.place_agent(self, (col, row))


class Atlas(mesa.Model):
    def __init__(self, region, seed):
        super().__init__(seed=seed)
        self.x, self.y, self.mask, self.owner, self.seats = load_geography(region)
        height, width = self.x.shape
        self.grid = mesa.space.MultiGrid(width, height, torus=False)
        cells = [LandCell(self, row, col) for row, col in zip(*np.where(self.mask))]
        lon = np.array([cell.lon for cell in cells])
        lat = np.array([cell.lat for cell in cells])
        self.assignment = np.array([cell.owner for cell in cells])
        self.weight = np.array([cell.area_weight for cell in cells]) * self.rng.lognormal(0, .24, len(cells))
        self.weight /= self.weight.sum()
        self.alpha = self.rng.uniform(.75, 1.25)
        self.beta = self.rng.uniform(.8, 1.5)
        self.theta = self.rng.uniform(.8, 1.4)
        self.delta = self.rng.uniform(.5, .7)
        self.tax = self.rng.uniform(.65, .85)
        # Competition floor is a per-jurisdiction cost share, not an estimated equilibrium.
        self.competition = self.rng.uniform(.025, .12)
        self.cost_distance = np.stack([
            np.hypot((lon - seat.lon) * np.cos(np.deg2rad((lat + seat.lat) / 2)),
                     lat - seat.lat) / 17
            for seat in self.seats
        ])
        self.edge_distances = np.array([
            (lat.max() - lat) / 17,
            (lat - lat.min()) / 17,
            (lon - lon.min()) * np.cos(np.deg2rad(lat)) / 17,
            (lon.max() - lon) * np.cos(np.deg2rad(lat)) / 17,
        ])

    def compare(self, intensity, concentration):
        fractions = np.array([concentration + (1 - concentration) / 4] + [(1 - concentration) / 4] * 3)
        # A regional exposure index at each cell, with distance attenuation.
        exposure = (intensity * fractions[:, None] *
                    np.exp(-self.alpha * self.edge_distances)).sum(axis=0)

        def solve(indices, candidates, competition):
            weight = self.weight[indices]
            base = self.tax * weight.sum()
            best = None
            for seat in candidates:
                load = exposure[indices]
                need = np.where(load > 0, load + self.beta * self.cost_distance[seat, indices] ** 2, 0)
                rank = np.argsort(need)
                threshold = need[rank[np.searchsorted(np.cumsum(weight[rank]), self.delta * weight.sum())]]
                cost = self.theta * threshold ** 2 * weight.sum() + competition * base
                if best is None or cost < best[0]:
                    best = cost, base - cost, need <= threshold, seat
            return best

        indices = np.arange(self.assignment.size)
        unified = solve(indices, range(len(self.seats)), 0)
        divided = np.zeros(indices.size, dtype=bool)
        cost, viable, active = 0.0, True, []
        for seat in range(len(self.seats)):
            members = indices[self.assignment == seat]
            if not members.size:
                continue
            spending, surplus, protected, _ = solve(members, [seat], self.competition)
            divided[members] = protected
            cost += spending
            viable &= bool(surplus >= 0)
            active.append(seat)
        return (unified[0], bool(unified[1] >= 0), unified[2], [unified[3]]), (cost, viable, divided, active)


def output_map(model, path, region, intensity, concentration, comparison):
    fig, axes = plt.subplots(1, 3, figsize=(15, 5), layout="constrained")
    maps = [model.owner[model.mask], *[result[2] for result in comparison]]
    titles = ["Nearest-seat jurisdictions", "One government", "Multiple governments"]
    result_labels = [
        f"{'Within budget' if result[1] else 'Over budget'} · cost {result[0]:.2f}"
        for result in comparison
    ]
    for index, (ax, values, title) in enumerate(zip(axes, maps, titles)):
        raster = np.full(model.x.shape, np.nan)
        raster[model.mask] = values
        cmap = "tab20" if index == 0 else ListedColormap(["#b47154", "#4c806b"])
        ax.pcolormesh(model.x, model.y, raster, cmap=cmap, shading="nearest",
                      vmin=0, vmax=len(model.seats) - 1 if not index else 1,
                      linewidth=.16, edgecolors="#e9e6dd", antialiased=True)
        seats = range(len(model.seats)) if not index else comparison[index - 1][3]
        for seat in seats:
            point = model.seats[seat]
            ax.scatter(point.lon, point.lat, marker="D", s=13, color="#202920", zorder=3)
            if index < 2:
                ax.annotate(point.name, (point.lon, point.lat), xytext=(3, 3),
                            textcoords="offset points", fontsize=5.5)
        ax.set_title(title if not index else f"{title}\n{result_labels[index - 1]}", fontsize=11)
        ax.set_aspect(1 / np.cos(np.deg2rad(np.mean(model.y))))
        ax.set_xlabel("Longitude")
        if not index:
            ax.set_ylabel("Latitude")
    fig.suptitle(f"{region.title()} · c. 1750 reference seats · pressure {intensity:.2f} · north bias {concentration:.0%}")
    fig.text(.5, .01, "Green: target coverage at required spending. Rust: exposed. Diamonds: seats. Territories and population are schematic.",
             ha="center", fontsize=8)
    fig.savefig(path, dpi=175)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--draws", type=int, default=24)
    parser.add_argument("--output", type=Path, default=ROOT / "grid-results")
    args = parser.parse_args()
    if args.draws < 1:
        parser.error("--draws must be at least 1")
    args.output.mkdir(parents=True, exist_ok=True)
    records = []
    for region in WINDOWS:
        for draw in range(args.draws):
            model = Atlas(region, args.seed + draw)
            for intensity in PRESSURES:
                for concentration in [0, .5, 1]:
                    comparison = model.compare(intensity, concentration)
                    for arrangement, (cost, viable, protected, seats) in zip(["one", "multiple"], comparison):
                        records.append(dict(region=region, seed=args.seed + draw, intensity=intensity,
                                            north_bias=concentration, arrangement=arrangement,
                                            alpha=model.alpha, beta=model.beta, theta=model.theta,
                                            delta=model.delta, tax=model.tax, competition=model.competition,
                                            cost=cost, viable=viable, protected=model.weight[protected].sum(),
                                            seats=";".join(model.seats[i].name for i in seats)))
            if draw == 0:
                with (args.output / f"{region}-grid.csv").open("w", newline="") as handle:
                    writer = csv.writer(handle)
                    writer.writerow(["lon", "lat", "nearest_jurisdiction", "population_weight", "tax_base"])
                    for index, ((row, col), weight) in enumerate(zip(zip(*np.where(model.mask)), model.weight)):
                        seat = model.seats[model.assignment[index]]
                        writer.writerow([model.x[row, col], model.y[row, col], seat.jurisdiction,
                                         weight, model.tax * weight])
                for concentration in [0, 1]:
                    path = args.output / f"{region}-{'north' if concentration else 'distributed'}.png"
                    output_map(model, path, region, .75, concentration, model.compare(.75, concentration))
    with (args.output / "paired-sweep.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=records[0])
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    main()
