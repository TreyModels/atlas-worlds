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
