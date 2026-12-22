# Electronic Appendix C. Complete source listings

The executable copies in the research package are canonical. Regenerate this display with `python paper/build_appendix.py`. Input data recipes accompany each run in the runbook.

## model/app.js

[Executable source](../model/app.js)

~~~~javascript
const byId = id => document.getElementById(id);
const pressure = byId('pressure');
const concentration = byId('concentration');
const seedInput = byId('seed');
const landscape = byId('landscape');
const metric = byId('metric');
const intensities = [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.6];
const concentrations = [0, 0.25, 0.5, 0.75, 1];
const pct = value => Math.round(value * 100) + '%';
const number = value => value.toFixed(2);
let sweep = [];
let timer;

function seed() {
  return Math.min(999999, Math.max(1, Math.trunc(Number(seedInput.value)) || 1));
}

function mapCard(name, result) {
  const figure = document.createElement('figure');
  const heading = document.createElement('h3');
  heading.textContent = name;
  const canvas = document.createElement('canvas');
  canvas.width = WIDTH * 28;
  canvas.height = HEIGHT * 28;
  canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', name + ', ' + pct(result.protected) + ' of the population protected');
  const ctx = canvas.getContext('2d');
  for (const regime of result.regimes) {
    for (const { cell, threshold } of regime.ranked) {
      const lightness = 61 - cell.terrain * 14;
      const hue = threshold <= regime.investment ? 152 : 20;
      ctx.fillStyle = `hsl(${hue} 30% ${lightness}%)`;
      ctx.fillRect(cell.col * 28, cell.row * 28, 27, 27);
    }
  }
  if (result.regimes.length > 1) {
    ctx.fillStyle = '#252b24';
    ctx.fillRect(canvas.width / 2 - 1, 0, 2, canvas.height);
  }
  for (const { capital } of result.regimes) {
    ctx.save();
    ctx.translate(capital.x * canvas.width, capital.y * canvas.height);
    ctx.rotate(Math.PI / 4);
    ctx.fillStyle = '#252b24';
    ctx.fillRect(-6, -6, 12, 12);
    ctx.strokeStyle = '#fff';
    ctx.strokeRect(-6, -6, 12, 12);
    ctx.restore();
  }
  const caption = document.createElement('figcaption');
  caption.innerHTML = `<strong>${result.viable ? 'Viable' : 'Over budget'}</strong> · ${pct(result.protected)} protected · ${number(result.cost)} spending`;
  figure.append(heading, canvas, caption);
  return figure;
}

function renderWorld() {
  const intensity = Number(pressure.value);
  const share = Number(concentration.value);
  byId('pressure-value').value = number(intensity);
  byId('concentration-value').value = pct(share);
  byId('split').textContent = `Frontier pressure · West ${number(intensity * (1 + share) / 2)} · East ${number(intensity * (1 - share) / 2)}`;
  const sample = world(seed(), landscape.value);
  const { united, divided } = evaluate(sample, intensity, share, true);
  byId('maps').replaceChildren(mapCard('One empire', united), mapCard('Two states', divided));

  const values = reference(intensity);
  byId('reference').innerHTML = `<div><strong>${number(values.one)}</strong>Empire investment, one-sided</div>
    <div><strong>${number(2 * values.low)}</strong>One-sided investment threshold</div>
    <div><strong>${number(values.competition)}</strong>Investment per state, no threat</div>
    <div><strong>${number(values.distance)}</strong>Capital separation, no threat</div>`;
}

function buildSweep() {
  const worlds = Array.from({ length: 24 }, (_, i) => world(seed() + i * 101, landscape.value));
  sweep = concentrations.map(share => intensities.map(intensity => {
    let viability = 0;
    let coverage = 0;
    let cost = 0;
    for (const sample of worlds) {
      const { united, divided } = evaluate(sample, intensity, share);
      viability += Number(united.viable) - Number(divided.viable);
      coverage += united.protected - divided.protected;
      cost += divided.cost - united.cost;
    }
    return { viability: viability / worlds.length, coverage: coverage / worlds.length, cost: cost / worlds.length };
  }));
  renderGrid();
}

function renderGrid() {
  if (!sweep.length) return;
  const table = document.createElement('table');
  table.setAttribute('aria-label', 'Paired-world comparison by pressure and western concentration');
  table.innerHTML = '<thead><tr><th scope="col">West bias</th>' +
    intensities.map(x => `<th scope="col">${number(x)}</th>`).join('') + '</tr></thead>';
  const body = table.createTBody();
  const mode = metric.value;
  const scale = Math.max(0.01, ...sweep.flat().map(cell => Math.abs(cell[mode])));
  const perPoint = mode !== 'cost';
  byId('matrix-caption').textContent = 'Green favors one empire. Rust favors two states. ' +
    (mode === 'viability' ? 'Values are differences in viability rates, in percentage points.'
      : mode === 'coverage' ? 'Values are differences in protected population share, in percentage points.'
        : 'Values are differences in spending, in model revenue units. Lower spending is favored.');
  concentrations.forEach((share, row) => {
    const tr = body.insertRow();
    const label = document.createElement('th');
    label.scope = 'row';
    label.textContent = pct(share);
    tr.append(label);
    intensities.forEach((intensity, col) => {
      const value = sweep[row][col][mode];
      const display = perPoint ? Math.round(value * 100) : Number(value.toFixed(2));
      const button = document.createElement('button');
      button.textContent = (display > 0 ? '+' : '') + display;
      button.style.background = display === 0 ? '#eae8da' :
        `hsl(${value > 0 ? 150 : 19} 32% ${92 - 34 * Math.abs(value) / scale}%)`;
      button.setAttribute('aria-label', `Pressure ${number(intensity)}, west bias ${pct(share)}, difference ${button.textContent}`);
      button.setAttribute('aria-pressed', intensity === Number(pressure.value) && share === Number(concentration.value));
      button.onclick = () => {
        pressure.value = intensity;
        concentration.value = share;
        renderWorld();
        renderGrid();
        byId('matrix').querySelector('[aria-pressed="true"]').focus();
      };
      tr.insertCell().append(button);
    });
  });
  byId('matrix').replaceChildren(table);
}

function scheduleSweep() {
  renderWorld();
  clearTimeout(timer);
  byId('matrix').replaceChildren();
  byId('matrix-caption').textContent = 'Running paired worlds…';
  timer = setTimeout(buildSweep, 20);
}

for (const slider of [pressure, concentration]) slider.addEventListener('input', () => {
  renderWorld();
  renderGrid();
});
seedInput.addEventListener('change', () => {
  seedInput.value = seed();
  scheduleSweep();
});
landscape.addEventListener('change', scheduleSweep);
metric.addEventListener('change', renderGrid);
scheduleSweep();
~~~~

## model/audit_equilibrium.py

[Executable source](../model/audit_equilibrium.py)

~~~~python
"""Check the paper's no-threat equilibrium against Appendix A.1's border rule."""
import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Game:
    income: float
    beta: float
    theta: float

    def border(self, left_seat, right_seat, left_spend, right_spend):
        gap = right_seat - left_seat
        if gap <= 0:
            raise ValueError("This check requires distinct ordered seats")
        change = left_spend - right_spend
        if change > self.beta * gap**2:
            return 1.0
        if change < -self.beta * gap**2:
            return 0.0
        return (left_seat + right_seat) / 2 + change / (2 * self.beta * gap)

    def payoff(self, left_seat, right_seat, left_spend, right_spend):
        return self.income * self.border(left_seat, right_seat, left_spend, right_spend) - (
            self.theta * left_spend**2
        )

    def audit(self, distance):
        left, right = (1 - distance) / 2, (1 + distance) / 2
        distance = right - left
        spend = self.income / (4 * self.beta * self.theta * distance)
        payoff = self.payoff(left, right, spend, spend)
        collapse_threshold = spend + self.beta * distance**2
        # The takeover inequality in Appendix A.1 is strict. Use a small
        # explicit increment and record its realized payoff as well as the limit.
        deviation = collapse_threshold + max(1e-9, collapse_threshold * 1e-8)
        deviation_border = self.border(left, right, deviation, spend)
        gain = self.payoff(left, right, deviation, spend) - payoff
        gain_limit = self.income - self.theta * collapse_threshold**2 - payoff
        step = min(spend, self.beta * distance**2) * .01
        assert payoff > self.payoff(left, right, spend + step, spend)
        assert payoff > self.payoff(left, right, spend - step, spend)
        assert deviation_border == 1.0
        assert self.border(left, right, spend, deviation) == 0.0
        return dict(distance=distance, left_seat=left, right_seat=right, equilibrium_spending=spend,
                    equilibrium_payoff=payoff, deviation_spending=deviation,
                    deviation_payoff=payoff + gain, deviation_gain=gain, gain_limit=gain_limit,
                    profitable_deviation=gain > 0)


def run():
    paper = Game(1500, 100, 1)
    distance = (paper.income / (4 * paper.theta * paper.beta**2)) ** (1 / 3)
    example = paper.audit(distance)
    assert abs(example["left_seat"] - .332642) < 1e-6
    assert abs(example["equilibrium_spending"] - 11.203512) < 1e-6
    assert abs(example["gain_limit"] / paper.income - (.5 - .75 * distance)) < 1e-10
    print("Appendix A.6 parameters, no-threat continuation")
    for key, value in example.items():
        print(f"{key:24s} {value:.8f}" if isinstance(value, float) else f"{key:24s} {value}")

    rows = []
    for i in range(5, 100):
        distance = i / 100
        game = Game(4 * distance**3, 1, 1)
        result = game.audit(distance)
        expected = game.income * (.5 - .75 * distance)
        assert abs(result["gain_limit"] - expected) < 1e-10
        assert result["profitable_deviation"] == (distance < 2 / 3)
        rows.append(result)

    path = Path(__file__).resolve().parent / "grid-results" / "equilibrium-audit.csv"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Verified local optimality and the collapse-deviation threshold in {len(rows)} cases")


if __name__ == "__main__":
    run()
~~~~

## model/grid_atlas.py

[Executable source](../model/grid_atlas.py)

~~~~python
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
~~~~

## model/hydraulic/alliance_experiment.py

[Executable source](../model/hydraulic/alliance_experiment.py)

~~~~python
"""Two-state survival with fiscal learning and voluntary alliances."""
import argparse
from itertools import product
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from polity_experiment import DISTRICTS, Geography, REGIONS, partition, write

OUT = Path(__file__).resolve().parent / "alliance-results"
ARMS = {"rivalry": (False, False), "tilly": (True, False),
        "alliance": (False, True), "tilly_alliance": (True, True)}
PROFILES = {"north": 1, "dispersed": 2}
BASE = .10


def initial_states(geo, seeds):
    memberships = []
    for seed in seeds:
        two = partition(set(range(DISTRICTS)), geo.edges, geo.weight, 2, np.random.default_rng(seed))
        membership = np.array([[i in group for i in range(DISTRICTS)] for group in two], dtype=float)
        memberships.append(membership)
    ownership = np.stack(memberships)
    output = ownership * geo.income
    weights = ownership @ geo.weight
    market = (ownership @ (geo.market * geo.weight)) / weights
    span = np.empty_like(weights)
    for draw, membership in enumerate(ownership):
        for state in range(2):
            cells = np.flatnonzero(membership[state])
            span[draw, state] = (geo.distance[np.ix_(cells, cells)] @ geo.weight[cells]).min()
    exposure = {name: ownership @ geo.exposure[index] for name, index in PROFILES.items()}
    assert np.allclose(weights.sum(axis=1), 1)
    assert all(np.allclose(value.sum(axis=1), 1) for value in exposure.values())
    return output, weights, market, span, exposure


def sample(seeds, years):
    fields = ("pressure", "rivalry", "overhead", "reach", "efficiency", "treaty_cost",
              "credit", "reserves", "learning", "interest")
    ranges = ((.04, .22), (.05, .95), (.01, .028), (.035, .10), (.10, .42), (.012, .035),
              (.6, 2), (.3, 1.3), (.015, .14), (.015, .045))
    climate, external, contests, parameters = [], [], [], []
    for seed in seeds:
        rng = np.random.default_rng(30000 + seed)
        p = [rng.uniform(lo, hi) for lo, hi in ranges]
        harvest = rng.uniform(.83, 1.17, (years, DISTRICTS))
        first = rng.integers(10, 36)
        while first < years:
            harvest[first:first + 3] *= rng.uniform(.55, .80)
            first += rng.integers(25, 71)
        phase = rng.uniform(.60, 1.40, (years + 15) // 16)
        threat = np.repeat(phase, 16)[:years] * rng.uniform(.65, 1.35, years)
        rivalry = rng.uniform(.70, 1.30, years)
        climate.append(harvest)
        external.append(threat)
        contests.append(rivalry)
        parameters.append(p)
    return (np.stack(climate, axis=1), np.stack(external, axis=1), np.stack(contests, axis=1),
            dict(zip(fields, np.asarray(parameters).T)))


def run(geography, harvest, threat, rivalry_shocks, p, profile, learning, alliances):
    endowment, weight, market, span, exposures = geography
    exposure = exposures[profile]
    years, n = threat.shape
    standing = np.ones(n, dtype=bool)
    failure_year = np.zeros(n, dtype=int)
    failure_state = np.zeros(n, dtype=int)
    strikes = np.zeros((n, 2), dtype=int)
    capacity = np.full((n, 2), BASE)
    annual_tax = endowment.sum(axis=2) * (.20 + BASE)
    limit = annual_tax * p["credit"][:, None]
    upper = annual_tax * p["reserves"][:, None]
    balance = upper / 2
    pact_years = np.zeros(n, dtype=int)
    active_years = np.zeros(n, dtype=int)
    previous_pact = np.zeros(n, dtype=bool)
    snapshots = []
    trajectory = np.empty(years, dtype=int)
    admin = p["overhead"][:, None] + p["reach"][:, None] * span
    for t in range(years):
        active_years += standing
        exposed_cost = (p["pressure"] * threat[t])[:, None] * exposure / np.sqrt(.22 + weight)
        contest = np.clip(p["rivalry"] * rivalry_shocks[t], 0, 1)
        # Forgone rivalry expenses help make a treaty worthwhile for a less-exposed partner.
        contest_cost = .24 * annual_tax * contest[:, None]
        separate = exposed_cost + contest_cost
        pact_cost = ((1 - p["efficiency"][:, None]) * exposed_cost + .40 * contest_cost +
                     p["treaty_cost"][:, None] * weight * np.where(previous_pact, .70, 1.0)[:, None])
        pact = standing & alliances & np.all(pact_cost <= separate, axis=1)
        assert np.all(pact_cost[pact] <= separate[pact])
        pact_years += pact
        previous_pact = pact
        target = BASE + .33 * market * contest[:, None] * np.where(pact, .55, 1.0)[:, None]
        target = target if learning else np.full_like(target, BASE)
        increment = np.where(standing[:, None], p["learning"][:, None] * (target - capacity), 0)
        # Building a stock of trained fiscal staff diverts current resources.
        training = endowment.sum(axis=2) * np.maximum(increment, 0) * .30
        revenue = np.einsum("nsi,ni->ns", endowment, harvest[t]) * (.20 + capacity)
        debt_service = np.maximum(-balance, 0) * p["interest"][:, None]
        spending = np.where(pact[:, None], pact_cost, separate)
        would_balance = balance + revenue - admin - spending - debt_service - training
        strikes = np.where((would_balance < -limit) & standing[:, None], strikes + 1, 0)
        newly_failed = standing & np.any(strikes >= 3, axis=1)
        failure_year[newly_failed] = t + 1
        failure_state[newly_failed] = (
            (strikes[newly_failed, 0] >= 3).astype(int) + 2 * (strikes[newly_failed, 1] >= 3)
        )
        balance = np.where(standing[:, None], np.clip(would_balance, -limit, upper), balance)
        capacity += increment
        standing &= ~newly_failed
        trajectory[t] = standing.sum()
        if t + 1 in (30, 100, 500, 1000, years):
            snapshots.append((t + 1, standing.copy()))
    assert np.all(np.diff(trajectory) <= 0)
    assert np.all(pact_years <= active_years)
    assert standing.sum() == np.sum(failure_year == 0)
    return failure_year, failure_state, capacity, balance, pact_years, active_years, trajectory, snapshots


def optional_median(values):
    return float(np.median(values)) if len(values) else ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draws", type=int, default=384)
    parser.add_argument("--years", type=int, default=2000)
    args = parser.parse_args()
    if args.draws < 2 or args.years < 1000:
        parser.error("Use at least two draws and 1,000 years")
    seeds = list(range(7, 7 + args.draws))
    OUT.mkdir(exist_ok=True)
    harvest, threat, rivalry, p = sample(seeds, args.years)
    summaries, rows, contrasts, times, survival_pairs, starts = [], [], [], [], [], []
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.8), sharex=True, sharey=True, layout="constrained")
    for region, region_index in zip(REGIONS, range(len(REGIONS))):
        geo = Geography.load(region)
        geography = initial_states(geo, seeds)
        for i, seed in enumerate(seeds):
            starts.append(dict(region=region, seed=seed, state_1_population_share=geography[1][i, 0],
                               state_1_tax_base_share=geography[0][i, 0].sum(),
                               state_1_north_exposure=geography[4]["north"][i, 0],
                               state_1_dispersed_exposure=geography[4]["dispersed"][i, 0]))
        for profile_index, profile in enumerate(PROFILES):
            ax = axes[profile_index, region_index]
            results = {}
            for arm, (learning, alliances) in ARMS.items():
                failed, loser, capacity, balance, pacts, active, trajectory, snapshots = run(
                    geography, harvest, threat, rivalry, p, profile, learning, alliances
                )
                results[arm] = (failed, pacts, active, capacity)
                ax.step(np.arange(1, args.years+1), trajectory / args.draws, where="post",
                        label=arm.replace("_", " + ").title())
                for year, status in snapshots:
                    times.append(dict(region=region, profile=profile, arm=arm,
                                      year=year, both_alive=int(status.sum())))
                survived = failed == 0
                summaries.append(dict(region=region, profile=profile, arm=arm,
                                      both_alive_at_end=int(survived.sum()), draws=args.draws,
                                      median_first_failure_year=optional_median(failed[~survived]),
                                      ever_allied=int(sum(pacts > 0)),
                                      median_allied_share_survivors=optional_median(pacts[survived]/active[survived])))
                for i, seed in enumerate(seeds):
                    rows.append(dict(region=region, profile=profile, arm=arm, seed=seed,
                                     first_failure_year=failed[i] or "", failed_state=loser[i] or "",
                                     years_observed=active[i], alliance_years=pacts[i],
                                     state_1_capacity=capacity[i, 0], state_2_capacity=capacity[i, 1],
                                     state_1_balance=balance[i, 0], state_2_balance=balance[i, 1],
                                     **{key: values[i] for key, values in p.items()}))
            for name, treated, control in [
                ("learning_with_alliance", "tilly_alliance", "alliance"),
                ("learning_without_alliance", "tilly", "rivalry"),
                ("alliance_with_learning", "tilly_alliance", "tilly"),
                ("alliance_without_learning", "alliance", "rivalry"),
            ]:
                first, second = results[treated][0], results[control][0]
                gain = (first == 0) & (second > 0)
                loss = (first > 0) & (second == 0)
                for label, subset in (("all", np.ones(args.draws, dtype=bool)),
                                      ("low_pressure", p["pressure"] < .10),
                                      ("mid_pressure", (p["pressure"] >= .10) & (p["pressure"] < .16)),
                                      ("high_pressure", p["pressure"] >= .16)):
                    contrasts.append(dict(region=region, profile=profile, contrast=name, band=label,
                                          draws=int(subset.sum()), saves_both=int((subset & gain).sum()),
                                          loses_pair=int((subset & loss).sum()),
                                          both_survive=int((subset & (first == 0) & (second == 0)).sum()),
                                          neither_pair_survives=int((subset & (first > 0) & (second > 0)).sum()),
                                          median_counterfactual_failure_if_saved=optional_median(second[subset & gain])))
                for index in np.flatnonzero(gain):
                    survival_pairs.append(dict(region=region, profile=profile, contrast=name,
                                               seed=seeds[index], first_failure_in_control=second[index],
                                               treated_alliance_share=results[treated][1][index] / args.years,
                                               pressure=p["pressure"][index], rivalry=p["rivalry"][index],
                                               learning=p["learning"][index]))
            ax.set(title=f"{region.title()} · {profile} pressure", ylim=(0, 1.02))
            if region_index == 0:
                ax.set_ylabel("Share with both states alive")
            if profile_index == 1:
                ax.set_xlabel("Synthetic year")
        print(f"{region}: {args.draws * len(ARMS) * len(PROFILES):,} two-state runs", flush=True)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=4, frameon=False)
    fig.savefig(OUT / "two-state-survival.png", dpi=170)
    for name, values in [("endpoints.csv", rows), ("summary.csv", summaries), ("checkpoints.csv", times),
                         ("paired-effects.csv", contrasts), ("saved-pairs.csv", survival_pairs),
                         ("starting-partitions.csv", starts)]:
        if values:
            write(OUT / name, values)


