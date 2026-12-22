"""Saved-state collapse and 2x2 institutional inheritance branches."""
from concurrent.futures import ProcessPoolExecutor, as_completed
import argparse
import json
import numpy as np
import pandas as pd
from engine import ROOT, load_grid, load_state, copy_state, save_state, accounts, summary, step, check_state
from measurement import measure

SOURCE = ROOT / 'initialization' / 'snapshots'
OUT = ROOT / 'collapse'
BRANCHES = ('undisturbed', 'retain_no_network', 'reset_no_network', 'retain_network', 'reset_network')


def spatial_split(grid, state, focal):
    """Four near-equal domain areas by recursive spatial bisection.

    The split follows principal axes, not historical provinces. Disconnected
    holdings can remain under one successor, as permitted by the base model.
    """
    cells = np.flatnonzero(state['owner'] == focal)
    if len(cells) < 8:
        raise ValueError('Insufficient cells to fragment')

    def bisect(indices):
        points = np.column_stack((grid['row'][indices], grid['col'][indices])).astype(float)
        weights = grid['area'][indices]
        center = np.average(points, weights=weights, axis=0)
        centered = points - center
        covariance = (centered * weights[:, None]).T @ centered / weights.sum()
        _, vectors = np.linalg.eigh(covariance)
        projection = centered @ vectors[:, -1]
        order = np.argsort(projection, kind='stable')
        cumulative = np.cumsum(weights[order])
        cut = int(np.argmin(np.abs(cumulative[:-1] - weights.sum() / 2))) + 1
        return indices[order[:cut]], indices[order[cut:]]

    halves = bisect(cells)
    pieces = [piece for half in halves for piece in bisect(half)]
    pieces.sort(key=lambda x: -grid['area'][x].sum())
    owner = state['owner'].copy()
    ids = [focal, state['nextid'], state['nextid'] + 1, state['nextid'] + 2]
    for ident, piece in zip(ids, pieces):
        owner[piece] = ident
    return owner, ids


def durable_identity(records, threshold, duration=50, value='footprint_share'):
    """First confirmation by the same ID; never stitch together rival governments."""
    candidates = {}
    for t, group in records.groupby('relative_year', sort=True):
        eligible = set(group.loc[group[value] >= threshold, 'polity_id'].astype(int))
        candidates = {i: candidates.get(i, int(t)) for i in eligible}
        ready = [i for i in eligible if t - candidates[i] >= duration]
        if ready:
            winner = min(ready, key=lambda i: (candidates[i], i))
            return int(t), int(winner), int(candidates[winner])
    return None, None, None


def prepare(grid, source, focal, branch):
    state = copy_state(source)
    footprint = source['owner'] == focal
    if branch == 'undisturbed':
        return state, footprint, [focal]
    owner, ids = spatial_split(grid, state, focal)
    state['owner'] = owner
    state['nextid'] += 3
    if branch.startswith('reset'):
        state['authority'][footprint] = .25
    check_state(grid, state)
    return state, footprint, ids


def task(job):
    meta_file, branch = job
    meta = json.loads(meta_file.read_text())
    region, seed, focal = meta['region'], meta['seed'], meta['focal']
    stem = f'{region.replace(" ", "-")}-seed{seed}-{branch}'
    destination = OUT / 'runs' / f'{stem}.csv'
    if destination.exists():
        return stem, 'cached'
    grid = load_grid(region)
    source = load_state(meta_file.with_suffix('.npz'))
    state, footprint, successors = prepare(grid, source, focal, branch)
    start_time = state['t']
    initial_area = grid['inside'][footprint].sum()
    initial_domain = grid['area'][footprint].sum()
    split_stats = []
    for ident in successors:
        cells = state['owner'] == ident
        split_stats.append(dict(polity_id=ident, inside_share=grid['inside'][cells & footprint].sum() / initial_area,
                                domain_share=grid['area'][cells & footprint].sum() / initial_domain))
    rows, polities = [], []
    while True:
        a = accounts(grid, state)
        row = summary(grid, state, a)
        elapsed = state['t'] - start_time
        owned_overlap = np.bincount(state['owner'], weights=grid['inside'] * footprint, minlength=state['nextid'])
        overlap = owned_overlap.copy()
        overlap[0] = 0
        holder = int(np.argmax(overlap))
        potential = .18 * np.sum(a['surplus'] * grid['inside'] / grid['area'] * footprint)
        collected = float(np.sum(a['receipts'] * grid['inside'] / grid['area'] * footprint))
        row.update(relative_year=elapsed, footprint_km2=initial_area,
                   largest_footprint_share=float(overlap[holder] / initial_area),
                   footprint_leader_id=holder, focal_footprint_share=float(overlap[focal] / initial_area),
                   successors_footprint_share=float(overlap[successors].sum() / initial_area),
                   footprint_direct_collection=collected,
                   footprint_collection_ratio=collected / potential if potential else np.nan)
        rows.append(row)
        ids = np.flatnonzero(a['regional'][1:] > 0) + 1
        # Every five years: enough information to check same-state duration.
        for i in ids:
            polities.append(dict(relative_year=elapsed, polity_id=int(i),
                                 area_km2=float(a['regional'][i]), footprint_share=float(overlap[i] / initial_area),
                                 direct_revenue=float(a['tax_region'][i])))
        if elapsed == 500:
            break
        step(grid, state, seed, footprint=footprint, successor_ids=successors,
             network=branch in ('retain_network', 'reset_network'))
        check_state(grid, state)
    data = pd.DataFrame(rows)
    pd.DataFrame(polities).to_csv(OUT / 'polities' / f'{stem}.csv', index=False)
    save_state(OUT / 'endstates' / f'{stem}.npz', state)
    (OUT / 'metadata' / f'{stem}.json').write_text(json.dumps({**meta, 'branch': branch,
            'successor_ids': successors, 'footprint_km2': float(initial_area),
            'footprint_domain_km2': float(initial_domain), 'split': split_stats}, indent=2) + '\n')
    data.to_csv(destination.with_suffix('.tmp'), index=False)
    destination.with_suffix('.tmp').replace(destination)
    return stem, 'completed'


