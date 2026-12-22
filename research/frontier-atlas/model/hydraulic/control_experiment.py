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