if __name__ == "__main__":
    main()
~~~~

## model/hydraulic/cascade_experiment.py

[Executable source](../model/hydraulic/cascade_experiment.py)

~~~~python
"""Abstract fiscal consolidation, political challenges and territorial succession."""
import argparse
from itertools import product
from pathlib import Path

import numpy as np

from crisis_experiment import PARAMETERS, layers, sample
from polity_experiment import DISTRICTS as D, Geography, REGIONS, partition, write

OUT = Path(__file__).resolve().parent / "cascade-results"
WINDOW = 25
BUILDUP = 50
SUCCESSION_DELAY = 12
AFTER_SUCCESSION = 40


def compile_network(adjacency):
    """Connected components for each possible set of tree districts."""
    pieces = {}
    for mask in range(1 << D):
        unused = {i for i in range(D) if mask & (1 << i)}
        components = []
        while unused:
            start = min(unused)
            unused.remove(start)
            stack = [start]
            group = [start]
            while stack:
                for j in np.flatnonzero(adjacency[stack.pop()]):
                    if j in unused:
                        unused.remove(j)
                        stack.append(j)
                        group.append(j)
            components.append(np.array(sorted(group), dtype=int))
        pieces[mask] = components
    return pieces


def scenarios(seeds, years):
    draws = [sample(seed, years) for seed in seeds]
    parameters = {name: np.array([r[0][name] for r in draws]) for name in PARAMETERS}
    hazards = [np.stack([r[i] for r in draws], axis=1) for i in range(1, 6)]
    processes = np.stack([np.random.default_rng(seed + 43000).random((years, 4))
                          for seed in seeds], axis=1)
    return parameters, *hazards, processes


def starts(geo, seeds, count):
    initial = np.empty((len(seeds), D), dtype=int)
    for row, seed in enumerate(seeds):
        for state, cells in enumerate(partition(set(range(D)), geo.edges, geo.weight,
                                               count, np.random.default_rng(seed))):
            initial[row, list(cells)] = state
    return initial


def simulate(geo, regional, components, initial, world, reinvest, coalition, hazards, spatial=None, institutions=None, spoils=None):
    risk, basin, adjacency = regional
    p, storm, harvest, pandemic, revolt_draw, opportunity, political = world
    n, years = len(initial), len(harvest)
    rr = np.arange(n)[:, None]
    ids = np.arange(D)
    bits = 1 << ids
    owner = initial.copy()
    stock = np.zeros((n, D))
    cash = np.zeros_like(stock)
    debt_stress = np.zeros_like(stock)
    authority = np.full_like(stock, .82)
    labor = np.ones_like(stock)
    acquired = np.zeros_like(owner, dtype=bool)
    takeover_loss = np.zeros_like(stock)
    first_unified = np.zeros(n, dtype=int)
    succession = np.zeros(n, dtype=int)
    succession_applied = np.zeros(n, dtype=bool)
    first_break_after_unity = np.zeros(n, dtype=int)
    last_n_states = (owner[:, :, None] == ids).any(axis=1).sum(axis=1)
    initial_count = int(last_n_states[0])
    events, checkpoints = [], []
    challenge_counts = np.zeros((n, years), dtype=np.int8)
    absorption_counts = np.zeros_like(challenge_counts)
    gains = np.zeros_like(challenge_counts)
    rebellions = np.zeros_like(challenge_counts)
    losers_shocked = np.zeros_like(challenge_counts, dtype=bool)
    for t in range(years):
        year = t+1
        members = owner[:, :, None] == ids
        present = members.any(axis=1)
        weight = members.transpose(0, 2, 1) @ geo.weight
        base = members.transpose(0, 2, 1) @ geo.income
        seat = np.argmax(np.where(members, geo.income[None, :, None], -1), axis=1)
        reach = geo.distance[seat[rr, owner], ids]
        flood = ((np.minimum(storm[t], storm[t][:, basin] + .045) < .027 * risk) & (hazards in (1, 2)))
        flood_loss = flood * p["flood_scale"][:, None] * (.72 + .28 * risk)
        labor += p["recovery"][:, None] * (1-labor)
        labor_loss = pandemic[t, :, None] * (.82 + .36*geo.market) * (hazards in (1, 3))
        if institutions is not None:
            flood_loss, labor_loss = institutions.shocks(t)
        labor *= 1 - labor_loss
        material = harvest[t] * labor * (1-flood_loss)
        if spoils is not None:
            material *= spoils.output_multiplier()
        output = geo.income * material
        succession_due = (first_unified > 0) & (year == first_unified + SUCCESSION_DELAY)
        succession[succession_due] = year
        succession_now = succession_due & (last_n_states == 1) & (first_break_after_unity == 0)
        succession_applied |= succession_now
        succession_strength = .36 + .23 * political[t, :, 2]
        stock[succession_now] *= 1-succession_strength[succession_now, None]
        authority[succession_now] *= 1-.45*succession_strength[succession_now, None]
        takeover_loss[succession_now] += .35 * succession_strength[succession_now, None]

        revenue = output * .32 * authority
        if institutions is not None:
            revenue = institutions.revenue(year, revenue, owner, members, present, cash, base,
                                           flood_loss, labor_loss, succession_now)
        receipts = np.einsum("ndk,nd->nk", members, revenue)
        old_receipts = np.einsum("ndk,nd->nk", members, revenue * (~acquired))
        frontier = np.einsum("ndk,d->nk", members, geo.exposure[1])
        frontier_cost = p["frontier"][:, None] * .54 * frontier / np.sqrt(.26+weight)
        if spatial is not None:
            masks = np.einsum("ndk,d->nk", members, bits)
            frontier_cost, seat = spatial.defense(masks)
            reach = spatial.distance[seat[rr, owner], ids]
        frontier_cost *= 1 + .23*np.clip(debt_stress, 0, 1)
        upkeep = present*(p["overhead"][:, None] * .50 + .012 * weight**1.35)
        upkeep += .12 * stock + frontier_cost
        if institutions is not None:
            upkeep += institutions.relief
        investable = receipts if reinvest else old_receipts
        invested = np.minimum(.26 * investable, .45 * np.maximum(receipts-upkeep, 0))
        stock = np.where(present, .88 * stock + invested, 0)
        raw_balance = cash + receipts - upkeep - invested - .016*np.maximum(-cash, 0)
        floor = -.21 * base
        unmet = np.maximum(floor - raw_balance, 0) / np.maximum(base, .025)
        debt_stress = np.where(present, .84*debt_stress + unmet + takeover_loss, 0)
        cash = np.where(present, np.clip(raw_balance, floor, .72*base), 0)
        if institutions is not None:
            institutions.fiscal_outcome(unmet, debt_stress, present)
        takeover_loss *= .52

        output_ratio = (members.transpose(0, 2, 1) @ output[:, :, None]).squeeze(axis=2) / np.maximum(base, .001)
        # Current resources and existing institutions both matter. Annual losses
        # can expose a rich state even when its accumulated capacity remains high.
        power = (.30*base*np.clip(output_ratio, .12, 1.25) + 1.80*stock +
                 .29*np.maximum(cash, 0)) / (1 + .75*debt_stress)
        border = adjacency & (owner[:, :, None] != owner[:, None, :])
        contact = members.transpose(0, 2, 1) @ border @ members
        np.einsum("nii->ni", contact)[:] = False
        lead = np.argmax(power, axis=1)
        lead_border = contact[np.arange(n), lead]
        threatened = (lead_border.sum(axis=1) >= 2) & (last_n_states >= 3)
        threatened &= (weight[np.arange(n), lead] > .30) & (political[t, :, 1] > .27)
        partner_pool = np.sum(power*lead_border, axis=1)
        defense_aid = np.where(
            threatened[:, None] & lead_border & coalition,
            .40*np.maximum(0, partner_pool[:, None]-power), 0
        )
        challenger = power[rr, owner][:, None, :]
        defenders = power[rr, owner][:, :, None]
        if spatial is not None:
            centers = seat[rr, owner]
            attacker_reach = spatial.distance[centers[:, None, :], ids[None, :, None]]
            defender_reach = spatial.distance[centers, ids]
            attacker_access = np.exp(-spatial.projection * attacker_reach**2)
            challenger = challenger * attacker_access
            defenders = defenders * np.exp(-spatial.projection * defender_reach**2)[:, :, None]
        aid = defense_aid[rr, owner][:, :, None] * (owner[:, None, :] == lead[:, None, None])
        margin = (challenger-defenders-aid) / np.maximum(challenger+defenders+aid, .025)
        if institutions is not None:
            margin = institutions.adjust_margin(margin, owner)
        best_neighbor = np.argmax(np.where(border, margin, -2), axis=2)
        odds_margin = np.take_along_axis(margin, best_neighbor[:, :, None], axis=2).squeeze(2)
        pressure_to_challenge = .018 + .21*np.clip(odds_margin-.10, 0, .7)
        local_debt = debt_stress[rr, owner]
        current_loss = np.maximum(1-material, 0)
        pressure_to_challenge += .075 * current_loss + .065 * np.clip(local_debt, 0, 1)
        if spatial is not None:
            access = np.take_along_axis(attacker_access, best_neighbor[:, :, None], axis=2).squeeze(2)
            pressure_to_challenge *= access
        challengers = border.any(axis=2) & (opportunity[t] < pressure_to_challenge)
        challenge_counts[:, t] = challengers.any(axis=1)
        revolt_pressure = 1.55*local_debt + .42*current_loss + .30*(.65-authority)
        if institutions is not None:
            revolt_pressure = institutions.adjust_rebellion(revolt_pressure, owner)
        breakaway = (members.sum(axis=1)[rr, owner] > 1) & (revolt_draw[t] <
            p["rebellion"][:, None] * np.clip(revolt_pressure, 0, .80))
        contest = challengers & (political[t, :, 0, None] <
                                 np.clip(.31 + .62*odds_margin + .19*current_loss, .025, .93))
        contested_cells = contest | breakaway
        choice = np.argmax(np.where(contested_cells, local_debt + .1*(1-opportunity[t]), -1), axis=1)
        for r in np.flatnonzero(contested_cells.any(axis=1)):
            cell = int(choice[r])
            loser = int(owner[r, cell])
            former = np.flatnonzero(owner[r] == loser)
            local_damage = float(current_loss[r, cell])
            garrison_shock = float(output_ratio[r, loser]) < .82
            rebels = bool(breakaway[r, cell])
            absorption = False
            if rebels:
                winner = int(np.flatnonzero(~present[r])[0])
                moved = np.array([cell])
                stock[r, winner] = 0
                cash[r, winner] = 0
                debt_stress[r, winner] = 0
                takeover_loss[r, winner] = 0
                new_state = True
            else:
                winner = int(owner[r, best_neighbor[r, cell]])
                # A single loss is normally local. A weak government can lose
                # the remaining state if challenges and fiscal failure coincide.
                collapse_index = (.43*max(float(odds_margin[r, cell]), 0) +
                                  .25*min(float(debt_stress[r, loser]), 1) +
                                  .19*(1-float(authority[r, cell])) + .18*local_damage +
                                  .17*(cell == seat[r, loser]))
                if spatial is not None:
                    # Distant portions of a rival are harder to administer after
                    # a local loss. This discounts wholesale absorption only.
                    remaining_reach = spatial.distance[seat[r, winner], former]
                    collapse_index -= .30 * (1 - np.average(
                        np.exp(-spatial.projection * remaining_reach**2), weights=geo.weight[former]
                    ))
                absorption = political[t, r, 3] < np.clip(collapse_index-.21, 0, .60)
                moved = former if absorption else np.array([cell])
                new_state = False
            if institutions is not None:
                institutions.transition(r, loser, winner, len(moved), len(former), rebels)
            if spoils is not None and not rebels:
                spoils.transfer(r, loser, winner, moved, former, cash, geo.income)
            owner[r, moved] = winner
            acquired[r, moved] = not new_state
            authority[r, moved] = .43 if rebels else .23
            takeover_loss[r, loser] += min(.25, geo.income[moved].sum())
            if not rebels:
                gains[r, t] = len(moved)
                if not np.any(owner[r] == loser):
                    absorption_counts[r, t] = 1
                losers_shocked[r, t] = garrison_shock or local_damage > .24
            else:
                rebellions[r, t] = 1
            # A successor's remaining districts must be connected. If a single
            # district cuts the tree, detached components become local successors.
            remaining = np.flatnonzero(owner[r] == loser)
            parts = components[int(bits[remaining].sum())]
            if len(parts) > 1:
                main = max(parts, key=lambda cells: geo.income[cells].sum())
                for component in parts:
                    if component is main:
                        continue
                    existing = set(owner[r])
                    new = next(k for k in range(D) if k not in existing)
                    if institutions is not None:
                        institutions.reset(r, new)
                    owner[r, component] = new
                    acquired[r, component] = False
                    authority[r, component] = .49
                    stock[r, new] = cash[r, new] = debt_stress[r, new] = takeover_loss[r, new] = 0
            if r == 0:
                events.append(dict(year=year, district=cell, prior=loser, recipient=winner,
                                   districts_changed=len(moved), breakaway=rebels,
                                   whole_state_absorbed=bool(absorption_counts[r, t]),
                                   defender_shocked=bool(losers_shocked[r, t])))
        local_stress = debt_stress[rr, owner]
        authority += .041 * (1-authority) * (1-np.clip(local_stress, 0, .95))
        authority -= authority * (.013*reach + .026*np.clip(local_stress, 0, 1) + .026*current_loss)
        authority = np.clip(authority, .05, 1)
        prior_count = last_n_states
        last_n_states = (owner[:, :, None] == ids).any(axis=1).sum(axis=1)
        if institutions is not None:
            institutions.record_year(prior_count, last_n_states, owner)
        new_unity = (last_n_states == 1) & (first_unified == 0)
        first_unified[new_unity] = year
        broken = (first_unified > 0) & (last_n_states > 1) & (first_break_after_unity == 0)
        first_break_after_unity[broken] = year
        if year == 1 or year % 100 == 0 or year == years:
            checkpoints.append(dict(year=year, mean_states=float(last_n_states.mean()),
                                    unified=int(sum(last_n_states == 1))))
    rapid, qin_like, durable, assessable = [], [], [], []
    first_gain, follow_on = [], []
    for index, t in enumerate(first_unified):
        positions = np.flatnonzero(gains[index])
        first = int(positions[0]) + 1 if positions.size else 0
        first_gain.append(first)
        follow_on.append(int((gains[index, first:first + WINDOW] > 0).sum())
                         if first and first + WINDOW <= years else "")
        window = slice(max(0, t-WINDOW), t)
        exits = absorption_counts[index, window].sum()
        districts = gains[index, window].sum()
        rapid.append(bool(t and districts >= 2 and exits >= 1))
        qin_like.append(bool(t >= BUILDUP and exits >= 3 and initial_count >= 3))
        s = succession[index]
        assessed = s > 0 and s + AFTER_SUCCESSION <= years
        assessable.append(assessed)
        loss = first_break_after_unity[index]
        durable.append(assessed and succession_applied[index] and (not loss or loss > s + AFTER_SUCCESSION))
    assert np.all(np.isin(owner, ids))
    for assignment in owner:
        assert all(len(components[int(bits[assignment == i].sum())]) == 1 for i in np.unique(assignment))
    return dict(first_unified=first_unified, final_states=last_n_states,
                challenges=challenge_counts.sum(axis=1), territorial_gains=(gains>0).sum(axis=1),
                districts_gained=gains.sum(axis=1), whole_absorptions=absorption_counts.sum(axis=1),
                breakaways=rebellions.sum(axis=1), shocked_defeats=losers_shocked.sum(axis=1),
                rapid=rapid, qin_like=qin_like, first_gain_year=first_gain,
                follow_on_gains_25_years=follow_on, succession_year=succession,
                succession_applied=succession_applied, first_break_after_unity=first_break_after_unity,
                succession_assessable=assessable, retained_after_succession=durable), checkpoints, events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--years", type=int, default=2000)
    parser.add_argument("--draws", type=int, default=48)
    parser.add_argument("--region", choices=REGIONS, required=True)
    args = parser.parse_args()
    if args.draws < 1 or args.years < 1:
        parser.error("years and draws must be positive")
    seeds = list(range(7, 7+args.draws))
    world = scenarios(seeds, args.years)
    geo = Geography.load(args.region)
    regional = layers(geo)
    components = compile_network(regional[2])
    summary, endpoints, path, events = [], [], [], []
    for count in (2, 7):
        initial = starts(geo, seeds, count)
        for reinvest, coalition, hazard in product((0, 1), repeat=3):
            identity = dict(region=args.region, starting_states=count, reinvest=reinvest,
                            coalition=coalition, natural_shocks=hazard)
            result, trace, example = simulate(geo, regional, components, initial, world,
                                             reinvest, coalition, hazard)
            for i, seed in enumerate(seeds):
                endpoints.append(dict(**identity, seed=seed, **{k: v[i] for k, v in result.items()}))
            path.extend(dict(**identity, **row) for row in trace)
            events.extend(dict(**identity, seed=7, **row) for row in example)
            unified = np.asarray(result["first_unified"])
            summary.append(dict(**identity, draws=args.draws,
                                ever_unified=int((unified>0).sum()),
                                end_unified=int((result["final_states"]==1).sum()),
                                median_first_unification=float(np.median(unified[unified>0])) if unified.any() else "",
                                **{f"mean_{k}": float(np.mean(result[k])) for k in
                                   ("challenges", "territorial_gains", "districts_gained", "whole_absorptions",
                                    "breakaways", "shocked_defeats")},
                                **{k: int(sum(result[k])) for k in
                                   ("rapid", "qin_like", "succession_assessable", "retained_after_succession")}))
            print(identity, "unified", int((unified>0).sum()), flush=True)
    OUT.mkdir(exist_ok=True)
    for file, rows in (("summary", summary), ("endpoints", endpoints), ("trajectories", path), ("events", events)):
        if rows:
            write(OUT / f"{args.region}-{file}.csv", rows)

