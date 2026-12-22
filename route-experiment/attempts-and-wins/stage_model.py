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
    attempts = np.zeros(n,dtype=int)
    wins = attempts.copy()
    available = attempts.copy()
    unified_years = np.zeros(n, dtype=int)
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
        raw_challenger = challenger
        defenders = power[rr, owner][:, :, None]
        if spatial is not None:
            centers = seat[rr, owner]
            attacker_reach = spatial.challenger_distance[centers[:, None, :], ids[None, :, None]]
            defender_reach = spatial.defender_distance[centers, ids]
            attacker_access = np.exp(-spatial.projection * attacker_reach**2)
            challenger = challenger * attacker_access
            defenders = defenders * np.exp(-spatial.projection * defender_reach**2)[:, :, None]
        aid = defense_aid[rr, owner][:, :, None] * (owner[:, None, :] == lead[:, None, None])
        margin = (challenger-defenders-aid) / np.maximum(challenger+defenders+aid, .025)
        if institutions is not None:
            margin = institutions.adjust_margin(margin, owner)
        best_neighbor = np.argmax(np.where(border, margin, -2), axis=2)
        odds_margin = np.take_along_axis(margin, best_neighbor[:, :, None], axis=2).squeeze(2)
        def stage_inputs(distances):
            reach = distances[centers[:, None, :], ids[None, :, None]]
            access = np.exp(-spatial.projection * reach**2)
            projected = raw_challenger * access
            balance = (projected-defenders-aid) / np.maximum(projected+defenders+aid, .025)
            return (np.take_along_axis(balance, best_neighbor[:, :, None], axis=2).squeeze(2),
                    np.take_along_axis(access, best_neighbor[:, :, None], axis=2).squeeze(2))
        attempt_margin, attempt_access = stage_inputs(spatial.attempt_distance)
        win_margin, _ = stage_inputs(spatial.win_distance)
        pressure_to_challenge = .018 + .21*np.clip(attempt_margin-.10, 0, .7)
        local_debt = debt_stress[rr, owner]
        current_loss = np.maximum(1-material, 0)
        pressure_to_challenge += .075 * current_loss + .065 * np.clip(local_debt, 0, 1)
        if spatial is not None:
            access = np.take_along_axis(attacker_access, best_neighbor[:, :, None], axis=2).squeeze(2)
            pressure_to_challenge *= attempt_access
        challengers = border.any(axis=2) & (opportunity[t] < pressure_to_challenge)
        challenge_counts[:, t] = challengers.any(axis=1)
        revolt_pressure = 1.55*local_debt + .42*current_loss + .30*(.65-authority)
        if institutions is not None:
            revolt_pressure = institutions.adjust_rebellion(revolt_pressure, owner)
        breakaway = (members.sum(axis=1)[rr, owner] > 1) & (revolt_draw[t] <
            p["rebellion"][:, None] * np.clip(revolt_pressure, 0, .80))
        contest = challengers & (political[t, :, 0, None] <
                                 np.clip(.31 + .62*win_margin + .19*current_loss, .025, .93))
        available += border.any(axis=2).sum(axis=1)
        attempts += challengers.sum(axis=1)
        wins += contest.sum(axis=1)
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
                    remaining_reach = spatial.absorption_distance[seat[r, winner], former]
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
        unified_years += last_n_states == 1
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
    return dict(attempts=attempts,wins=wins,available=available,unified_years=unified_years, first_unified=first_unified, final_states=last_n_states,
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
