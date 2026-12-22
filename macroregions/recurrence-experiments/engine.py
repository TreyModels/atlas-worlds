"""Restartable implementation of the checkpoint's local-autonomy model.

The default step preserves the published random streams and arithmetic. New
institutional rules apply only when an explicit frozen footprint is supplied.
"""
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
INPUTS = ROOT.parent / 'economy'


def load_grid(region):
    return dict(np.load(INPUTS / f'{region}-cells.npz'))


def initial_state(grid, start=None):
    owner = grid['start'].copy() if start is None else start.copy()
    return dict(owner=owner, people=grid['people'].copy(),
                authority=np.where(owner > 0, 1., 0.), partner=np.zeros(len(owner), int),
                kind=np.zeros(len(owner), int), nextid=int(max(owner.max(), grid['ids'].max())) + 1,
                t=0)


def copy_state(state):
    return {k: v.copy() if isinstance(v, np.ndarray) else v for k, v in state.items()}


def save_state(path, state):
    np.savez_compressed(path, **state)


def load_state(path):
    state = dict(np.load(path))
    for k in ('nextid', 't'):
        state[k] = int(state[k])
    return state


def accounts(grid, state):
    owner, people, authority = (state[k] for k in ('owner', 'people', 'authority'))
    adj = grid['adj']
    ceiling = grid['area'] * (5 + 120 * grid['farm'])
    food = np.minimum(ceiling, people * (1 + .8 * grid['farm']))
    surplus = np.maximum(0, food - people)
    receipts = .18 * authority * surplus
    partner, kind = state['partner'], state['kind']
    active = (partner > 0) & (owner == 0) & (people > 0) & (owner[adj] == partner).any(axis=0)
    # The published code expires invalid agreements before accounts and transitions.
    partner[~active] = 0
    kind[~active] = 0
    fees = surplus * np.select([kind == 1, kind == 2], [.05, .02], default=0.)
    n = state['nextid']
    total = lambda value: np.bincount(owner, weights=value, minlength=n)
    revenue = total(receipts) + np.bincount(partner, weights=fees, minlength=n)
    fraction = grid['inside'] / grid['area']
    return dict(food=food, surplus=surplus, receipts=receipts, fees=fees,
                regional=total(grid['inside']), domain=total(grid['area']), revenue=revenue,
                pop_region=total(people * fraction),
                tax_region=total(receipts * fraction) + np.bincount(partner, weights=fees * fraction, minlength=n))


def summary(grid, state, a=None):
    a = accounts(grid, state) if a is None else a
    owner = state['owner']
    ids = np.flatnonzero(a['regional'][1:] > 0) + 1
    biggest = int(ids[np.argmax(a['regional'][ids])]) if len(ids) else 0
    return dict(elapsed=state['t'], states=len(ids), largest_id=biggest,
                largest_km2=float(a['regional'][biggest]) if biggest else 0.,
                assigned_km2=float(a['regional'][ids].sum()), unassigned_km2=float(a['regional'][0]),
                population=float(a['pop_region'].sum()), governed_population=float(a['pop_region'][ids].sum()),
                revenue=float(a['tax_region'][ids].sum()),
                inhabited_local_km2=float(grid['inside'][(owner == 0) & (state['people'] > 0)].sum()),
                tribute_km2=float(grid['inside'][state['kind'] == 1].sum()),
                trade_km2=float(grid['inside'][state['kind'] == 2].sum()))


def step(grid, state, seed, *, footprint=None, successor_ids=(), network=False):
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
        if footprint is None or not successor_ids:
            raise ValueError('A network needs a frozen footprint and immediate successors')
        eligible = footprint & np.isin(new, successor_ids)
        local_transfer = eligible & changed & np.isin(owner, successor_ids)
        # Shared records survive transfers among the four immediate successors.
        updated[local_transfer] = authority[local_transfer]
        continuing = eligible & (~changed | local_transfer)
        updated[continuing] = 1 - (1 - authority[continuing]) * np.exp(-5 / 20)
    abundance = np.divide(a['food'] - people, people, out=np.zeros_like(a['food']), where=people > 0)
    growth = np.clip(.005 * abundance, -.02, .002)
    state.update(owner=new, authority=updated, people=people * np.exp(5 * growth), nextid=n, t=t + 5)
    return state


def check_state(grid, state):
    assert state['owner'].min() >= 0 and state['owner'].max() < state['nextid']
    assert state['partner'].min() >= 0 and state['partner'].max() < state['nextid']
    assert np.isfinite(state['people']).all() and (state['people'] >= 0).all()
    assert ((state['authority'] >= 0) & (state['authority'] <= 1)).all()
    assert (state['authority'][state['owner'] == 0] == 0).all()
    a = accounts(grid, state)
    np.testing.assert_allclose(a['regional'].sum(), grid['inside'].sum(), rtol=1e-12)
    assert not ((state['kind'] > 0) & (state['owner'] != 0)).any()


def simulate(grid, seed, start=None, end=2000, capture=False):
    state = initial_state(grid, start)
    rows, snapshot, candidate = [], None, {}
    while True:
        a = accounts(grid, state)
        rows.append(summary(grid, state, a))
        if capture and snapshot is None and state['t'] <= 1500:
            qualifying = set(np.flatnonzero(a['regional'][1:] >= 1e6) + 1)
            candidate = {i: candidate.get(i, state['t']) for i in qualifying}
            ready = [i for i in qualifying if state['t'] - candidate[i] >= 50]
            if ready:
                focal = max(ready, key=lambda i: a['regional'][i])
                snapshot = (copy_state(state), int(focal))
        if state['t'] == end:
            break
        step(grid, state, seed)
        if state['t'] % 100 == 0:
            check_state(grid, state)
    return rows, snapshot, state