if __name__ == "__main__":
    main()
~~~~

## model/hydraulic/cascade_geography.py

[Executable source](../model/hydraulic/cascade_geography.py)

~~~~python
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
~~~~

## model/hydraulic/cascade_hazards.py

[Executable source](../model/hydraulic/cascade_hazards.py)

~~~~python
"""Separate flood and pandemic effects in the seven-state fully enabled case."""

from cascade_experiment import OUT, Geography, REGIONS, compile_network, layers, scenarios, simulate, starts, write


def main():
    seeds = list(range(7, 55))
    world = scenarios(seeds, 2000)
    rows = []
    for region in REGIONS:
        geo = Geography.load(region)
        regional = layers(geo)
        components = compile_network(regional[2])
        initial = starts(geo, seeds, 7)
        for code, label in ((2, "floods_only"), (3, "pandemics_only")):
            outcome, _, _ = simulate(geo, regional, components, initial, world, 1, 1, code)
            rows.extend(dict(region=region, shocks=label, seed=seed,
                             **{key: v[i] for key, v in outcome.items()})
                        for i, seed in enumerate(seeds))
            print(f"{region}: {label} complete", flush=True)
    OUT.mkdir(exist_ok=True)
    write(OUT / "individual-hazards.csv", rows)

if __name__ == "__main__":
    main()
~~~~

## model/hydraulic/cascade_summary.py

[Executable source](../model/hydraulic/cascade_summary.py)

~~~~python
"""Check matched runs and produce contrasts for the consolidation experiment."""
import csv
from collections import defaultdict
from itertools import product
from statistics import mean

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from cascade_experiment import OUT, REGIONS, SUCCESSION_DELAY, write


def read(region, kind):
    with (OUT / f"{region}-{kind}.csv").open(newline="") as handle:
        return list(csv.DictReader(handle))


def metric(row, key):
    if key == "unified":
        return int(int(row["first_unified"]) > 0)
    if key in ("rapid", "qin_like", "retained_after_succession"):
        return int(row[key] in ("True", "1"))
    return int(row[key])


def main():
    rows = [row for region in REGIONS for row in read(region, "endpoints")]
    path = [row for region in REGIONS for row in read(region, "trajectories")]
    scenarios = defaultdict(dict)
    for row in rows:
        key = (row["region"], int(row["starting_states"]), int(row["seed"]))
        factors = tuple(int(row[k]) for k in ("reinvest", "coalition", "natural_shocks"))
        assert factors not in scenarios[key]
        scenarios[key][factors] = row
        assert 1 <= int(row["final_states"]) <= 12
        assert int(row["whole_absorptions"]) <= int(row["territorial_gains"]) <= int(row["challenges"])
        if int(row["succession_year"]):
            assert int(row["succession_year"]) == int(row["first_unified"]) + SUCCESSION_DELAY
        assert row["retained_after_succession"] == "False" or row["succession_assessable"] == "True"
    assert all(len(group) == 8 for group in scenarios.values())
    contrasts = []
    for region, count in product(REGIONS, (2, 7)):
        matching = [group for key, group in scenarios.items() if key[:2] == (region, count)]
        for index, label in enumerate(("reinvest", "coalition", "natural_shocks")):
            for other in product((0, 1), repeat=2):
                a, b = list(other), list(other)
                a.insert(index, 1)
                b.insert(index, 0)
                for key in ("unified", "qin_like", "whole_absorptions", "breakaways", "territorial_gains",
                            "follow_on_gains_25_years", "retained_after_succession"):
                    pairs = [(g[tuple(a)], g[tuple(b)]) for g in matching]
                    pairs = [(x, y) for x, y in pairs if key not in x or (x[key] and y[key])]
                    deltas = [metric(x, key) - metric(y, key) for x, y in pairs]
                    contrasts.append(dict(region=region, starting_states=count, lever=label,
                                          on="".join(map(str, a)), off="".join(map(str, b)),
                                          metric=key, paired_draws=len(deltas),
                                          mean_difference=mean(deltas) if deltas else "",
                                          positive=sum(d>0 for d in deltas), negative=sum(d<0 for d in deltas)))
    write(OUT / "paired-contrasts.csv", contrasts)
    fig, axes = plt.subplots(2, 2, sharex=True, sharey=True, figsize=(11, 8), layout="constrained")
    for col, region in enumerate(REGIONS):
        for i, count in enumerate((2, 7)):
            ax = axes[i, col]
            for reinvest, coalition, natural, label in [
                (0, 1, 1, "No reinvestment"), (1, 0, 1, "No coalition"),
                (1, 1, 0, "No natural shocks"), (1, 1, 1, "All mechanisms")
            ]:
                subset = [r for r in path if (r["region"], int(r["starting_states"]),
                          int(r["reinvest"]), int(r["coalition"]), int(r["natural_shocks"])) ==
                          (region, count, reinvest, coalition, natural)]
                ax.plot([int(r["year"]) for r in subset], [float(r["mean_states"]) for r in subset],
                        label=label)
            ax.set(title=f"{region.title()} · {count} starting states",
                   ylabel="Mean number of states", xlabel="Synthetic year")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=2, loc="outside lower center", frameon=False)
    fig.savefig(OUT / "consolidation.png", dpi=170)
    timing, axes = plt.subplots(2, 2, sharex=True, sharey=True, figsize=(11, 8), layout="constrained")
    years = np.arange(0, 401)
    for col, region in enumerate(REGIONS):
        for i, count in enumerate((2, 7)):
            ax = axes[i, col]
            for reinvest, coalition, natural, label in [
                (0, 1, 1, "No reinvestment"), (1, 0, 1, "No coalition"),
                (1, 1, 0, "No natural shocks"), (1, 1, 1, "All mechanisms")
            ]:
                bucket = [int(r["first_unified"]) for r in rows if (r["region"],
                          int(r["starting_states"]), int(r["reinvest"]), int(r["coalition"]),
                          int(r["natural_shocks"])) == (region, count, reinvest, coalition, natural)]
                observed = np.array(bucket)
                line = ((observed[:, None] > 0) & (observed[:, None] <= years)).mean(axis=0)
                ax.step(years, line, label=label, where="post")
            ax.set(title=f"{region.title()} · {count} starting states",
                   ylabel="Share ever unified", xlabel="Synthetic year", ylim=(0, 1.02))
    handles, labels = axes[0, 0].get_legend_handles_labels()
    timing.legend(handles, labels, ncol=2, loc="outside lower center", frameon=False)
    timing.savefig(OUT / "first-consolidation.png", dpi=170)
    print(f"Verified {len(rows):,} trajectories and {len(contrasts)} matched comparisons")

if __name__ == "__main__":
    main()
~~~~

## model/hydraulic/control_experiment.py

[Executable source](../model/hydraulic/control_experiment.py)

~~~~python
"""Paired hard-border and graduated-control fiscal integration experiment."""
import argparse
from itertools import product
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from crisis_experiment import PARAMETERS, layers, sample, setup
from polity_experiment import DISTRICTS as D, Geography, REGIONS, write

OUT = Path(__file__).resolve().parent / "control-results"
MODES = ("hard_instant", "hard_gradual", "overlapping")
PROFILES = {"north": 1, "dispersed": 2}
WINDOW = 50
TARGET = .60
SUSTAIN = 5


def inputs(seeds, years):
    samples = [sample(seed, years) for seed in seeds]
    p = {key: np.array([s[0][key] for s in samples]) for key in PARAMETERS}
    data = tuple(np.stack([s[i] for s in samples], axis=1) for i in range(1, 6))
    # One common political series per seed, drawn independently of physical shocks.
    realignment = np.stack([np.random.default_rng(seed + 40000).random((years, D))
                            for seed in seeds], axis=1)
    return (p, *data, realignment)


