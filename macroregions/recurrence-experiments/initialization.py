"""Declared map-coverage experiments; deterministic graph partitions."""
from collections import deque
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import argparse
import json
import time
import numpy as np
import pandas as pd
from engine import ROOT, load_grid, simulate, save_state
from measurement import measure

OUT = ROOT / 'initialization'


def partition(grid, mask, target, seed):
    """Random-seeded multi-source graph growth, connected within each polity.

    Seed each graph component separately, then breadth-first assign to centers.
    Domain area sets the number of centers; it does not bound realized size.
    """
    rng = np.random.default_rng(seed)
    adj = grid['adj']
    remaining = mask.copy()
    labels = np.zeros(len(mask), dtype=int)
    nextid = 1
    for first in np.flatnonzero(mask):
        if not remaining[first]:
            continue
        remaining[first] = False
        component = [int(first)]
        queue = deque([int(first)])
        while queue:
            i = queue.popleft()
            for j in adj[:, i]:
                if remaining[j]:
                    remaining[j] = False
                    component.append(int(j))
                    queue.append(int(j))
        component = np.asarray(component)
        count = min(len(component), max(1, int(round(grid['area'][component].sum() / target))))
        centers = rng.choice(component, count, replace=False)
        queue = deque()
        for center in centers:
            labels[center] = nextid
            nextid += 1
            queue.append(int(center))
        while queue:
            i = queue.popleft()
            for j in adj[:, i]:
                if mask[j] and labels[j] == 0:
                    labels[j] = labels[i]
                    queue.append(int(j))
    assert (labels[mask] > 0).all() and (labels[~mask] == 0).all()
    return labels


def make_map(grid, family, level, map_seed):
    start = grid['start'].copy()
    if family == 'control':
        return start
    if family in ('fill', 'synthetic'):
        mask = ((start == 0) & (grid['people'] > 0)) if family == 'fill' else np.ones(len(start), bool)
        labels = partition(grid, mask, level, map_seed)
        offset = int(start.max()) if family == 'fill' else 0
        start[mask] = labels[mask] + offset
    elif family == 'hide':
        known = start > 0
        labels = partition(grid, known, 20000, map_seed)
        areas = np.bincount(labels, weights=grid['area'])
        rng = np.random.default_rng([map_seed, 77])
        order = rng.permutation(np.flatnonzero(areas[1:] > 0) + 1)
        target = grid['area'][known].sum() * level
        cumulative = np.cumsum(areas[order])
        # Include the empty selection as a candidate, choose closest patch boundary.
        count = int(np.argmin(np.abs(np.r_[0., cumulative] - target)))
        start[np.isin(labels, order[:count])] = 0
    else:
        raise ValueError(family)
    assert (start >= 0).all()
    return start


def map_stats(grid, start):
    areas = np.bincount(start, weights=grid['area'])
    inside = np.bincount(start, weights=grid['inside'])
    valid = areas[1:][areas[1:] > 0]
    fraction = grid['inside'] / grid['area']
    population = grid['people'] * fraction
    changed = start != grid['start']
    hidden = (grid['start'] > 0) & (start == 0)
    known_area = grid['area'][grid['start'] > 0].sum()
    return dict(initial_states_domain=len(valid), initial_states_inside=int((inside[1:] > 0).sum()),
                state_area_median=float(np.median(valid)) if len(valid) else 0.,
                state_area_p10=float(np.quantile(valid, .1)) if len(valid) else 0.,
                state_area_p90=float(np.quantile(valid, .9)) if len(valid) else 0.,
                largest_initial_domain=float(max(valid, default=0)),
                assigned_area_share=float(grid['inside'][start > 0].sum() / grid['inside'].sum()),
                assigned_population_share=float(population[start > 0].sum() / population.sum()),
                changed_inside_km2=float(grid['inside'][changed].sum()),
                hidden_known_domain_share=float(grid['area'][hidden].sum() / known_area),
                hidden_inside_km2=float(grid['inside'][hidden].sum()))


def config_name(region, family, level, map_seed):
    return f'{region.replace(" ", "-")}-{family}-{level:g}-{map_seed}'


def task(job):
    region, family, level, map_seed, seed = job
    name = config_name(region, family, level, map_seed)
    path = OUT / 'runs' / f'{name}-seed{seed}.csv'
    if path.exists():
        return str(path.name), 'cached'
    grid = load_grid(region)
    start = make_map(grid, family, level, map_seed)
    rows, snapshot, _ = simulate(grid, seed, start, capture=family == 'control')
    data = pd.DataFrame(rows)
    metadata = dict(region=region, family=family, level=level, map_seed=map_seed, seed=seed)
    if family == 'control' and snapshot is not None:
        state, focal = snapshot
        stem = f'{region.replace(" ", "-")}-seed{seed}'
        save_state(OUT / 'snapshots' / f'{stem}.npz', state)
        (OUT / 'snapshots' / f'{stem}.json').write_text(json.dumps({**metadata, 'focal': focal, 'elapsed': state['t']}, indent=2) + '\n')
    data.to_csv(path.with_suffix('.tmp'), index=False)
    path.with_suffix('.tmp').replace(path)
    return str(path.name), 'completed'


