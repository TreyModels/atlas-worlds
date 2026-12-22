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