def simulate(geo, regional, initial, incoming, mode, profile):
    risk, basin, adjacency = regional
    p, storm, crop, pandemic, uprising, opportunity, realignment = incoming
    n = initial.shape[0]
    years = crop.shape[0]
    rows = np.arange(n)[:, None]
    places = np.arange(D)
    owner = initial.copy()
    former = np.full_like(owner, -1)
    authority = np.ones_like(owner, dtype=float) if mode == "hard_instant" else np.full_like(owner, .82, dtype=float)
    legacy = np.zeros_like(authority)
    labor = np.ones_like(authority)
    strain = np.zeros_like(authority)
    capacity = np.full_like(authority, .10)
    treasury = np.zeros_like(authority)
    previous_pact = np.zeros((n, D, D), dtype=bool)
    # Identity of a conquest episode per district. At most one transfer per draw-year.
    active = np.full_like(owner, -1)
    streak = np.zeros_like(owner)
    ledger = []
    tax_now = []
    local_now = []
    direct_now = []
    legacy_now = []
    timeline = []
    results = {key: np.zeros(n, dtype=int) for key in
               ("conquests", "breakaways", "exits", "pact_years", "unified_years", "flood_years", "pandemic_years")}
    exposure = geo.exposure[profile]
    initial_power = geo.income
    for t in range(years):
        membership = owner[:, :, None] == places
        count = membership.sum(axis=1)
        alive = count > 0
        sizes = membership.transpose(0, 2, 1) @ geo.weight
        economic = membership.transpose(0, 2, 1) @ initial_power
        dist = np.argmax(np.where(membership, initial_power[None, :, None], -1), axis=1)
        reach = geo.distance[dist[rows, owner], places]
        former_idx = np.maximum(former, 0)
        is_legacy = (former >= 0) & (former != owner) & alive[rows, former_idx]
        flood = np.minimum(storm[t], storm[t][:, basin] + .045) < .027 * risk
        damage = flood * p["flood_scale"][:, None] * (.72 + .28 * risk)
        labor += p["recovery"][:, None] * (1 - labor)
        labor *= 1 - pandemic[t, :, None] * (.82 + .36 * geo.market)
        output = geo.income * crop[t] * labor * np.maximum(.30, 1 - damage)
        taxable = output * (.20 + capacity)

        # The same district yield sets the taxable ceiling for every claimant.
        direct = authority.copy()
        boundary = adjacency & (owner[:, :, None] != owner[:, None, :])
        tribute_to = former_idx.copy()
        tribute = np.where(is_legacy, np.minimum(legacy, 1 - direct), 0)
        if mode == "overlapping":
            cash = treasury[rows, owner]
            patron_offer = boundary & (cash[:, None, :] > cash[:, :, None] + .025)
            patron = np.argmax(np.where(patron_offer, cash[:, None, :], -np.inf), axis=2)
            can_pay_patron = ~is_legacy & (direct < .68) & patron_offer.any(axis=2)
            tribute_to = np.where(can_pay_patron, owner[rows, patron], tribute_to)
            tribute = np.where(can_pay_patron, .30 * (1 - direct), tribute)
        local = 1 - direct - tribute
        assert np.all(local >= -1e-12)
        collected = np.einsum("ndk,nd->nk", membership, taxable * direct)
        np.add.at(collected, (rows, tribute_to), taxable * tribute)
        assert np.allclose(collected.sum(axis=1) + (taxable * local).sum(axis=1), taxable.sum(axis=1))

        contested = boundary.any(axis=2)
        neighbors = membership.transpose(0, 2, 1) @ boundary @ membership
        rival_cost = p["rivalry"][:, None] * .055 * np.einsum("ndk,nd->nk", membership, output * contested)
        # Frontier pressure responds to limited territorial authority and prior fiscal strain.
        frontier = exposure * p["frontier"][:, None] * (
            1 + .40 * (1 - authority) + .32 * np.clip(strain[rows, owner], 0, 1)
        )
        burden = np.einsum("ndk,nd->nk", membership, frontier) / np.sqrt(.22 + sizes)
        admin = alive * (p["overhead"][:, None] + .015 * sizes**1.35)
        spend = admin + burden + rival_cost
        if mode != "hard_instant":
            spend += np.einsum("ndk,nd->nk", membership, taxable * .04 * reach * authority)

        # Temporary pacts are chosen by mutual preference and lapse on an
        # exogenous political realignment, using identical draws in each arm.
        gross = .20 * burden + .46 * rival_cost
        joint = gross[:, :, None] + gross[:, None, :]
        cost = p["pact_cost"][:, None, None] * (sizes[:, :, None] + sizes[:, None, :])
        assent = realignment[t] > np.where(previous_pact.any(axis=2), .07, .16)
        surplus = joint - cost
        offer = neighbors & (surplus > 0) & assent[:, None, :] & assent[:, :, None]
        best = np.argmax(np.where(offer, surplus, -np.inf), axis=2)
        pact = offer[rows, places, best] & (best[rows, best] == places)
        previous_pact[:] = False
        previous_pact[rows, places, best] = pact
        spend -= np.where(pact, surplus[rows, places, best] / 2, 0)
        raw = treasury + collected - spend - .025 * np.maximum(-treasury, 0)
        credit_floor = -.23 * economic
        aid = np.where(pact, np.minimum(np.maximum(credit_floor - raw, 0),
                                       .30 * np.maximum(raw[rows, best] - .10 * economic[rows, best], 0)), 0)
        raw += aid - np.where(pact, aid[rows, best], 0)
        strain = np.where(alive, .83 * strain + np.maximum(credit_floor - raw, 0) /
                          np.maximum(economic, .025), 0)
        treasury = np.where(alive, np.clip(raw, credit_floor, .8 * economic), 0)
        local_strain = strain[rows, owner]

        if mode != "hard_instant":
            # Local officials and collection capacity grow with solvent support.
            # Distance, fiscal stress and demographic losses erode that authority.
            rate = .035 + .35 * p["learning"][:, None]
            recovery = rate * (1 - authority) * (1 - np.clip(local_strain * 1.7, 0, .92))
            erosion = authority * (.013 * reach + .055 * np.clip(local_strain, 0, 1)
                                   + .020 * damage + .020 * (1 - labor))
            authority = np.clip(authority + recovery - erosion, .04, 1)
            legacy *= np.exp(-.015 - .035 * authority)

        institutional_learning = .23 * geo.market * p["rivalry"][:, None] * contested
        capacity += p["learning"][:, None] * (
            .10 + institutional_learning * np.where(pact[rows, owner], .6, 1) - capacity
        )

        # Fiscal integration is evaluated using today's cash flow, before any
        # political transition. Every accession therefore first earns in year +1.
        tracked_rows, tracked_cols = np.where(active >= 0)
        if len(tracked_rows):
            shares = direct[tracked_rows, tracked_cols]
            streak[tracked_rows, tracked_cols] = np.where(
                shares + 1e-12 >= TARGET, streak[tracked_rows, tracked_cols] + 1, 0
            )
            for r, c, share in zip(tracked_rows, tracked_cols, shares):
                position = active[r, c]
                episode = ledger[position]
                age = t + 1 - episode["year"]
                if age in (1, 5, 10, 20, 50):
                    episode[f"tax_share_y{age}"] = float(share)
                    episode[f"gross_tax_y{age}"] = float(share * taxable[r, c])
                if streak[r, c] == SUSTAIN and not episode["integration_year"]:
                    episode["integration_year"] = t + 1
                if age == WINDOW:
                    episode["retained_at_50"] = True

        # Stochastic, district-scale political transitions. A terminal district
        # is the smallest transfer that preserves the sovereign map's connectivity.
        local_degree = (adjacency & ~boundary).sum(axis=2)
        same_size = count[rows, owner]
        neighbor_health = strain[rows, owner][:, None, :]
        neighbor_cash = treasury[rows, owner][:, None, :]
        candidate = boundary & (neighbor_health < .14) & (neighbor_cash > -.035)
        candidate &= ~previous_pact[rows[:, :, None], owner[:, :, None], owner[:, None, :]]
        target = np.argmax(np.where(candidate, neighbor_cash, -np.inf), axis=2)
        relative = treasury[rows, owner[rows, target]] - treasury[rows, owner]
        exposed = exposure / max(exposure.max(), 1e-9)
        contest_chance = .014 + p["takeover"][:, None] * np.clip(
            .9 * local_strain + .19 * relative + .07 * exposed, 0, .65
        )
        revolt_chance = p["rebellion"][:, None] * np.clip(
            (local_strain - .045) * 3 + .12 * damage + .10 * (1 - labor), 0, .72
        )
        revolt = ((local_degree <= 1) & (same_size > 1) & (uprising[t] < revolt_chance))
        accession = ((local_degree <= 1) & candidate.any(axis=2) & (opportunity[t] < contest_chance))
        change = np.flatnonzero((revolt | accession).any(axis=1))
        chosen = np.argmax(np.where(revolt | accession, local_strain + .05 * (1-opportunity[t]), -1), axis=1)
        province = chosen[change]
        old = owner[change, province]
        split = revolt[change, province]
        extinct = same_size[change, province] == 1
        new = np.where(split, np.argmax(~alive[change], axis=1), owner[change, target[change, province]])
        assert np.all(new != old)
        for r, c, loser, winner, rebel in zip(change, province, old, new, split):
            position = active[r, c]
            if position >= 0:
                ledger[position]["end_year"] = t + 1
                ledger[position]["end_reason"] = "breakaway" if rebel else "cessation_of_control"
                if t + 1 - ledger[position]["year"] == WINDOW:
                    ledger[position]["retained_at_50"] = False
            active[r, c] = -1
            if not rebel:
                active[r, c] = len(ledger)
                ledger.append(dict(draw=int(r), district=int(c), year=t+1, predecessor=int(loser),
                                   claimant=int(winner),
                                   claimant_tax_share_before_gain=float(tribute[r, c]) if tribute_to[r, c] == winner else 0.0,
                                   integration_year=0, end_year=0,
                                   end_reason="", retained_at_50=False, **{f"{metric}_y{age}": ""
                                       for metric in ("tax_share", "gross_tax")
                                       for age in (1, 5, 10, 20, 50)}))
        streak[change, province] = 0
        old_authority = authority[change, province].copy()
        former[change, province] = np.where(split, -1, old)
        if mode == "overlapping":
            legacy[change, province] = np.where(split | extinct, 0, .58 * old_authority)
        carried = np.maximum(treasury[change, old], 0) * geo.income[province] / economic[change, old] * .25
        treasury[change, old] -= carried
        treasury[change, new] += carried
        strain[change[split], new[split]] = 0
        owner[change, province] = new
        if mode != "hard_instant":
            authority[change, province] = np.where(split, .58, .21)
        results["conquests"][change] += ~split
        results["breakaways"][change] += split
        results["exits"][change] += extinct
        current = (owner[:, :, None] == places).any(axis=1).sum(axis=1)
        results["unified_years"] += current == 1
        results["pact_years"] += pact.any(axis=1)
        results["flood_years"] += flood.any(axis=1)
        results["pandemic_years"] += pandemic[t] > 0
        strongest = collected.max(axis=1) / taxable.sum(axis=1)
        tax_now.append(strongest)
        local_now.append((taxable * local).sum(axis=1) / taxable.sum(axis=1))
        direct_now.append((geo.weight * (direct >= TARGET)).sum(axis=1))
        legacy_now.append((taxable * tribute).sum(axis=1) / taxable.sum(axis=1))
        if t == 0 or (t+1) % 100 == 0 or t+1 == years:
            timeline.append(dict(year=t+1, mean_polities=current.mean(),
                                 largest_treasury_share=strongest.mean(),
                                 local_tax_share=local_now[-1].mean(),
                                 direct_population_share=direct_now[-1].mean()))
    assert sum(results["conquests"]) == len(ledger)
    for assignment in owner:
        for state in np.unique(assignment):
            group = set(np.flatnonzero(assignment == state))
            stack = [group.pop()]
            while stack:
                for neighbor in np.flatnonzero(adjacency[stack.pop()]):
                    if neighbor in group:
                        group.remove(neighbor)
                        stack.append(neighbor)
            assert not group
    return (ledger, results, current, timeline, np.mean(tax_now, axis=0),
            np.mean(local_now, axis=0), np.mean(direct_now, axis=0), np.mean(legacy_now, axis=0))


def fiscal_summary(ledger, years):
    eligible = [e for e in ledger if e["year"] <= years - WINDOW]
    def within(e, key):
        return bool(e[key]) and e[key] <= e["year"] + WINDOW
    integrated = [e for e in eligible if within(e, "integration_year")]
    reversed_early = [e for e in eligible if within(e, "end_year")]
    # An episode can become fiscally integrated and then be lost.
    after_integration = [e for e in reversed_early if within(e, "integration_year")]
    durable = [e for e in integrated if not within(e, "end_year")]
    return dict(conquests=len(ledger), eligible_50_years=len(eligible),
                integrated_by_50=len(integrated), reversed_by_50=len(reversed_early),
                reversed_after_integration=len(after_integration), retained_and_integrated_by_50=len(durable),
                retained_without_integration_by_50=len(eligible)-len(reversed_early)-len(durable),
                median_years_to_integrate=float(np.median([e["integration_year"]-e["year"]
                                                         for e in integrated])) if integrated else "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--years", type=int, default=2000)
    parser.add_argument("--draws", type=int, default=64)
    args = parser.parse_args()
    if args.draws < 1 or args.years < WINDOW + 1:
        parser.error("Use at least one draw and 51 years")
    seeds = list(range(7, 7 + args.draws))
    incoming = inputs(seeds, args.years)
    OUT.mkdir(exist_ok=True)
    summaries, events, endpoints, trajectories = [], [], [], []
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.8), sharex=True, sharey=True, layout="constrained")
    for j, region in enumerate(REGIONS):
        geo = Geography.load(region)
        regional = layers(geo)
        initial = np.stack([setup(geo, seed) for seed in seeds])
        for i, (profile, mode) in enumerate(product(PROFILES, MODES)):
            ledger, counts, states, path, top, local, direct, legacy = simulate(
                geo, regional, initial, incoming, mode, PROFILES[profile])
            identity = dict(region=region, profile=profile, mode=mode)
            summaries.append(dict(**identity, draws=args.draws, ending_unified=int((states==1).sum()),
                                  mean_unified_years=counts["unified_years"].mean(),
                                  mean_local_share=local.mean(), mean_indirect_share=legacy.mean(),
                                  mean_direct_population_share=direct.mean(),
                                  mean_top_treasury_share=top.mean(), **fiscal_summary(ledger, args.years)))
            events.extend(dict(**identity, seed=seeds[e["draw"]], **e) for e in ledger)
            trajectories.extend(dict(**identity, **row) for row in path)
            for k, seed in enumerate(seeds):
                endpoints.append(dict(**identity, seed=seed, ending_polities=states[k],
                                      mean_local_share=local[k], mean_top_treasury_share=top[k],
                                      **{name: values[k] for name, values in counts.items()}))
            ax = axes[i // len(MODES), j]
            ax.plot([r["year"] for r in path], [r["largest_treasury_share"] for r in path],
                    label=mode.replace("_", " ").capitalize())
            ax.set(title=f"{region.title()} · {profile} pressure", ylim=(0, 1.02),
                   ylabel="Largest treasury’s share of tax potential", xlabel="Synthetic year")
            print(f"{region} {profile} {mode}: {len(ledger)} territorial gains", flush=True)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3, frameon=False)
    fig.savefig(OUT / "tax-reach.png", dpi=170)
    for name, records in [("summary.csv", summaries), ("accessions.csv", events),
                          ("checkpoints.csv", trajectories), ("endpoints.csv", endpoints)]:
        if records:
            write(OUT / name, records)


if __name__ == "__main__":
    main()
~~~~

## model/hydraulic/control_summary.py

[Executable source](../model/hydraulic/control_summary.py)

~~~~python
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
~~~~

## model/hydraulic/crisis_experiment.py

[Executable source](../model/hydraulic/crisis_experiment.py)

~~~~python
"""Paired political turnover with natural shocks and regional breakaways."""
import argparse
from itertools import product
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from polity_experiment import DISTRICTS as D, Geography, REGIONS, partition, write

OUT = Path(__file__).resolve().parent / "crisis-results"
ARMS = {
    "full": (1, 1, 1, 1, 1),
    "no_floods": (0, 1, 1, 1, 1),
    "no_pandemics": (1, 0, 1, 1, 1),
    "no_breakaways": (1, 1, 0, 1, 1),
    "no_learning": (1, 1, 1, 0, 1),
    "no_alliances": (1, 1, 1, 1, 0),
    "no_natural_shocks": (0, 0, 1, 1, 1),
}
PARAMETERS = {
    "frontier": (.05, .15), "rivalry": (.15, .85), "overhead": (.007, .020),
    "learning": (.025, .12), "flood_scale": (.12, .36), "rebellion": (.010, .054),
    "takeover": (.12, .32), "recovery": (.022, .044), "pact_cost": (.006, .019),
}


def sample(seed, years):
    rng = np.random.default_rng(seed)
    p = {name: rng.uniform(*bounds) for name, bounds in PARAMETERS.items()}
    # Independent streams keep shock timings common when other mechanisms change.
    weather = np.random.default_rng(seed + 10000)
    flood = weather.random((years, D))
    crops = weather.uniform(.78, 1.20, (years, D))
    outbreak = np.random.default_rng(seed + 20000)
    pandemia = np.zeros(years)
    year = int(outbreak.integers(25, 85))
    while year < years:
        duration = outbreak.integers(2, 6)
        strength = outbreak.uniform(.025, .075)
        pandemia[year:year + duration] = strength
        year += int(outbreak.integers(45, 141))
    politics = np.random.default_rng(seed + 30000)
    return p, flood, crops, pandemia, politics.random((years, D)), politics.random((years, D))


def layers(geography):
    table = geography.catchments
    drainage = np.log1p(table["upstream_km2"] / 1200)
    # Regional flood exposure proxy, not a measured flood return period.
    risk = np.array([np.average(drainage[list(s)], weights=table["area_km2"][list(s)])
                     for s in geography.groups])
    risk = .5 + (risk - risk.min()) / max(np.ptp(risk), .001)
    basin = []
    for group in geography.groups:
        ids, counts = np.unique(table["main_basin"][list(group)], return_counts=True)
        basin.append(ids[counts.argmax()])
    basin_anchor = np.array([basin.index(value) for value in basin])
    adjacency = np.zeros((D, D), dtype=bool)
    for i, j in geography.edges:
        adjacency[i, j] = adjacency[j, i] = True
    return risk, basin_anchor, adjacency


def setup(geo, seed):
    assignment = np.empty(D, dtype=int)
    states = partition(set(range(D)), geo.edges, geo.weight, 2, np.random.default_rng(seed))
    for i, cells in enumerate(states):
        assignment[list(cells)] = i
    return assignment