def summarize():
    results = []
    for meta_file in sorted((OUT / 'metadata').glob('*.json')):
        meta = json.loads(meta_file.read_text())
        stem = meta_file.stem
        d = pd.read_csv(OUT / 'runs' / f'{stem}.csv')
        p = pd.read_csv(OUT / 'polities' / f'{stem}.csv')
        assert np.array_equal(d.relative_year, np.arange(0, 501, 5))
        confirmation, winner, onset = durable_identity(p, .8)
        large_confirmation, large_winner, _ = durable_identity(p, 1e6, value='area_km2')
        identity = ('original' if winner == meta['focal'] else 'immediate_successor' if winner in meta['successor_ids'] else 'other') if winner is not None else None
        regional = measure(d.relative_year, d.largest_km2, 1e6, 50, .8)
        regional.pop('losses')
        # If recovery is absent, all 500 years remain observed and censored.
        results.append(dict(region=meta['region'], seed=meta['seed'], branch=meta['branch'],
                            snapshot_time=meta['elapsed'], focal_id=meta['focal'],
                            footprint_km2=meta['footprint_km2'],
                            initial_largest_fragment_share=d.largest_footprint_share.iloc[0],
                            footprint_durable=confirmation is not None,
                            collapse_applied=meta['branch'] != 'undisturbed',
                            recovered=(confirmation is not None) if meta['branch'] != 'undisturbed' else np.nan,
                            recovery_confirmed=confirmation,
                            recovery_onset=onset, recovery_polity_id=winner, recovery_identity=identity,
                            recovery_time_at_risk=confirmation if confirmation is not None else 500,
                            million_durable=large_confirmation is not None,
                            million_confirmed=large_confirmation, million_polity_id=large_winner,
                            endpoint_overlap=d.largest_footprint_share.iloc[-1],
                            endpoint_focal_overlap=d.focal_footprint_share.iloc[-1],
                            endpoint_successors_overlap=d.successors_footprint_share.iloc[-1],
                            mean_collection_ratio=d.footprint_collection_ratio.mean(),
                            endpoint_collection_ratio=d.footprint_collection_ratio.iloc[-1],
                            mean_largest_km2=d.largest_km2.mean(),
                            **{f'regional_{k}': v for k, v in regional.items()}))
    r = pd.DataFrame(results)
    r.to_csv(OUT / 'outcomes.csv', index=False)
    summary = r.groupby(['region', 'branch']).agg(n=('seed', 'size'),
            durable_footprints=('footprint_durable', 'sum'),
            recoveries=('recovered', lambda x: x.sum(min_count=1)),
            median_endpoint_overlap=('endpoint_overlap', 'median'),
            mean_collection_ratio=('mean_collection_ratio', 'mean'),
            million_durable=('million_durable', 'sum'))
    summary.to_csv(OUT / 'summary.csv')
    print(summary.round(3).to_string())
    pairs = []
    for (region, seed), g in r.groupby(['region', 'seed']):
        g = g.set_index('branch')
        for control, treatment, comparison in [('undisturbed', 'retain_no_network', 'fragmentation'),
            ('retain_no_network', 'reset_no_network', 'reset_without_network'),
            ('retain_network', 'reset_network', 'reset_with_network'),
            ('retain_no_network', 'retain_network', 'network_with_retention'),
            ('reset_no_network', 'reset_network', 'network_with_reset')]:
            if control not in g.index or treatment not in g.index:
                continue
            a, b = g.loc[control], g.loc[treatment]
            pairs.append(dict(region=region, seed=seed, comparison=comparison,
                delta_footprint_durable=int(b.footprint_durable) - int(a.footprint_durable),
                delta_endpoint_overlap=b.endpoint_overlap - a.endpoint_overlap,
                delta_collection_ratio=b.mean_collection_ratio - a.mean_collection_ratio,
                delta_restricted_wait=b.recovery_time_at_risk - a.recovery_time_at_risk))
    pd.DataFrame(pairs).to_csv(OUT / 'paired.csv', index=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--summarize-only', action='store_true')
    args = parser.parse_args()
    for path in (OUT, OUT / 'runs', OUT / 'polities', OUT / 'endstates', OUT / 'metadata'):
        path.mkdir(exist_ok=True)
    if not args.summarize_only:
        jobs = [(p, branch) for p in sorted(SOURCE.glob('*.json')) for branch in BRANCHES]
        if not jobs:
            raise RuntimeError('No qualifying snapshots; report qualification failure before proceeding')
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(task, job) for job in jobs]
            for i, future in enumerate(as_completed(futures), 1):
                stem, status = future.result()
                print(f'{i}/{len(jobs)} {status}: {stem}', flush=True)
    summarize()


if __name__ == '__main__':
    main()
