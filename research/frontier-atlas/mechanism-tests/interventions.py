"""Experimental transition; the frozen base engine remains unchanged.

Source: macroregions/recurrence-experiments/engine.py step. Only jurisdiction
coordination and separated inheritance components differ. Exact default and
combined-network replay are checked before execution.
"""
import numpy as np
from engine import accounts
from coordination import coordinate_transfers

def step(grid, state, seed, *, footprint=None, successor_ids=(), network=False, fast_recovery=False, preserve_authority=False, coordinated=False, districts=None, audit=None):
    a = accounts(grid, state)
    owner, people = state['owner'], state['people']
    authority, partner, kind = (state[k] for k in ('authority', 'partner', 'kind'))
    area, adj, row, col = (grid[k] for k in ('area', 'adj', 'row', 'col'))
    n, t = state['nextid'], state['t']
    initial = grid['people']
    initial_surplus = np.maximum(0, np.minimum(area * (5 + 120 * grid['farm']), initial * (1 + .8 * grid['farm'])) - initial)
    reference = .18 * initial_surplus.sum() / area.sum()
    rng = np.random.default_rng([seed, t])
    idx = np.arange(len(area))
    neighbor = adj[rng.integers(4, size=len(area)), idx]
    trial = rng.random(len(area))
    birth_draw = rng.random(len(area))
    rival = owner[neighbor]
    cohesion = (owner[adj] == owner).mean(axis=0)
    resource = a['revenue'] / reference
    strength = (resource + 1000) ** .30
    share = strength[rival] / (strength[rival] + strength[owner])
    probability = np.where(owner == 0, .30, .35 * share * (1 - .55 * cohesion))
    new = owner.copy()
    changes = (rival > 0) & (owner != rival) & (trial < probability)
    extra = np.random.default_rng([seed, t, 2])
    end = extra.random(len(area)) < .10
    partner[end] = 0
    kind[end] = 0
    contact = changes & (owner == 0) & (people > 0)
    peace = contact & (partner == rival)
    contact &= ~peace
    changes[peace] = False
    outcome = extra.random(len(area))
    retained = contact & (outcome >= 1 / 3)
    changes[retained] = False
    deal = retained & (partner == 0)
    kind[deal] = np.where(outcome[deal] < (1 + 1 / 3) / 2, 1, 2)
    partner[deal] = rival[deal]
    new[changes] = rival[changes]
    if coordinated:
        if districts is None or footprint is None:
            raise ValueError('Coordinated transfers require fixed districts and footprint')
        new, transfer_audit = coordinate_transfers(owner, new, area, districts,
                                                   np.random.default_rng([seed, t, 3]))
    else:
        gross = float(area[(new != owner) & footprint].sum()) if footprint is not None else 0.
        transfer_audit = dict(ordinary_gross_area=gross, coordinated_expected_area=gross,
                              coordinated_realized_area=gross, active_parts=0)
        inside_changes = (new != owner) & footprint if footprint is not None else np.zeros(len(owner), bool)
        by = np.bincount(new, weights=area * inside_changes, minlength=n)
        transfer_audit['bidder_rows'] = [dict(bidder=int(i), ordinary_area=float(by[i]),
                expected_area=float(by[i]), realized_area=float(by[i])) for i in np.flatnonzero(by > 0)]
    if audit is not None:
        audit.update(transfer_audit)
    lotteries = np.random.default_rng([seed, t, 1]).random((n, 3))
    for i in np.flatnonzero((a['domain'] > 60000) & (lotteries[:, 0] < .004)):
        if not i:
            continue
        members = np.flatnonzero(new == i)
        if len(members) < 4:
            continue
        size = len(members)
        ai, bi = int(lotteries[i, 1] * size), int(lotteries[i, 2] * (size - 1))
        ac, bc = members[ai], members[bi + (bi >= ai)]
        da = (row[members] - row[ac]) ** 2 + (col[members] - col[ac]) ** 2
        db = (row[members] - row[bc]) ** 2 + (col[members] - col[bc]) ** 2
        new[members[da < db]] = n
        n += 1
    for i in np.flatnonzero((new == 0) & (birth_draw < .000015)):
        new[i] = n
        n += 1
    changed = new != owner
    updated = np.where(new == 0, 0., np.where(changed, .25, 1 - (1 - authority) * np.exp(-5 / 40)))
    if network:
        fast_recovery = preserve_authority = True
    if fast_recovery or preserve_authority:
        if footprint is None or not successor_ids:
            raise ValueError('Inheritance requires a frozen footprint and immediate successors')
        eligible = footprint & np.isin(new, successor_ids)
        local_transfer = eligible & changed & np.isin(owner, successor_ids)
        preserved = local_transfer if preserve_authority else np.zeros(len(owner), bool)
        continuing = eligible & (~changed | preserved)
        tau = 20 if fast_recovery else 40
        updated[continuing] = 1 - (1 - authority[continuing]) * np.exp(-5 / tau)
    abundance = np.divide(a['food'] - people, people, out=np.zeros_like(a['food']), where=people > 0)
    growth = np.clip(.005 * abundance, -.02, .002)
    state.update(owner=new, authority=updated, people=people * np.exp(5 * growth), nextid=n, t=t + 5)
    return state