def simulate(geo, regional, initial, random, arm, profile, detail=False):
    risk, basin, adjacency = regional
    # Arrays use axes [year, draw, district] and [draw, district/state].
    p, storm, crop, pandemia, uprising, bargain = random
    n, d = initial.shape
    years = storm.shape[0]
    rows = np.arange(n)[:, None]
    enable_flood, enable_pandemic, rebels, tilly, alliances = ARMS[arm]
    owner = initial.copy()
    capacity = np.full((n, d), .10)
    labor = np.ones_like(capacity)
    integration = np.ones_like(capacity)
    reserve = np.zeros_like(capacity)
    strain = np.zeros_like(capacity)
    previous = np.zeros((n, D, D), dtype=bool)
    original_deaths = np.zeros((n, 2), dtype=bool)
    counts = {key: np.zeros(n, dtype=int) for key in (
        "flood_years", "pandemic_years", "breakaways", "transfers", "state_exits",
        "pact_years", "aid_years", "unified_years", "three_plus_years")}
    status = []
    event_rows = []
    exposure = geo.exposure[profile]
    for t in range(years):
        membership = owner[:, :, None] == np.arange(D)
        alive = membership.any(axis=1)
        one_shot = storm[t]
        common = one_shot[:, basin]
        rain = np.minimum(one_shot, common + .045)
        flooding = (rain < .027 * risk) & bool(enable_flood)
        flood_damage = flooding * p["flood_scale"][:, None] * (.72 + .28 * risk)
        pandemic = pandemia[t] * enable_pandemic
        # Pandemic losses are a demographic shock with recovery; no transmission model.
        labor = np.minimum(1, labor + p["recovery"][:, None] * (1 - labor))
        labor *= 1 - pandemic[:, None] * (.82 + .36 * geo.market)
        output = geo.income * crop[t] * labor * np.maximum(.30, 1 - flood_damage)
        border = (owner[:, :, None] != owner[:, None, :]) & adjacency
        contested = border.any(axis=2)
        state_adj = (membership.transpose(0, 2, 1) @ border @ membership) & (
            alive[:, :, None] & alive[:, None, :]
        )
        np.einsum("nii->ni", state_adj)[:] = False
        state_size = np.einsum("ndk,d->nk", membership, geo.weight)
        economic_base = np.einsum("ndk,d->nk", membership, geo.income)
        fiscal = np.einsum("ndk,nd->nk", membership, output * (.20 + capacity) * integration)
        collected_exposure = np.einsum("ndk,d->nk", membership, exposure)
        foreign_cost = p["frontier"][:, None] * collected_exposure / np.sqrt(.22 + state_size)
        cost_rivalry = .045 * p["rivalry"][:, None] * np.einsum(
            "ndk,nd->nk", membership, contested * output)
        admin = alive * (p["overhead"][:, None] + .016 * state_size**1.4)
        spending = admin + foreign_cost + cost_rivalry
        # Mutual-best acquisition of a pact, with a common offer to share savings.
        # Terms depend on each member's costs and on whether the agreement already exists.
        savings = (.26 * foreign_cost + .65 * cost_rivalry)[:, :, None]
        fee = p["pact_cost"][:, None, None] * (state_size[:, :, None] + state_size[:, None, :])
        fee *= np.where(previous, .72, 1.0)
        surplus = savings + savings.transpose(0, 2, 1) - fee
        valid = state_adj & (surplus > 0) & bool(alliances)
        # A stable presentation order breaks ties, with at most one pact per state.
        best = np.argmax(np.where(valid, surplus, -np.inf), axis=2)
        pact = valid[rows, np.arange(D), best] & (best[rows, best] == np.arange(D))
        previous[:] = False
        previous[rows, np.arange(D), best] = pact
        shared_saving = np.where(pact, surplus[rows, np.arange(D), best] / 2, 0)
        spending -= shared_saving
        raw = reserve + fiscal - spending - np.maximum(-reserve, 0) * .025
        # Pact partners fill a shortfall only from above their own reserve floor.
        floor = -.23 * economic_base
        partner_raw = raw[rows, best]
        partner_floor = .10 * economic_base[rows, best]
        aid = np.where(pact, np.minimum(np.maximum(floor - raw, 0),
                                       .42 * np.maximum(partner_raw - partner_floor, 0)), 0)
        raw += aid - np.where(pact, aid[rows, best], 0)
        missed = np.maximum(floor - raw, 0)
        strain = np.where(alive, .84 * strain + missed / np.maximum(economic_base, .025), 0)
        reserve = np.where(alive, np.clip(raw, floor, .75 * economic_base), 0)
        own_strain = strain[rows, owner]
        local_pact = pact[rows, owner]
        rival_learning = .24 * geo.market * p["rivalry"][:, None] * contested
        target = .10 + tilly * rival_learning * np.where(local_pact, .6, 1)
        capacity += p["learning"][:, None] * (target - capacity)
        integration += .045 * (1 - integration)
        # Only a terminal district in its own connected tree can leave by itself.
        same_neighbors = ((owner[:, :, None] == owner[:, None, :]) & adjacency).sum(axis=2)
        own_size = membership.sum(axis=1)[rows, owner]
        viable_recipient = (border & (strain[rows, owner][:, None, :] < .12)
                            & (reserve[rows, owner][:, None, :] > .05 * economic_base[rows, owner][:, None, :])
                            & ~previous[rows[:, :, None], owner[:, :, None], owner[:, None, :]])
        recipient = np.argmax(np.where(viable_recipient, reserve[rows, owner][:, None, :], -np.inf), axis=2)
        # The rebellion hazard increases with sustained fiscal stress and local loss.
        break_probability = p["rebellion"][:, None] * np.clip((own_strain - .07) * 4, 0, .72)
        break_probability *= 1 + 2 * flood_damage + (1 - labor)
        can_break = ((same_neighbors <= 1) & (own_size > 1)
                     & (uprising[t] < break_probability) & bool(rebels))
        can_transfer = ((same_neighbors <= 1) & viable_recipient.any(axis=2)
                        & (bargain[t] < p["takeover"][:, None] * np.clip((own_strain - .12) * 2, 0, .45)))
        choice = np.argmax(np.where(can_break | can_transfer, own_strain, -np.inf), axis=1)
        change = np.flatnonzero((can_break | can_transfer).any(axis=1))
        districts = choice[change]
        old = owner[change, districts]
        breaks = can_break[change, districts]
        vacant = np.argmax(~alive[change], axis=1)
        receiver = np.where(breaks, vacant, owner[change, recipient[change, districts]])
        assert np.all(old != receiver)
        exits = own_size[change, districts] == 1
        # Assets transfer only in proportion to the district's pre-transfer fiscal base.
        portion = geo.income[districts] / economic_base[change, old]
        carried = np.maximum(reserve[change, old], 0) * portion * .55
        reserve[change, old] -= carried
        reserve[change, receiver] += carried
        strain[change[breaks], receiver[breaks]] = 0
        owner[change, districts] = receiver
        integration[change, districts] = np.where(breaks, .65, .48)
        # Capacity is a district stock and transfers with that district.
        counts["breakaways"][change] += breaks
        counts["transfers"][change] += ~breaks
        counts["state_exits"][change] += exits
        original_deaths[change[exits & (old < 2)], old[exits & (old < 2)]] = True
        present = (owner[:, :, None] == np.arange(D)).any(axis=1)
        polity_count = present.sum(axis=1)
        counts["unified_years"] += polity_count == 1
        counts["three_plus_years"] += polity_count >= 3
        counts["flood_years"] += flooding.any(axis=1)
        counts["pandemic_years"] += pandemic > 0
        counts["pact_years"] += pact.any(axis=1)
        counts["aid_years"] += (aid > 0).any(axis=1)
        if detail and 0 in change:
            idx = int(np.flatnonzero(change == 0)[0])
            event_rows.append(dict(year=t+1, district=int(districts[idx]), old=int(old[idx]),
                                   new=int(receiver[idx]), event="breakaway" if breaks[idx] else "transfer",
                                   states=int(polity_count[0])))
        if t == 0 or (t+1) % 100 == 0 or t+1 == years:
            status.append(dict(year=t+1, average_states=float(polity_count.mean()),
                               unified=int((polity_count == 1).sum()),
                               three_plus=int((polity_count >= 3).sum())))
    assert np.all((owner >= 0) & (owner < D))
    # Every polity remains connected because only terminal districts can move,
    # and a district ceded to a surviving polity borders that polity.
    for assignment in owner:
        for group in np.unique(assignment):
            members = set(np.flatnonzero(assignment == group))
            stack = [members.pop()]
            while stack:
                for neighbor in np.flatnonzero(adjacency[stack.pop()]):
                    if neighbor in members:
                        members.remove(neighbor)
                        stack.append(neighbor)
            assert not members
    if not rebels:
        assert not counts["breakaways"].any()
    if not alliances:
        assert not counts["pact_years"].any()
    return counts, polity_count, ~original_deaths.any(axis=1), status, event_rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draws", type=int, default=96)
    parser.add_argument("--years", type=int, default=2000)
    args = parser.parse_args()
    if args.draws < 1 or args.years < 1:
        parser.error("years and draws must be positive")
    seeds = range(7, 7 + args.draws)
    samples = [sample(seed, args.years) for seed in seeds]
    random = ({name: np.array([s[0][name] for s in samples]) for name in PARAMETERS},
              *(np.stack([s[index] for s in samples], axis=1) for index in range(1, 6)))
    OUT.mkdir(exist_ok=True)
    summary, endpoints, trajectory, events, contrasts = [], [], [], [], []
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.8), sharex=True, sharey=True, layout="constrained")
    for j, region in enumerate(REGIONS):
        geo = Geography.load(region)
        initial = np.stack([setup(geo, seed) for seed in seeds])
        regional = layers(geo)
        for i, (profile, name) in enumerate(((1, "north"), (2, "dispersed"))):
            ax = axes[i, j]
            metrics = {}
            for arm in ARMS:
                counts, states, survivors, status, event = simulate(
                    geo, regional, initial, random, arm, profile, detail=arm == "full")
                key = dict(region=region, profile=name, arm=arm)
                metrics[arm] = {**counts, "final_states": states, "original_pair_survives": survivors.astype(int)}
                summary.append(dict(**key, runs=args.draws, ending_unified=int((states == 1).sum()),
                                    ending_three_plus=int((states >= 3).sum()),
                                    original_pair_survives=int(survivors.sum()),
                                    **{f"mean_{k}": v.mean() for k, v in metrics[arm].items()}))
                for index, seed in enumerate(seeds):
                    endpoints.append(dict(**key, seed=seed, **{k: v[index] for k, v in metrics[arm].items()}))
                trajectory.extend(dict(**key, **row) for row in status)
                events.extend(dict(**key, seed=7, **row) for row in event)
                if arm in ("full", "no_breakaways", "no_natural_shocks", "no_learning", "no_alliances"):
                    ax.plot([x["year"] for x in status], [x["average_states"] for x in status],
                            label=arm.replace("_", " ").capitalize())
            for arm in ARMS:
                if arm == "full":
                    continue
                for metric, values in metrics[arm].items():
                    diff = metrics["full"][metric].astype(float) - values
                    contrasts.append(dict(region=region, profile=name, control=arm, metric=metric,
                                          mean_difference=diff.mean(), positive=int((diff > 0).sum()),
                                          negative=int((diff < 0).sum())))
            ax.set(title=f"{region.title()} · {name} pressure", ylabel="Mean number of polities")
            if i:
                ax.set_xlabel("Synthetic year")
            print(f"{region}, {name}: {args.draws * len(ARMS)} complete", flush=True)
    for name, data in [("summary.csv", summary), ("endpoints.csv", endpoints),
                       ("trajectories.csv", trajectory), ("example-events.csv", events),
                       ("paired-effects.csv", contrasts)]:
        if data:
            write(OUT / name, data)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3, frameon=False)
    fig.savefig(OUT / "turnover.png", dpi=170)


if __name__ == "__main__":
    main()
~~~~

## model/hydraulic/crisis_stress.py

[Executable source](../model/hydraulic/crisis_stress.py)

~~~~python
"""Diagnose when crises change outcomes under concentrated frontier pressure."""
from pathlib import Path

import numpy as np

from crisis_experiment import ARMS, Geography, PARAMETERS, REGIONS, layers, sample, setup, simulate, write

OUT = Path(__file__).resolve().parent / "crisis-stress-results"
CASES = {
    "no_alliances": (1, 1, 1, 1, 0),
    "no_alliances_no_floods": (0, 1, 1, 1, 0),
    "no_alliances_no_pandemics": (1, 0, 1, 1, 0),
    "no_alliances_no_natural_shocks": (0, 0, 1, 1, 0),
    "strong_frontier": (1, 1, 1, 1, 1),
    "strong_frontier_no_natural_shocks": (0, 0, 1, 1, 1),
    "strong_frontier_no_breakaways": (1, 1, 0, 1, 1),
}

def main():
    OUT.mkdir(exist_ok=True)
    seeds = range(7, 103)
    samples = [sample(seed, 2000) for seed in seeds]
    parameters = {name: np.array([s[0][name] for s in samples]) for name in PARAMETERS}
    shocks = tuple(np.stack([s[index] for s in samples], axis=1) for index in range(1, 6))
    ARMS.update(CASES)
    elevated = {**parameters, "frontier": 1.5 * parameters["frontier"]}
    output, endpoints = [], []
    for region in REGIONS:
        geo = Geography.load(region)
        initial = np.stack([setup(geo, seed) for seed in seeds])
        layer = layers(geo)
        for name in CASES:
            random = (elevated if name.startswith("strong_frontier") else parameters, *shocks)
            events, states, survives, _, _ = simulate(geo, layer, initial, random, name, 1)
            output.append(dict(region=region, case=name, runs=len(seeds),
                               ending_unified=int((states == 1).sum()),
                               ending_three_plus=int((states >= 3).sum()),
                               original_pair_survives=int(survives.sum()),
                               any_breakaway=int((events["breakaways"] > 0).sum()),
                               **{f"mean_{key}": value.mean() for key, value in events.items()}))
            for i, seed in enumerate(seeds):
                endpoints.append(dict(region=region, case=name, seed=seed, final_states=states[i],
                                      original_pair_survives=survives[i],
                                      **{key: value[i] for key, value in events.items()}))
            print(f"{region}: {name} complete", flush=True)
    write(OUT / "summary.csv", output)
    write(OUT / "endpoints.csv", endpoints)

if __name__ == "__main__":
    main()
~~~~

## model/hydraulic/experiment.py

[Executable source](../model/hydraulic/experiment.py)

~~~~python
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
~~~~

## model/hydraulic/geography_stress.py

[Executable source](../model/hydraulic/geography_stress.py)

~~~~python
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
~~~~

## model/hydraulic/geography_stress_summary.py

[Executable source](../model/hydraulic/geography_stress_summary.py)

~~~~python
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
~~~~

## model/hydraulic/geography_summary.py

[Executable source](../model/hydraulic/geography_summary.py)

~~~~python
"""Check paired scenario results, report contrasts, and plot unification timing."""
import csv
from collections import defaultdict
from itertools import product
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from cascade_geography import MODES, OUT, PRESSURES, REGIONS, SEVERITY, Geography, physical_graph, write


def read(region, kind):
    with (OUT/f"{region}-{kind}.csv").open(newline="") as file:
        return list(csv.DictReader(file))