def jobs():
    for region in ('Europe', 'East Asia'):
        for seed in range(101, 109):
            yield region, 'control', 0, 0, seed
        for family, levels in [('fill', (20000, 60000)), ('hide', (.25, .5)), ('synthetic', (20000, 60000))]:
            for level in levels:
                for map_seed in (501, 502, 503):
                    for seed in range(101, 109):
                        yield region, family, level, map_seed, seed


def summarize():
    endpoints, spells, maps, qualifications = [], [], [], []
    seen = set()
    for job in jobs():
        region, family, level, map_seed, seed = job
        name = config_name(region, family, level, map_seed)
        key = dict(region=region, family=family, level=level, map_seed=map_seed, seed=seed)
        file = OUT / 'runs' / f'{name}-seed{seed}.csv'
        if not file.exists():
            continue
        d = pd.read_csv(file)
        assert np.array_equal(d.elapsed, np.arange(0, 2001, 5))
        assert ((d.tribute_km2 + d.trade_km2) <= d.inhabited_local_km2 + 1e-6).all()
        endpoints.append({**key, **d.iloc[-1].to_dict()})
        if name not in seen:
            grid = load_grid(region)
            start = make_map(grid, family, level, map_seed)
            maps.append({k: v for k, v in key.items() if k != 'seed'} | map_stats(grid, start))
            # Numeric political assignments permit inspection and exact replay.
            np.savez_compressed(OUT / 'maps' / f'{name}.npz', start=start)
            seen.add(name)
        for threshold in (500000, 1000000, 2000000):
            for duration, exit_ratio in ((0, 1.), (50, 1.), (50, .8)):
                result = measure(d.elapsed, d.largest_km2, threshold, duration, exit_ratio)
                result.pop('losses')
                spells.append({**key, 'threshold_km2': threshold, 'duration': duration, 'exit_ratio': exit_ratio, **result})
        if family == 'control':
            meta = OUT / 'snapshots' / f'{region.replace(" ", "-")}-seed{seed}.json'
            qualifications.append({**key, 'qualified': meta.exists(), 'qualification_time': json.loads(meta.read_text())['elapsed'] if meta.exists() else None})
    pd.DataFrame(endpoints).to_csv(OUT / 'endpoints.csv', index=False)
    pd.DataFrame(spells).to_csv(OUT / 'recurrence.csv', index=False)
    pd.DataFrame(maps).to_csv(OUT / 'maps.csv', index=False)
    pd.DataFrame(qualifications).to_csv(OUT / 'qualifications.csv', index=False)
    e = pd.DataFrame(endpoints)
    if e.empty:
        return
    # Each map realization retains an eight-seed denominator.
    rec = pd.DataFrame(spells).query('threshold_km2 == 1000000 and duration == 50 and exit_ratio == .8')
    summary = e.groupby(['region', 'family', 'level', 'map_seed']).agg(n=('seed', 'size'),
                median_largest_km2=('largest_km2', 'median'), median_states=('states', 'median'))
    stats = rec.groupby(['region', 'family', 'level', 'map_seed']).agg(formed=('formed', 'sum'),
                runs_with_loss=('n_losses', lambda x: (x > 0).sum()),
                runs_with_return=('n_returns', lambda x: (x > 0).sum()))
    summary.join(stats).to_csv(OUT / 'summary.csv')
    controls = e[e.family == 'control'].set_index(['region', 'seed'])
    pairs = []
    for row in e[e.family != 'control'].to_dict('records'):
        ref = controls.loc[(row['region'], row['seed'])]
        pairs.append({k: row[k] for k in ('region', 'family', 'level', 'map_seed', 'seed')} |
                     {f'delta_{m}': row[m] - ref[m] for m in ('largest_km2', 'states', 'revenue', 'assigned_km2')})
    pd.DataFrame(pairs).to_csv(OUT / 'paired.csv', index=False)
    print(summary.join(stats).round().to_string())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--summarize-only', action='store_true')
    parser.add_argument('--control-only', action='store_true')
    args = parser.parse_args()
    for folder in (OUT, OUT / 'runs', OUT / 'snapshots', OUT / 'maps'):
        folder.mkdir(exist_ok=True)
    if not args.summarize_only:
        work = [job for job in jobs() if not args.control_only or job[1] == 'control']
        begin = time.monotonic()
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(task, job) for job in work]
            for i, future in enumerate(as_completed(futures), 1):
                name, status = future.result()
                if i % 8 == 0 or i == len(work):
                    print(f'{i}/{len(work)} {status}: {name}; {time.monotonic()-begin:.1f}s', flush=True)
    summarize()


if __name__ == '__main__':
    main()
