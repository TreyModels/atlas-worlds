"""Political assignments crossed with initial fiscal endowments, no new maps."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import argparse
import hashlib
import json
import sys
import time
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
PRIOR = REPO / 'macroregions' / 'recurrence-experiments'
sys.path.insert(0, str(PRIOR))
from engine import load_grid, initial_state, accounts, summary, step, check_state
from measurement import measure

OUT = ROOT / 'coverage'


def designs():
    for region in ('Europe', 'East Asia'):
        for seed in range(101, 109):
            for fiscal in ('full', 'quarter'):
                yield region, 'control', 0, 0, seed, fiscal
        for target in (20000, 60000):
            for map_seed in (501, 502, 503):
                for seed in range(101, 109):
                    for fiscal in ('full', 'quarter', 'matched_total'):
                        yield region, 'fill', target, map_seed, seed, fiscal


def paths(job):
    region, family, target, map_seed, seed, fiscal = job
    stem = f'{region.replace(" ", "-")}-{family}-{target}-{map_seed}'
    prior_stem = f'{region.replace(" ", "-")}-{family}-{target:g}-{map_seed}'
    ident = f'{stem}-seed{seed}-{fiscal}'
    source = PRIOR / 'initialization' / 'runs' / f'{prior_stem}-seed{seed}.csv'
    trajectory = source if fiscal == 'full' else OUT / 'runs' / f'{ident}.csv'
    return ident, PRIOR / 'initialization' / 'maps' / f'{prior_stem}.npz', trajectory


def prepare(grid, start, fiscal):
    state = initial_state(grid, start)
    original_receipts = accounts(grid, initial_state(grid))['revenue'][1:].sum()
    possible_receipts = accounts(grid, state)['revenue'][1:].sum()
    scale = {'full': 1., 'quarter': .25}.get(fiscal)
    if fiscal == 'matched_total':
        scale = float(original_receipts / possible_receipts)
    if scale is None or not 0 <= scale <= 1 + 1e-12:
        raise ValueError((fiscal, scale))
    state['authority'][state['owner'] > 0] *= scale
    a = accounts(grid, state)
    if fiscal == 'matched_total':
        np.testing.assert_allclose(a['revenue'][1:].sum(), original_receipts, rtol=1e-12)
    return state, dict(initial_authority_scale=scale,
        original_domain_receipts=float(original_receipts),
        initial_domain_receipts=float(a['revenue'][1:].sum()),
        initial_regional_receipts=float(a['tax_region'][1:].sum()),
        initial_assigned_inside=float(a['regional'][1:].sum()))


def task(job):
    ident, map_path, trajectory = paths(job)
    metadata_path = OUT / 'metadata' / f'{ident}.json'
    if metadata_path.exists() and trajectory.exists():
        return ident, 'cached'
    region, family, target, map_seed, seed, fiscal = job
    grid = load_grid(region)
    start = np.load(map_path)['start']
    state, diagnostics = prepare(grid, start, fiscal)
    if fiscal != 'full':
        rows = []
        while True:
            rows.append(summary(grid, state))
            if state['t'] == 2000:
                break
            step(grid, state, seed)
            if state['t'] % 100 == 0:
                check_state(grid, state)
        pd.DataFrame(rows).to_csv(trajectory.with_suffix('.tmp'), index=False)
        trajectory.with_suffix('.tmp').replace(trajectory)
    else:
        # Reuse the exact prior full-endowment trajectory; no simulation call.
        d = pd.read_csv(trajectory)
        np.testing.assert_allclose(d.iloc[0].revenue, diagnostics['initial_regional_receipts'], rtol=1e-12)
    metadata = dict(region=region, family=family, target=target, map_seed=map_seed, seed=seed,
                    fiscal=fiscal, reused=fiscal == 'full', **diagnostics,
                    trajectory=trajectory.relative_to(REPO).as_posix(),
                    trajectory_sha256=hashlib.sha256(trajectory.read_bytes()).hexdigest(),
                    map=map_path.relative_to(REPO).as_posix(),
                    map_sha256=hashlib.sha256(map_path.read_bytes()).hexdigest())
    metadata_path.write_text(json.dumps(metadata, indent=2) + '\n')
    return ident, 'reused' if fiscal == 'full' else 'simulated'


def summarize():
    rows = []
    for job in designs():
        ident, _, trajectory = paths(job)
        meta = OUT / 'metadata' / f'{ident}.json'
        if not meta.exists():
            raise RuntimeError(f'Missing {ident}')
        row = json.loads(meta.read_text())
        d = pd.read_csv(trajectory)
        assert np.array_equal(d.elapsed, np.arange(0, 2001, 5))
        result = measure(d.elapsed, d.largest_km2, 1e6, 50, .8)
        result.pop('losses')
        row.update(**result, endpoint_largest_km2=float(d.largest_km2.iloc[-1]),
                   endpoint_states=int(d.states.iloc[-1]), endpoint_revenue=float(d.revenue.iloc[-1]),
                   early_revenue_mean=float(d[d.elapsed <= 100].revenue.mean()),
                   mean_largest_km2=float(d.largest_km2.mean()))
        rows.append(row)
    r = pd.DataFrame(rows)
    assert len(r) == 320 and r.reused.sum() == 112
    r.to_csv(OUT / 'outcomes.csv', index=False)
    s = r.groupby(['region', 'family', 'target', 'map_seed', 'fiscal']).agg(n=('seed', 'size'),
            formed=('formed', 'sum'), initial_domain_receipts=('initial_domain_receipts', 'mean'),
            median_endpoint_largest_km2=('endpoint_largest_km2', 'median'),
            mean_early_revenue=('early_revenue_mean', 'mean'))
    s.to_csv(OUT / 'summary.csv')
    pairs = []
    controls = r[r.family == 'control'].set_index(['region', 'seed', 'fiscal'])
    for row in r[r.family == 'fill'].to_dict('records'):
        reference = controls.loc[(row['region'], row['seed'], 'full' if row['fiscal'] == 'matched_total' else row['fiscal'])]
        pairs.append({k: row[k] for k in ('region', 'target', 'map_seed', 'seed', 'fiscal')} |
            dict(delta_initial_domain_receipts=row['initial_domain_receipts']-reference.initial_domain_receipts,
                 delta_endpoint_largest_km2=row['endpoint_largest_km2']-reference.endpoint_largest_km2,
                 delta_mean_largest_km2=row['mean_largest_km2']-reference.mean_largest_km2,
                 delta_formed=int(row['formed'])-int(reference.formed)))
    pd.DataFrame(pairs).to_csv(OUT / 'fill-pairs.csv', index=False)
    print(s.round(2).to_string())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--summarize-only', action='store_true')
    args = parser.parse_args()
    for folder in (OUT, OUT / 'runs', OUT / 'metadata'):
        folder.mkdir(exist_ok=True)
    if not args.summarize_only:
        begin = time.monotonic()
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(task, job) for job in designs()]
            for i, future in enumerate(as_completed(futures), 1):
                ident, status = future.result()
                if i % 16 == 0:
                    print(f'{i}/320 {status}: {ident}; {time.monotonic()-begin:.1f}s', flush=True)
    summarize()


if __name__ == '__main__':
    main()