def main():
    runs = [r for region in REGIONS for r in read(region,"endpoints")]
    paths = [r for region in REGIONS for r in read(region,"trajectories")]
    years = max(int(r["year"]) for r in paths)
    groups = defaultdict(dict)
    for row in runs:
        identity = row["region"], int(row["seed"])
        arm = row["geography"], row["pressure"], row["severity"]
        assert arm not in groups[identity]
        groups[identity][arm] = row
        assert 1 <= int(row["final_states"]) <= 12
    expected = set(product(MODES, PRESSURES, SEVERITY))
    assert all(set(g)==expected for g in groups.values())
    seed_sets = [{seed for r,seed in groups if r==region} for region in REGIONS]
    assert seed_sets[0] == seed_sets[1]
    tests = []
    for route, pressure, severity in expected:
        if route == "flat":
            tests.append(("terrain_vs_flat", ("terrain",pressure,severity), (route,pressure,severity)))
        if route == "distance":
            tests.append(("terrain_vs_distance", ("terrain",pressure,severity), (route,pressure,severity)))
        if pressure == "distributed":
            tests.append(("concentrated_vs_distributed", (route,"concentrated",severity), (route,pressure,severity)))
        if severity == "moderate":
            tests.append(("severe_vs_moderate", (route,pressure,"severe"), (route,pressure,severity)))
    contrasts = []
    for region in REGIONS:
        matching = [g for (r,_),g in groups.items() if r==region]
        for test, on, off in sorted(tests):
            a,b = [g[on] for g in matching], [g[off] for g in matching]
            def year(row):
                return int(row["first_unified"]) or years+1
            def early(row):
                return int(0<int(row["first_unified"])<=250)
            delta = [year(x)-year(y) for x,y in zip(a,b)]
            effect = [early(x)-early(y) for x,y in zip(a,b)]
            contrasts.append(dict(region=region, test=test, arm=" / ".join(on), control=" / ".join(off),
                                  pairs=len(delta), earlier=sum(d<0 for d in delta),
                                  later=sum(d>0 for d in delta), extra_unified_by_250=sum(effect),
                                  mean_end_state_change=mean(int(x["final_states"])-int(y["final_states"])
                                                             for x,y in zip(a,b))))
    write(OUT/"paired-contrasts.csv",contrasts)

    fig, axes = plt.subplots(2,2,sharex=True,sharey=True,figsize=(11,7.8),layout="constrained")
    years_axis=np.arange(years+1)
    for j,region in enumerate(REGIONS):
        for i,severity in enumerate(SEVERITY):
            ax=axes[i,j]
            for geography,pressure in product(MODES,PRESSURES):
                t=np.array([int(r["first_unified"]) for r in runs if
                            (r["region"],r["geography"],r["pressure"],r["severity"]) ==
                            (region,geography,pressure,severity)])
                fraction=((t[:,None]>0)&(t[:,None]<=years_axis)).mean(axis=0)
                style={"flat":"#99998e","distance":"#ad6742","terrain":"#356d59"}
                ax.step(years_axis,fraction,where="post",color=style[geography],
                        linestyle="-" if pressure=="concentrated" else "--",
                        label=f"{geography.title()} · {pressure}")
            ax.set(title=f"{region.title()} · {severity} pressure",xlabel="Synthetic year",
                   ylabel="Share ever unified",ylim=(0,1.03))
    handles,labels=axes[0,0].get_legend_handles_labels()
    fig.legend(handles,labels,ncol=3,loc="outside lower center",frameon=False)
    fig.savefig(OUT/"geographic-sensitivity.png",dpi=170)
    distance_rows=[]
    for region in REGIONS:
        geo=Geography.load(region)
        for flag in (0,1):
            paths, anchors=physical_graph(geo,flag)
            between=paths[:,anchors]
            for i,j in zip(*np.triu_indices(len(anchors),1)):
                distance_rows.append(dict(region=region,terrain=flag,seat_a=i,seat_b=j,cost_km=between[i,j]))
    write(OUT/"route-distances.csv",distance_rows)
    print(f"Verified {len(runs)} trajectories and {len(contrasts)} matched contrasts")


if __name__ == "__main__":
    main()
~~~~

## model/hydraulic/legitimacy_experiment.py

[Executable source](../model/hydraulic/legitimacy_experiment.py)

~~~~python
"""Paired multiscale crises, fiscal protection, and contingent unity recognition."""
import argparse
from itertools import product
from pathlib import Path

import numpy as np

from cascade_experiment import D, Geography, REGIONS, compile_network, layers, scenarios, simulate, starts, write
from cascade_geography import SpatialDefense, physical_graph

OUT = Path(__file__).resolve().parent / "legitimacy-results"
ARMS = {"zero": (0, False), "weak_fixed": (.10, False), "weak_contingent": (.10, True),
        "strong_fixed": (.24, False), "strong_contingent": (.24, True)}
PROFILES = ("concentrated", "distributed")


def crisis_draws(geo, seed, years):
    rng = np.random.default_rng(seed + 15840)
    risk, basin_index, _ = layers(geo)
    # Shared random streams across geographies. Physical exposure differs.
    flood = (rng.random((years, D)) < .035 * risk) * rng.uniform(.06, .19, (years, D))
    disease = (rng.random((years, D)) < .04) * rng.uniform(.008, .033, (years, D))
    regional_flood = np.zeros_like(flood)
    regional_disease = np.zeros_like(disease)
    large = np.zeros_like(flood)
    broad = np.zeros_like(disease)
    phase = np.repeat(rng.uniform(.55, 1.6, size=(years+19)//20), 20)[:years]
    regional_trigger = rng.random(years) < .115 * phase
    disease_trigger = rng.random(years) < .105 * phase
    epicenters, watersheds = rng.integers(0, D, size=(2, years))
    strengths = rng.uniform(.15, .34, years)
    illness = rng.uniform(.025, .065, years)
    for t in np.flatnonzero(regional_trigger):
        anchor = watersheds[t]
        footprint = (basin_index == basin_index[anchor]) | (geo.distance[anchor] < .20)
        regional_flood[t, footprint] = strengths[t] * np.minimum(1.3, risk[footprint])
    for t in np.flatnonzero(disease_trigger):
        footprint = geo.distance[epicenters[t]] < .36
        regional_disease[t:t+3, footprint] = np.maximum(regional_disease[t:t+3, footprint], illness[t])
    huge_trigger = rng.random(years) < .014 * phase
    broad_trigger = rng.random(years) < .012 * phase
    # Rare landscape-wide pulses. Flood footprints follow watershed and
    # proximity, while broad epidemic losses span the full model window.
    for t in np.flatnonzero(huge_trigger):
        anchor = watersheds[t]
        footprint = (basin_index == basin_index[anchor]) | (geo.distance[anchor] < .44)
        large[t:t+2, footprint] = .37 + .12 * strengths[t]
    for t in np.flatnonzero(broad_trigger):
        broad[t:t+4] = np.maximum(broad[t:t+4], (.037 + .27*illness[t]) * (.75 + .45*geo.market))
    flood = np.minimum(.65, flood + regional_flood + large)
    disease = np.minimum(.16, disease + regional_disease + broad)
    return flood, disease


class Institutions:
    def __init__(self, strength, erodes, flood, disease):
        self.strength, self.erodes = strength, erodes
        self.flood, self.disease = flood, disease
        n, d = flood.shape[1:]
        self.legitimacy = np.zeros((n,d))
        self.grievance = np.zeros((n,d))
        self.relief = np.zeros((n,d))
        self.underrelief = np.zeros((n,d))
        self.shock = np.zeros((n,d), dtype=bool)
        self.levy = np.zeros((n,d))
        self.current_discount = np.zeros((n,d))
        self.years_unified = np.zeros(n, dtype=int)
        self.reunifications = np.zeros(n, dtype=int)
        self.fragments = np.zeros(n, dtype=int)
        self.low_recognition_fragments = np.zeros(n, dtype=int)
        self.had_unity = np.zeros(n, dtype=bool)
        self.total_relief = np.zeros(n)
        self.gains_by_recognized_claimants = np.zeros(n, dtype=int)

    def shocks(self, t):
        return self.flood[t], self.disease[t]

    def revenue(self, year, revenue, owner, members, present, cash, base, flood, disease, succession):
        united = present.sum(axis=1) == 1
        recognizers = self.legitimacy > 0
        # Baseline recognition attaches when an incumbent restores unity.
        self.legitimacy = np.where(present, self.legitimacy, 0)
        self.legitimacy = np.where(present & united[:, None] & ~recognizers, .80, self.legitimacy)
        self.legitimacy = np.where(present & united[:, None], self.legitimacy + .028*(1-self.legitimacy),
                                  .982*self.legitimacy)
        if self.erodes:
            self.legitimacy[succession] *= .72
        pressure = self.grievance
        potential = np.einsum("ndk,nd->nk", members, revenue)
        damage = np.einsum("ndk,nd->nk", members, (flood+.8*disease)*revenue)
        request = 1.25*damage
        self.relief = np.minimum(request, .32*np.maximum(cash,0)+.08*potential)
        self.total_relief += self.relief.sum(axis=1)
        self.underrelief = np.maximum(request-self.relief,0)/np.maximum(potential,.012)
        self.shock = damage > .05 * np.maximum(potential,.012)
        # The extraction response elicits extra current remittances at a
        # delayed legitimacy/cooperation cost.
        self.levy = np.where(present, np.clip(-cash/np.maximum(base,.025),0,.20),0)
        self.current_discount = np.where(self.legitimacy > 0, self.strength*(.45-self.legitimacy), 0)
        multiplier = 1 + self.levy + self.strength*self.legitimacy - .23*np.clip(pressure,0,1)
        return revenue * np.clip(multiplier[np.arange(len(owner))[:,None],owner],.65,1.48)

    def fiscal_outcome(self, unmet, stress, present):
        # Distinguish a single shock from recurring unaddressed fiscal failure.
        prior = self.grievance.copy()
        self.grievance = np.where(present, .84*prior + 1.8*self.underrelief + .34*unmet + .13*self.levy, 0)
        if self.erodes:
            compounded = np.clip(prior-.12, 0, 1) * (self.underrelief + .48*np.minimum(stress,.8))
            self.legitimacy *= np.maximum(.1, 1 - .31*compounded)

    def adjust_margin(self, margin, owner):
        own = self.legitimacy[np.arange(len(owner))[:,None],owner]
        return margin + self.strength*.23*(own[:,None,:]-own[:,:,None])

    def adjust_rebellion(self, pressure, owner):
        idx = np.arange(len(owner))[:,None]
        return pressure + .18*self.grievance[idx,owner] + self.current_discount[idx,owner]

    def reset(self, draw, state):
        self.legitimacy[draw,state] = self.grievance[draw,state] = 0

    def transition(self, draw, loser, winner, moved, former, rebels):
        if rebels:
            self.reset(draw,winner)
        else:
            attractive = self.legitimacy[draw,winner] - self.legitimacy[draw,loser]
            self.gains_by_recognized_claimants[draw] += int(self.strength > 0 and attractive > .25)
        if self.erodes:
            self.legitimacy[draw,loser] *= max(.18, 1-.58*moved/former)

    def record_year(self, prior, current, owner):
        unity = current == 1
        reunion = (prior > 1) & unity
        fragment = (prior == 1) & ~unity
        self.reunifications += reunion & self.had_unity
        self.fragments += fragment
        self.low_recognition_fragments += fragment & (self.legitimacy.max(axis=1) < .5)
        self.had_unity |= unity
        self.years_unified += unity


def run(region, years, draws):
    seeds = list(range(7, 7+draws))
    geo = Geography.load(region)
    regional = layers(geo)
    components = compile_network(regional[2])
    initial = starts(geo, seeds, 7)
    world = scenarios(seeds, years)
    routes, anchors = physical_graph(geo, 1)
    flood, disease = (np.stack(item,axis=1) for item in zip(*(crisis_draws(geo,seed,years) for seed in seeds)))
    summaries, endpoints, paths = [], [], []
    for profile, (arm,(strength, erodes)) in product(PROFILES, ARMS.items()):
        geo_defense = SpatialDefense(geo,routes,anchors,"terrain",profile,"severe",world[0]["frontier"])
        institution = Institutions(strength,erodes,flood,disease)
        outcome, path, _ = simulate(geo,regional,components,initial,world,1,1,1,geo_defense,institution)
        key = dict(region=region,profile=profile,arm=arm,years=years)
        extras = {name:getattr(institution,name) for name in
                  ("years_unified","reunifications","fragments","low_recognition_fragments","total_relief","gains_by_recognized_claimants")}
        first=np.asarray(outcome["first_unified"])
        summaries.append(dict(**key,draws=draws,ever_unified=int((first>0).sum()),by_250=int(sum((first>0)&(first<=250))),
                              ending_unified=int(sum(outcome["final_states"]==1)),qin_like=sum(outcome["qin_like"]),
                              succession_assessable=sum(outcome["succession_assessable"]),
                              retained_after_succession=sum(outcome["retained_after_succession"]),
                              **{f"mean_{k}":float(np.mean(v)) for k,v in extras.items()}))
        endpoints.extend(dict(**key,seed=seed,**{k:v[i] for k,v in {**outcome,**extras}.items()})
                         for i,seed in enumerate(seeds))
        paths.extend(dict(**key,**row) for row in path)
        print(summaries[-1],flush=True)
    OUT.mkdir(exist_ok=True)
    for name, records in (("summary",summaries),("endpoints",endpoints),("trajectories",paths)):
        write(OUT / f"{region}-{name}.csv",records)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region",required=True,choices=REGIONS)
    parser.add_argument("--years",type=int,default=2000)
    parser.add_argument("--draws",type=int,default=32)
    args=parser.parse_args()
    if args.draws<1 or args.years<1:
        parser.error("years and draws must be positive")
    run(args.region,args.years,args.draws)
~~~~

## model/hydraulic/legitimacy_summary.py

[Executable source](../model/hydraulic/legitimacy_summary.py)

~~~~python
"""Validate paired legitimacy runs and plot unified time and crisis fragmentation."""
import csv
from collections import defaultdict
from itertools import product
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from legitimacy_experiment import ARMS, OUT, PROFILES, REGIONS, write


def main():
    endpoint=[]
    for region in REGIONS:
        with (OUT/f"{region}-endpoints.csv").open(newline="") as f:
            endpoint.extend(csv.DictReader(f))
    index={(row["region"],row["profile"],row["arm"],int(row["seed"])):row for row in endpoint}
    seeds=sorted({key[-1] for key in index})
    assert len(index)==len(endpoint)
    assert set(index)==set(product(REGIONS,PROFILES,ARMS,seeds))
    for row in endpoint:
        assert 0<=int(row["years_unified"])<=int(row["years"])
        assert int(row["low_recognition_fragments"])<=int(row["fragments"])
        assert int(row["reunifications"])<=int(row["fragments"])
    differences=[]
    for region,profile in product(REGIONS,PROFILES):
        for first,second in (("weak_contingent","weak_fixed"),("strong_contingent","strong_fixed"),
                             ("weak_contingent","zero"),("strong_contingent","zero")):
            for metric in ("years_unified","reunifications","fragments","low_recognition_fragments"):
                diff=[int(index[region,profile,first,seed][metric])-int(index[region,profile,second,seed][metric])
                      for seed in seeds]
                differences.append(dict(region=region,profile=profile,arm=first,control=second,metric=metric,
                                        pairs=len(diff),mean_difference=mean(diff),
                                        positive=sum(d>0 for d in diff),negative=sum(d<0 for d in diff)))
    write(OUT/"paired-contrasts.csv",differences)
    fig,axes=plt.subplots(2,2,figsize=(12,8),sharex=True,layout="constrained")
    x=np.arange(len(ARMS))
    for col,region in enumerate(REGIONS):
        for i,(metric,title) in enumerate((("years_unified","Years unified"),("fragments","Fragmentations"))):
            ax=axes[i,col]
            for j,profile in enumerate(PROFILES):
                values=[mean(int(index[region,profile,arm,seed][metric]) for seed in seeds) for arm in ARMS]
                ax.bar(x + .18*(2*j-1),values,width=.33,label=profile.capitalize())
            ax.set(title=f"{region.title()} · {title}",xticks=x,
                   xticklabels=[arm.replace("_","\n").capitalize() for arm in ARMS])
    handles,labels=axes[0,0].get_legend_handles_labels()
    fig.legend(handles,labels,loc="outside lower center",ncol=2,frameon=False)
    fig.savefig(OUT/"legitimacy-comparison.png",dpi=170)
    print(f"Verified {len(endpoint)} trajectories across {len(seeds)} matched seeds")


if __name__=="__main__":
    main()
~~~~

## model/hydraulic/polity_experiment.py

[Executable source](../model/hydraulic/polity_experiment.py)

~~~~python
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
~~~~

## model/hydraulic/polity_kernel.c

[Executable source](../model/hydraulic/polity_kernel.c)

~~~~c
/* Fixed-size numerical kernel for the 12-district polity experiment. */
#include <math.h>
#include <stdint.h>

enum { DISTRICTS = 12, EDGES = 11 };

static double score(
    const int32_t *owner, int count, const double *geometry,
    const double *income, const double *capacity, const double *pressure,
    double shock, double overhead, double reach_cost, int rivalry,
    const int32_t *edges, const double *water, double flood, double friction,
    int32_t *agreements
) {
    double net[DISTRICTS] = {0}, mass[DISTRICTS] = {0}, experience[DISTRICTS] = {0};
    double harvest[DISTRICTS] = {0}, exposure[DISTRICTS] = {0};
    for (int i = 0; i < DISTRICTS; ++i) {
        int state = owner[i];
        mass[state] += geometry[i];
        experience[state] += capacity[i] * geometry[i];
        harvest[state] += income[i];
        exposure[state] += pressure[i];
    }
    for (int s = 0; s < count; ++s) {
        net[s] = harvest[s] * (.20 + experience[s] / mass[s]) - overhead
            - reach_cost * geometry[DISTRICTS + s] - exposure[s] * shock / sqrt(.22 + mass[s]);
    }
    if (rivalry) {
        for (int e = 0; e < EDGES; ++e) {
            int a = edges[2 * e], b = edges[2 * e + 1];
            if (owner[a] != owner[b]) {
                double contest = .0125 * (income[a] + income[b]);
                net[owner[a]] -= contest;
                net[owner[b]] -= contest;
            }
        }
    }
    *agreements = 0;
    if (flood > 0) {
        for (int a = 0; a < DISTRICTS; ++a) {
            for (int b = 0; b < DISTRICTS; ++b) {
                double benefit = water[a * DISTRICTS + b] * flood;
                if (benefit <= 0) continue;
                int left = owner[a], right = owner[b];
                if (left == right) {
                    net[right] += .72 * benefit;
                } else {
                    double gain = (.72 - friction) * benefit;
                    if (gain > 0 && net[left] > .1 * benefit && net[right] > .1 * benefit) {
                        net[left] += gain / 2;
                        net[right] += gain / 2;
                        ++*agreements;
                    }
                }
            }
        }
    }
    double total = 0;
    for (int s = 0; s < count; ++s) total += net[s];
    return total;
}

void simulate(
    int years, int start, int rivalry, const int32_t *owners, const int32_t *counts,
    const int32_t *moves, const int32_t *move_sizes, const int32_t *edges,
    const double *geometry, const double *income, const double *external,
    const double *pressure, const double *floods, const double *water,
    const double *market, const double *parameters, int32_t *partitions,
    int32_t *agreements, double *capacity_trace, double *surplus_trace
) {
    double capacity[DISTRICTS];
    for (int i = 0; i < DISTRICTS; ++i) capacity[i] = .10;
    int state = start;
    for (int year = 0; year < years; ++year) {
        const double *crop = income + year * DISTRICTS;
        int32_t candidate_agreements;
        double baseline = score(owners + state * DISTRICTS, counts[state],
            geometry + state * DISTRICTS * 2, crop, capacity, external,
            pressure[year], parameters[0], parameters[1], rivalry, edges,
            water, floods[year], parameters[2], &candidate_agreements);
        double best_gain = 0, surplus = baseline;
        int selected = state;
        int32_t selected_agreements = candidate_agreements;
        for (int e = 0; e < EDGES; ++e) {
            int next = moves[state * EDGES + e];
            double result = score(owners + next * DISTRICTS, counts[next],
                geometry + next * DISTRICTS * 2, crop, capacity, external,
                pressure[year], parameters[0], parameters[1], rivalry, edges,
                water, floods[year], parameters[2], &candidate_agreements);
            double gain = result - baseline - parameters[3] *
                (1 + (double)move_sizes[state * EDGES + e] / DISTRICTS);
            if (gain > best_gain) {
                best_gain = gain;
                selected = next;
                surplus = result;
                selected_agreements = candidate_agreements;
            }
        }
        state = selected;
        const int32_t *owner = owners + state * DISTRICTS;
        const double *weight = geometry + state * DISTRICTS * 2;
        if (rivalry) {
            double mass[DISTRICTS] = {0}, contested_mass[DISTRICTS] = {0};
            int contested[DISTRICTS] = {0};
            for (int e = 0; e < EDGES; ++e) {
                int a = edges[2 * e], b = edges[2 * e + 1];
                if (owner[a] != owner[b]) contested[a] = contested[b] = 1;
            }
            for (int i = 0; i < DISTRICTS; ++i) {
                mass[owner[i]] += weight[i];
                contested_mass[owner[i]] += contested[i] * weight[i];
            }
            for (int i = 0; i < DISTRICTS; ++i) {
                double target = .10 + .28 * market[i] * contested_mass[owner[i]] / mass[owner[i]];
                capacity[i] += parameters[4] * (target - capacity[i]);
            }
        }
        double total_capacity = 0;
        for (int i = 0; i < DISTRICTS; ++i) total_capacity += capacity[i] * weight[i];
        partitions[year] = state;
        agreements[year] = selected_agreements;
        capacity_trace[year] = total_capacity;
        surplus_trace[year] = surplus;
    }
}
~~~~

## model/hydraulic/polity_long.py

[Executable source](../model/hydraulic/polity_long.py)

~~~~python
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
~~~~

## model/hydraulic/polity_summary.py

[Executable source](../model/hydraulic/polity_summary.py)

~~~~python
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
~~~~

## model/hydraulic/prepare.py

[Executable source](../model/hydraulic/prepare.py)

~~~~python
"""Aggregate WorldClim grid cells to HydroBASINS level-six catchments."""
import argparse
import csv
from pathlib import Path

from matplotlib.path import Path as Polygon
import numpy as np
from PIL import Image
import shapefile

HERE = Path(__file__).resolve().parent
FIELDS = ["id", "downstream", "main_basin", "lon", "lat", "area_km2",
          "upstream_km2", "climate_pixels", "temp_c", "rain_mm", "elevation_m",
          "relief_m", "farm_index", "coastal"]


def read_raster(path):
    with Image.open(path) as raster:
        if raster.size != (2160, 1080):
            raise ValueError(f"Expected the global WorldClim 10 arc-minute grid: {path}")
        return np.asarray(raster).copy()


REGIONS = {
    "europe": ("eu", -25, 42, 34, 72),
    "china": ("as", 98, 123, 21, 42),
}


def prepare(source, region):
    code, min_lon, max_lon, min_lat, max_lat = REGIONS[region]
    elevation = read_raster(source / "wc2.1_10m_elev.tif")
    temperature = read_raster(source / "wc2.1_10m_bio_1.tif")
    rainfall = read_raster(source / "wc2.1_10m_bio_12.tif")
    longitude = -180 + (np.arange(2160) + .5) / 6
    latitude = 90 - (np.arange(1080) + .5) / 6
    reader = shapefile.Reader(str(source / f"hybas_{code}_lev06_v1c.shp"))
    records = []
    for item in reader.iterShapeRecords():
        west, south, east, north = item.shape.bbox
        if east < min_lon or west > max_lon or north < min_lat or south > max_lat:
            continue
        columns = np.flatnonzero((longitude >= west) & (longitude <= east))
        rows = np.flatnonzero((latitude >= south) & (latitude <= north))
        xx, yy = np.meshgrid(longitude[columns], latitude[rows])
        points = np.column_stack((xx.ravel(), yy.ravel()))
        contained = np.zeros(len(points), dtype=bool)
        breaks = [*item.shape.parts, len(item.shape.points)]
        for start, end in zip(breaks, breaks[1:]):
            ring = item.shape.points[start:end]
            contained ^= Polygon(ring).contains_points(points)
        t = temperature[np.ix_(rows, columns)].ravel()
        r = rainfall[np.ix_(rows, columns)].ravel()
        z = elevation[np.ix_(rows, columns)].ravel()
        mask = contained & (t > -100) & (r >= 0) & (z > -500)
        if not mask.any():
            continue
        lon, lat = points[mask].mean(axis=0)
        if not (min_lon <= lon <= max_lon and min_lat <= lat <= max_lat):
            continue
        z, t, r = z[mask], t[mask], r[mask]
        relief = float(np.quantile(z, .9) - np.quantile(z, .1))
        # Environmental index, not a crop or historical yield estimate.
        thermal = np.clip((t + 1) / 11, .08, 1)
        moisture = np.clip((r - 210) / 480, .08, 1)
        elevation_factor = np.exp(-np.maximum(z - 300, 0) / 1800)
        farm = float(np.mean(thermal * moisture * elevation_factor) * np.exp(-relief / 3600))
        attr = item.record.as_dict()
        records.append([attr["HYBAS_ID"], attr["NEXT_DOWN"], attr["MAIN_BAS"],
                        lon, lat, attr["SUB_AREA"], attr["UP_AREA"], int(mask.sum()),
                        float(t.mean()), float(r.mean()), float(z.mean()), relief,
                        farm, attr["COAST"]])
    records.sort()
    output = HERE / f"{region}-catchments.csv"
    with output.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(FIELDS)
        writer.writerows(records)
    print(f"Wrote {len(records)} catchments to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, help="Directory containing unpacked WorldClim and HydroBASINS files")
    parser.add_argument("--region", choices=REGIONS, default="europe")
    args = parser.parse_args()
    prepare(args.inputs, args.region)
~~~~

## model/hydraulic/spoils_experiment.py

[Executable source](../model/hydraulic/spoils_experiment.py)

~~~~python
"""Historical scenario sensitivity for one-time gains and damaged tax bases."""
import argparse
from itertools import product
from pathlib import Path

import numpy as np

from cascade_experiment import D, Geography, REGIONS, compile_network, layers, scenarios, simulate, starts, write
from cascade_geography import SpatialDefense, physical_graph
from legitimacy_experiment import Institutions, crisis_draws

OUT = Path(__file__).resolve().parent / "spoils-results"
ARMS = {"neither": (False, False), "treasury_only": (True, False),
        "damage_only": (False, True), "treasury_and_damage": (True, True)}


class Spoils:
    def __init__(self, draws, capture, damage):
        self.capture, self.damage = capture, damage
        self.impairment = np.zeros((draws, D))
        self.total_capture = np.zeros(draws)
        self.paid_events = np.zeros(draws, dtype=int)
        self.total_output_loss = np.zeros(draws)

    def output_multiplier(self):
        self.total_output_loss += self.impairment.sum(axis=1)
        multiplier = 1 - self.impairment
        self.impairment *= .82
        return multiplier

    def transfer(self, row, loser, winner, moved, former, treasuries, income):
        if self.capture:
            proportion = income[moved].sum() / income[former].sum()
            amount = max(0, treasuries[row, loser]) * .65 * proportion
            treasuries[row, loser] -= amount
            treasuries[row, winner] += amount
            self.total_capture[row] += amount
            self.paid_events[row] += amount > 0
        if self.damage:
            self.impairment[row, moved] = np.minimum(.45, self.impairment[row, moved] + .20)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", choices=REGIONS, required=True)
    parser.add_argument("--draws",type=int,default=32)
    parser.add_argument("--years",type=int,default=2000)
    args=parser.parse_args()
    if args.draws<1 or args.years<1:
        parser.error("Positive draws and years required")
    seeds=list(range(7,7+args.draws))
    geo=Geography.load(args.region)
    world=scenarios(seeds,args.years)
    regional=layers(geo)
    components=compile_network(regional[2])
    initial=starts(geo,seeds,7)
    routes,anchors=physical_graph(geo,1)
    flood,disease=(np.stack(a,axis=1) for a in zip(*(crisis_draws(geo,s,args.years) for s in seeds)))
    summary,endpoints=[],[]
    for profile,(name,(capture,damage)) in product(("concentrated","distributed"),ARMS.items()):
        spatial=SpatialDefense(geo,routes,anchors,"terrain",profile,"severe",world[0]["frontier"])
        institutions=Institutions(.24,True,flood,disease)
        spoils=Spoils(args.draws,capture,damage)
        result,_,_=simulate(geo,regional,components,initial,world,1,1,1,spatial,institutions,spoils)
        key=dict(region=args.region,profile=profile,arm=name)
        merged={**result,"unified_years":institutions.years_unified,"territorial_breakups":institutions.fragments,
                "captured_treasury":spoils.total_capture,"transfers_with_cash":spoils.paid_events,
                "district_output_loss_years":spoils.total_output_loss}
        endpoints.extend(dict(**key,seed=seed,**{k:v[i] for k,v in merged.items()}) for i,seed in enumerate(seeds))
        first=np.asarray(result["first_unified"])
        summary.append(dict(**key,draws=args.draws,ever_unified=int((first>0).sum()),
                            by_250=int(((first>0)&(first<=250)).sum()),ending_unified=int((result["final_states"]==1).sum()),
                            **{f"mean_{k}":float(np.mean(v)) for k,v in merged.items() if k in
                               ("unified_years","territorial_breakups","captured_treasury","transfers_with_cash",
                                "district_output_loss_years","territorial_gains","whole_absorptions")}))
        print(summary[-1],flush=True)
    OUT.mkdir(exist_ok=True)
    write(OUT/f"{args.region}-summary.csv",summary)
    write(OUT/f"{args.region}-endpoints.csv",endpoints)


if __name__=="__main__":
    main()
~~~~

## model/hydraulic/spoils_summary.py

[Executable source](../model/hydraulic/spoils_summary.py)

~~~~python
"""Validate the spoils scenarios and report paired changes."""
import csv
from itertools import product
from statistics import mean

from spoils_experiment import ARMS, OUT, REGIONS, write


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def main():
    records = [r for region in REGIONS for r in read(OUT/f"{region}-endpoints.csv")]
    keys = ("region","profile","arm","seed")
    index = {tuple(r[k] for k in keys):r for r in records}
    seeds = sorted({r["seed"] for r in records})
    profiles = ("concentrated","distributed")
    assert len(index)==len(records)
    assert set(index)==set(product(REGIONS,profiles,ARMS,seeds))
    for r in records:
        cash,damage=ARMS[r["arm"]]
        assert cash or float(r["captured_treasury"])==0
        assert damage or float(r["district_output_loss_years"])==0
        assert int(r["transfers_with_cash"])<=int(r["territorial_gains"])
    for region in REGIONS:
        baseline = read(OUT.parent/"legitimacy-results"/f"{region}-endpoints.csv")
        for r in baseline:
            if r["arm"]!="strong_contingent" or r["seed"] not in seeds:
                continue
            new=index[region,r["profile"],"neither",r["seed"]]
            for key in ("first_unified","final_states","years_unified","territorial_gains","whole_absorptions"):
                assert r[key]==new["unified_years" if key=="years_unified" else key],(key,r,new)
    contrasts=[]
    for region, profile in product(REGIONS,profiles):
        for a,b in (("treasury_only","neither"),("treasury_and_damage","damage_only"),
                    ("damage_only","neither"),("treasury_and_damage","neither")):
            for metric in ("first_unified","unified_years","territorial_gains","whole_absorptions","territorial_breakups"):
                pairs=[(int(index[region,profile,a,seed][metric]),int(index[region,profile,b,seed][metric]))
                       for seed in seeds]
                if metric=="first_unified":
                    pairs=[(x,y) for x,y in pairs if x and y]
                diff=[x-y for x,y in pairs]
                contrasts.append(dict(region=region,profile=profile,arm=a,control=b,metric=metric,
                                      pairs=len(diff),mean_difference=mean(diff) if diff else "",
                                      higher=sum(d>0 for d in diff),lower=sum(d<0 for d in diff)))
    write(OUT/"paired-contrasts.csv",contrasts)
    print(f"Verified {len(records)} trajectories and exact reproduction of the previous control")


if __name__=="__main__":
    main()
~~~~

## model/hydraulic/summarize.py

[Executable source](../model/hydraulic/summarize.py)

~~~~python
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
~~~~

## model/index.html

[Executable source](../model/index.html)

~~~~html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>One empire or two states? · Frontier Atlas</title>
<link rel="stylesheet" href="style.css">
<header><div class="wrap mast"><strong>Frontier Atlas</strong><span>Political economy · Model 01</span></div></header>
<main class="wrap">
  <section class="intro">
    <h1>One empire<br>or two states?</h1>
    <p>Run both political arrangements on the same landscape. Change how much pressure reaches the frontier, and how concentrated it is.</p>
  </section>
  <section class="workbench" aria-label="Model controls">
    <label>Landscape<select id="landscape"><option value="ridge">Ridge and lowlands</option><option value="plain">Open plain</option></select></label>
    <label>Total pressure <output id="pressure-value"></output><input id="pressure" type="range" min="0" max="1.6" step="0.05" value="0.8"></label>
    <label>Western concentration <output id="concentration-value"></output><input id="concentration" type="range" min="0" max="1" step="0.05" value="0.5"></label>
    <label>World seed<input id="seed" type="number" min="1" max="999999" value="7"></label>
  </section>
  <section class="section">
    <div class="section-head"><h2>Same world, two arrangements</h2><span id="split"></span></div>
    <div class="maps" id="maps" aria-live="polite"></div>
    <p class="legend"><i class="protected"></i> Protected <i class="exposed"></i> Exposed <b>◆</b> Capital <span>Darker cells have rougher terrain.</span></p>
  </section>
  <section class="section">
    <div class="section-head"><h2>Where viability changes</h2><label>Grid metric<select id="metric"><option value="viability">Viability advantage</option><option value="cost">Fiscal advantage</option><option value="coverage">Protection advantage</option></select></label></div>
    <p>Each cell compares both arrangements across 24 paired worlds. Select a cell to see that pressure scenario on the map.</p>
    <div id="matrix"></div>
    <p id="matrix-caption" aria-live="polite"></p>
  </section>
  <section class="section reference">
    <h2>One-dimensional reference</h2>
    <p>For a one-sided threat, the paper’s empire invests only after frontier pressure exceeds α(1 − δ). The reference also shows the two capital positions and investment from the paper’s no-threat, two-state equilibrium.</p>
    <div id="reference"></div>
  </section>
  <details class="section"><summary>Model assumptions and sources</summary>
    <p>The landscapes are synthetic. Population, terrain, attenuation and the minimum protected population share vary across draws. The same world is reused for both arrangements and throughout the pressure grid. Total pressure is split between the two edges. A value of 0% concentration splits it equally and 100% puts it all in the west.</p>
    <p>In the spatial model, pressure travels along east–west rows and falls with distance. A regime can stop pressure within its territory when local capacity meets the incoming load. This stops pressure farther along that row for the same regime. Each ruler chooses a capital and the least costly investment that covers its population threshold. Investment costs are quadratic. Each regime is fiscally viable when its own costs fit its tax base.</p>
    <p>The two-state border is fixed at the midpoint. Both states inherit a competition spending floor from the one-dimensional no-threat equilibrium. The spatial model uses this floor in place of a strategic border game. The reference cases are analytical. The spatial outcomes are simulations and use no historical calibration.</p>
    <p><a href="https://hit-u.repo.nii.ac.jp/record/2057398/files/wp2014-7.pdf">Ko, Koyama &amp; Sng, Unified China and Divided Europe, §3 and Appendix A</a> · <a href="https://github.com/TreyModels/ooa-coast-vs-herds">Out of Africa paired simulations</a></p>
  </details>
</main>
<script src="model.js"></script>
<script src="app.js"></script>
</html>
~~~~

## model/model.js

[Executable source](../model/model.js)

~~~~javascript
const WIDTH = 16;
const HEIGHT = 9;
const THETA = 1.5;
const TAX = 0.7;

function reference(lambda, alpha = 1, beta = 1, delta = 0.6, theta = THETA) {
  const low = alpha * (1 - delta) / 2;
  const distance = Math.cbrt(TAX / (4 * theta * beta ** 2));
  return {
    one: Math.max(0, lambda - 2 * low),
    competition: TAX / (4 * beta * theta * distance),
    distance,
    low
  };
}

function world(seed, landscape) {
  function random() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  const cells = [];
  const alpha = 0.55 + 0.55 * random();
  const beta = 0.8 + 0.55 * random();
  const delta = 0.5 + 0.19 * random();
  for (let row = 0; row < HEIGHT; row++) {
    for (let col = 0; col < WIDTH; col++) {
      const x = (col + 0.5) / WIDTH;
      const y = (row + 0.5) / HEIGHT;
      const ridge = Math.exp(-((x - (0.48 + 0.17 * Math.sin(y * 6))) ** 2) / 0.019);
      const terrain = (landscape === 'ridge' ? 1.5 * ridge : 0.12 * ridge) + random() * 0.27;
      const population = (0.25 + Math.sin(Math.PI * y) * (0.7 + 0.3 * Math.cos(x * 13))) *
        (0.7 + 0.6 * random()) / (1 + terrain);
      cells.push({ row, col, x, y, terrain, population });
    }
  }
  const total = cells.reduce((sum, cell) => sum + cell.population, 0);
  const domains = [
    cells,
    cells.filter(cell => cell.col < WIDTH / 2),
    cells.filter(cell => cell.col >= WIDTH / 2)
  ].map(domain => {
    const weight = domain.reduce((sum, cell) => sum + cell.population / total, 0);
    const candidates = domain.filter(cell => cell.row % 2 === 0 && cell.col % 2 === 1)
      .map(capital => ({
        capital,
        penalties: cells.map(cell => beta * ((capital.x - cell.x) ** 2 +
          0.24 * (capital.y - cell.y) ** 2) * (1 + (capital.terrain + cell.terrain) / 2))
      }));
    return { cells: domain, weight, candidates, first: domain[0].col, last: domain.at(-1).col };
  });
  return { cells, domains, alpha, beta, delta };
}

function evaluate(world, intensity, concentration, details = false) {
  const { cells, domains, alpha, beta, delta } = world;
  // Concentration redistributes a fixed total between the two edges.
  const west = intensity * (1 + concentration) / 2;
  const east = intensity * (1 - concentration) / 2;
  const westLoad = cells.map(cell => west - alpha * cell.x * (1 + 0.3 * cell.terrain));
  const eastLoad = cells.map(cell => east - alpha * (1 - cell.x) * (1 + 0.3 * cell.terrain));
  const floor = reference(0, alpha, beta, delta).competition;

  function solve(domain, minimum) {
    let best;
    const required = delta * domain.cells.reduce((sum, cell) => sum + cell.population, 0);
    for (const { capital, penalties } of domain.candidates) {
      // A barrier stops pressure farther along the same transect. Each side must be blocked.
      const thresholds = new Float64Array(cells.length);
      for (let row = 0; row < HEIGHT; row++) {
        let right = Infinity;
        for (let col = WIDTH - 1; col >= 0; col--) {
          const i = row * WIDTH + col;
          if (col < domain.first || col > domain.last) {
            thresholds[i] = eastLoad[i] <= 0 ? 0 : right;
            if (eastLoad[i] <= 0) right = 0;
            continue;
          }
          right = Math.min(right, eastLoad[i] > 0 ? eastLoad[i] + penalties[i] : 0);
          thresholds[i] = right;
        }
        let left = Infinity;
        for (let col = 0; col < WIDTH; col++) {
          const i = row * WIDTH + col;
          if (westLoad[i] <= 0) left = 0;
          else if (col >= domain.first && col <= domain.last) left = Math.min(left, westLoad[i] + penalties[i]);
          thresholds[i] = Math.max(left, thresholds[i]);
        }
      }
      const ranked = domain.cells.map(cell => ({
        cell, threshold: thresholds[cell.row * WIDTH + cell.col]
      })).sort((a, b) => a.threshold - b.threshold);
      let weight = 0;
      let need = 0;
      for (const { cell, threshold } of ranked) {
        weight += cell.population;
        need = threshold;
        if (weight >= required) break;
      }
      const investment = Math.max(minimum, need);
      const cost = THETA * investment ** 2;
      const supported = ranked.reduce((sum, entry) => sum +
        (entry.threshold <= investment ? entry.cell.population : 0), 0);
      if (!best || cost < best.cost - 1e-10 ||
          (Math.abs(cost - best.cost) <= 1e-10 && supported > best.supported)) {
        best = { capital, cost, supported, ranked, investment, surplus: TAX * domain.weight - cost };
      }
    }
    return best;
  }

  const united = [solve(domains[0], 0)];
  const divided = [solve(domains[1], floor), solve(domains[2], floor)];
  const total = cells.reduce((sum, cell) => sum + cell.population, 0);
  function summarize(regimes) {
    const result = {
      viable: regimes.every(regime => regime.surplus >= 0),
      cost: regimes.reduce((sum, regime) => sum + regime.cost, 0),
      protected: regimes.reduce((sum, regime) => sum + regime.supported, 0) / total
    };
    if (details) result.regimes = regimes;
    return result;
  }
  return { united: summarize(united), divided: summarize(divided) };
}

if (typeof module !== 'undefined') module.exports = { reference, world, evaluate, WIDTH, HEIGHT };
~~~~

## model/reproduce_paper.py

[Executable source](../model/reproduce_paper.py)

~~~~python
"""Reproduce the model outcomes in Appendix A.6 of the June 2014 working paper."""
import math


def damage_area(pressure, alpha, beta, capital, investment, endpoint):
    """Integrate residual damage until the first blocking point or domain edge."""
    linear = -alpha - 2 * beta * capital
    constant = pressure - investment + beta * capital**2
    discriminant = linear**2 - 4 * beta * constant
    if constant <= 0:
        return 0.0, 0.0
    cutoff = endpoint
    if discriminant >= 0:
        candidate = (-linear - math.sqrt(discriminant)) / (2 * beta)
        if 0 <= candidate <= endpoint:
            cutoff = candidate
    area = cutoff * (constant + cutoff * (linear / 2 + cutoff * beta / 3))
    return area, cutoff


def reproduce():
    pressure, alpha, beta, delta, taxable_income, theta = 20, 35, 100, .45, 1500, 1

    empire_capital = 1 - delta
    required = max(0, pressure - alpha * empire_capital)
    empire_investment = min(required, 1 / (2 * theta))
    rebate = required - empire_investment
    literal_damage, _ = damage_area(
        pressure, alpha, beta, empire_capital, empire_investment, 1
    )

    # The published number is recovered by flooring local strength at zero
    # and ending the damage integral at the rebate-adjusted cutoff.
    lower = max(0, empire_capital - math.sqrt(empire_investment / beta))
    upper = empire_capital
    area_strength = (empire_investment * (upper - lower)
                     - beta * (upper - lower) ** 3 / 3)
    empire_damage = pressure * upper - alpha * upper**2 / 2 - area_strength

    separation = (taxable_income / (4 * theta * beta**2)) ** (1 / 3)
    state_capital = (1 - separation) / 2
    state_investment = taxable_income / (4 * beta * theta * separation)
    half_damage, state_cutoff = damage_area(
        pressure, alpha, beta, state_capital, state_investment, .5
    )
    if 1 - 2 * state_cutoff < delta:
        raise ValueError("Appendix example requires a slack two-state protection constraint")

    benchmarks = {
        "Empire capital": (empire_capital, .55, 2),
        "Empire investment": (empire_investment, .5, 1),
        "Empire tax rebate": (rebate, .25, 2),
        "Empire shock income effect": (rebate - empire_damage, -5.4327, 4),
        "Each state's capital, measured from its frontier": (state_capital, .33264, 5),
        "Each state's investment": (state_investment, 11.204, 3),
        "Two-state shock damage": (2 * half_damage, 4.6374, 4),
        "Shock income gap, using rounded components": (
            round(rebate - empire_damage, 4) + round(2 * half_damage, 4), -.7953, 4
        ),
    }
    return benchmarks, rebate - literal_damage + 2 * half_damage


if __name__ == "__main__":
    matches = []
    print(f"{'Quantity':52} {'Computed':>12} {'Paper':>12}  Check")
    benchmarks, literal_gap = reproduce()
    for quantity, (calculated, published, digits) in benchmarks.items():
        match = math.isclose(calculated, published, abs_tol=.5 * 10**-digits)
        matches.append(match)
        print(f"{quantity:52} {calculated:12.6f} {published:12.{digits}f}  {'OK' if match else 'DIFF'}")
    print(f"Shock income gap under the literal physical-blocking equation: {literal_gap:.6f}")
    if not all(matches):
        raise SystemExit(1)
~~~~

## model/style.css

[Executable source](../model/style.css)

~~~~css
:root{color-scheme:light;--paper:#f7f4eb;--ink:#252b24;--muted:#5a6356;--rule:#d1d2c4;--green:#356d59;--rust:#a55638}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,sans-serif}
.wrap{width:min(1100px,calc(100% - 40px));margin:auto}
header{border-bottom:1px solid var(--rule)}
.mast,.section-head{display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap}
.mast{padding:14px 0}
.mast span,.section-head span{color:var(--muted);font-size:.85rem}
.intro{padding:46px 0 32px;display:grid;grid-template-columns:1.4fr 1fr;gap:2rem;align-items:end}
h1,h2,h3,p{margin:0}
h1{font:500 clamp(3.5rem,9vw,7.4rem)/.9 Georgia,serif;letter-spacing:-.07em}
.intro p{max-width:32ch;color:var(--muted);font-size:1.15rem}
.workbench{display:grid;grid-template-columns:1.15fr 1.5fr 1.5fr .7fr;gap:1.4rem;background:#e8ebdf;padding:18px 22px;border-top:2px solid var(--green)}
label{font-size:.83rem;font-weight:650;display:block}
output{float:right;color:var(--green);font-variant-numeric:tabular-nums}
input,select{display:block;width:100%;font:inherit;accent-color:var(--green);margin-top:8px}
select,input[type=number]{background:#fbfaf4;color:var(--ink);border:1px solid #9ca69a;border-radius:3px;padding:6px}
.section{margin:34px 0;padding-top:17px;border-top:1px solid var(--rule)}
h2{font:500 clamp(1.7rem,4vw,2.5rem)/1.1 Georgia,serif}
h3{font:500 1.35rem Georgia,serif;margin-bottom:10px}
.maps{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:17px}
figure{margin:0;padding:13px;background:#efeee3;border:1px solid var(--rule)}
canvas{display:block;width:100%;height:auto;background:#e1e2d5}
figcaption,.legend,.section p{margin-top:10px;color:var(--muted);font-size:.88rem}
figcaption strong{color:var(--ink)}
.legend{display:flex;gap:.45rem;align-items:center;flex-wrap:wrap}
.legend i{width:.8rem;height:.8rem;margin-left:.6rem;display:inline-block}
.legend i:first-child{margin-left:0}
.legend b{margin-left:.6rem}
.protected{background:var(--green)}.exposed{background:var(--rust)}
#matrix{overflow:auto;margin-top:15px}
table{border-spacing:3px;width:100%;min-width:480px;table-layout:fixed;font-size:.8rem;text-align:center}
th{font-weight:650;color:var(--muted)}
button{font:inherit;color:var(--ink);cursor:pointer}
table button{width:100%;height:34px;border:1px solid transparent;border-radius:2px}
table button[aria-pressed=true]{border:2px solid var(--ink);font-weight:750}
button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid #385e9c;outline-offset:2px}
#reference{margin-top:14px;display:flex;gap:1.2rem;flex-wrap:wrap}
#reference div{flex:1;min-width:180px;padding:12px;background:#e8ebdf}
#reference strong{display:block;font:500 1.6rem Georgia,serif}
details{padding-bottom:40px}
summary{cursor:pointer;font-weight:700}
a{color:var(--green)}
@media(max-width:700px){.intro,.maps{grid-template-columns:1fr}.intro{gap:1rem;padding-top:32px}.workbench{grid-template-columns:1fr 1fr;gap:12px}.wrap{width:calc(100% - 28px)}}
~~~~

## paper/build_appendix.py

[Executable source](build_appendix.py)

~~~~python
"""Regenerate the complete source listings and inventory the result tables."""
from pathlib import Path
import csv

PAPER = Path(__file__).resolve().parent
ROOT = PAPER.parent
MODEL = ROOT / "model"
LANGUAGES = {".py": "python", ".c": "c", ".js": "javascript", ".html": "html", ".css": "css", ".sh": "bash"}


def main():
    sources = [path for path in MODEL.rglob("*") if path.is_file() and path.suffix in LANGUAGES]
    sources.extend([Path(__file__).resolve(), ROOT / "sources/fetch-original.sh"])
    appendix = [
        "# Electronic Appendix C. Complete source listings",
        "",
        "The executable copies in the research package are canonical. Regenerate this display with "
        "`python paper/build_appendix.py`. Input data recipes accompany each run in the runbook.",
        "",
    ]
    for path in sorted(sources):
        name = path.relative_to(ROOT).as_posix()
        link = path.relative_to(PAPER).as_posix() if path.parent == PAPER else "../" + name
        appendix.extend((f"## {name}", "", f"[Executable source]({link})", "",
                         "~~~~" + LANGUAGES[path.suffix], path.read_text().rstrip(), "~~~~", ""))
    (PAPER / "source-appendix.md").write_text("\n".join(appendix).rstrip() + "\n")
    files = [p for p in MODEL.rglob("*.csv") if any(part == "results" or part.endswith("-results")
                                                     for part in p.relative_to(MODEL).parts)]
    with (PAPER / "archive-index.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["path_from_project_root", "data_rows", "columns"])
        for path in sorted(files):
            with path.open(newline="") as content:
                rows = csv.reader(content)
                header = next(rows)
                writer.writerow([path.relative_to(ROOT).as_posix(), sum(1 for _ in rows), "; ".join(header)])
    print(f"Listed {len(sources)} source files and indexed {len(files)} result tables")


if __name__ == "__main__":
    main()
~~~~

## sources/fetch-original.sh

[Executable source](../sources/fetch-original.sh)

~~~~bash
#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
target=wp2014-7.pdf
temp=$(mktemp "./${target}.XXXXXX")
trap 'rm -f -- "$temp"' EXIT
curl --fail --silent --show-error --location \
  'https://hit-u.repo.nii.ac.jp/record/2057398/files/wp2014-7.pdf' --output "$temp"
printf '%s  %s\n' '722c21657c3485f6c6d3eb3360b15824c41924b1dc2b75f69d96d714dad9a005' "$temp" | sha256sum --check --status
mv -- "$temp" "$target"
printf 'Verified original working paper at %s/%s\n' "$PWD" "$target"
~~~~
