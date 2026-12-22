"""Finite 2x2x2x2 matched-collapse experiment on the eight saved states."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import argparse
import itertools
import json
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
PRIOR = REPO / 'macroregions' / 'recurrence-experiments'
sys.path.insert(0, str(PRIOR))
from engine import load_grid, load_state, save_state, accounts, summary, check_state
from collapse import prepare, durable_identity
from initialization import partition
from interventions import step

OUT = ROOT / 'collapse-components'


def jobs():
    for source in sorted((PRIOR / 'initialization' / 'snapshots').glob('*.json')):
        for capacity, coordinated, fast, preserve in itertools.product(('retain', 'reset'), (False, True), (False, True), (False, True)):
            yield source, capacity, coordinated, fast, preserve


def stem(job):
    source, capacity, coordinated, fast, preserve = job
    return f'{source.stem}-{capacity}-c{int(coordinated)}-f{int(fast)}-p{int(preserve)}'


def task(job):
    name = stem(job)
    destination = OUT / 'runs' / f'{name}.csv'
    if destination.exists():
        return name, 'cached'
    source, capacity, coordinated, fast, preserve = job
    metadata = json.loads(source.read_text())
    region, seed, focal = (metadata[k] for k in ('region', 'seed', 'focal'))
    grid = load_grid(region)
    old_state = load_state(source.with_suffix('.npz'))
    state, footprint, successors = prepare(grid, old_state, focal, f'{capacity}_no_network')
    districts = partition(grid, footprint, 60000, 501)
    start = state['t']
    inside_area = float(grid['inside'][footprint].sum())
    rows, polities, transfers = [], [], []
    while True:
        a = accounts(grid, state)
        year = state['t'] - start
        overlap = np.bincount(state['owner'], weights=grid['inside'] * footprint, minlength=state['nextid'])
        overlap[0] = 0
        row = summary(grid, state, a)
        potential = .18 * float(np.sum(a['surplus'] * grid['inside'] / grid['area'] * footprint))
        collected = float(np.sum(a['receipts'] * grid['inside'] / grid['area'] * footprint))
        row.update(relative_year=year, largest_footprint_share=float(overlap.max() / inside_area),
                   footprint_collection_ratio=collected / potential if potential else np.nan,
                   footprint_direct_collection=collected,
                   focal_footprint_share=float(overlap[focal] / inside_area),
                   successors_footprint_share=float(overlap[successors].sum() / inside_area))
        rows.append(row)
        for i in np.flatnonzero(a['regional'][1:] > 0) + 1:
            polities.append(dict(relative_year=year, polity_id=int(i), area_km2=float(a['regional'][i]),
                                 footprint_share=float(overlap[i] / inside_area)))
        if year == 500:
            break
        audit = {}
        step(grid, state, seed, footprint=footprint, successor_ids=successors,
             coordinated=coordinated, districts=districts, fast_recovery=fast,
             preserve_authority=preserve, audit=audit)
        for transfer in audit.pop('bidder_rows'):
            transfers.append(dict(relative_year=year, **transfer))
        row.update(audit)
        check_state(grid, state)
    pd.DataFrame(polities).to_csv(OUT / 'polities' / f'{name}.csv', index=False)
    pd.DataFrame(transfers, columns=['relative_year', 'bidder', 'ordinary_area', 'expected_area', 'realized_area']).to_csv(OUT / 'transfers' / f'{name}.csv', index=False)
    save_state(OUT / 'endstates' / f'{name}.npz', state)
    metadata.update(capacity=capacity, coordinated=coordinated, fast_recovery=fast,
                    preserve_authority=preserve, successor_ids=successors,
                    footprint_km2=inside_area, district_target=60000, district_seed=501,
                    districts=int(districts.max()))
    (OUT / 'metadata' / f'{name}.json').write_text(json.dumps(metadata, indent=2) + '\n')
    pd.DataFrame(rows).to_csv(destination.with_suffix('.tmp'), index=False)
    destination.with_suffix('.tmp').replace(destination)
    return name, 'completed'


def summarize():
    results = []
    for job in jobs():
        name = stem(job)
        meta = json.loads((OUT / 'metadata' / f'{name}.json').read_text())
        d = pd.read_csv(OUT / 'runs' / f'{name}.csv')
        p = pd.read_csv(OUT / 'polities' / f'{name}.csv')
        confirm, winner, onset = durable_identity(p, .8)
        million, million_winner, _ = durable_identity(p, 1e6, value='area_km2')
        record = dict(seed=meta['seed'], region=meta['region'], capacity=meta['capacity'],
            coordinated=meta['coordinated'], fast_recovery=meta['fast_recovery'],
            preserve_authority=meta['preserve_authority'], recovered=confirm is not None,
            recovery_confirmed=confirm, recovery_onset=onset, winner=winner,
            recovery_identity=('original' if winner == meta['focal'] else 'immediate_successor' if winner in meta['successor_ids'] else 'other') if winner is not None else None,
            observed_wait=confirm if confirm is not None else 500,
            endpoint_overlap=float(d.largest_footprint_share.iloc[-1]),
            endpoint_focal_overlap=float(d.focal_footprint_share.iloc[-1]),
            early_collection=float(d[d.relative_year <= 100].footprint_collection_ratio.mean()),
            full_collection=float(d.footprint_collection_ratio.mean()),
            million_durable=million is not None,
            ordinary_gross_area=float(d.ordinary_gross_area.sum()),
            expected_transfer_area=float(d.coordinated_expected_area.sum()),
            realized_transfer_area=float(d.coordinated_realized_area.sum()))
        results.append(record)
    r = pd.DataFrame(results)
    assert len(r) == 128
    r.to_csv(OUT / 'outcomes.csv', index=False)
    factors = ['capacity', 'coordinated', 'fast_recovery', 'preserve_authority']
    s = r.groupby(factors).agg(n=('seed', 'size'), recovered=('recovered', 'sum'),
        median_endpoint_overlap=('endpoint_overlap', 'median'),
        mean_early_collection=('early_collection', 'mean'), mean_full_collection=('full_collection', 'mean'),
        million_durable=('million_durable', 'sum'))
    s.to_csv(OUT / 'summary.csv')
    pairs = []
    for factor in factors:
        others = [f for f in factors if f != factor]
        for key, group in r.groupby(['seed', *others]):
            g = group.set_index(factor)
            lower, upper = ('retain', 'reset') if factor == 'capacity' else (False, True)
            a, b = g.loc[lower], g.loc[upper]
            pairs.append(dict(factor=factor, seed=key[0], **dict(zip(others, key[1:])),
                delta_recovered=int(b.recovered)-int(a.recovered),
                delta_endpoint_overlap=b.endpoint_overlap-a.endpoint_overlap,
                delta_early_collection=b.early_collection-a.early_collection,
                delta_full_collection=b.full_collection-a.full_collection,
                delta_observed_wait=b.observed_wait-a.observed_wait))
    pd.DataFrame(pairs).to_csv(OUT / 'paired.csv', index=False)
    print(s.round(4).to_string())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--summarize-only', action='store_true')
    args = parser.parse_args()
    for folder in (OUT, OUT / 'runs', OUT / 'polities', OUT / 'transfers', OUT / 'metadata', OUT / 'endstates'):
        folder.mkdir(exist_ok=True)
    if not args.summarize_only:
        work = list(jobs())
        assert len(work) == 128
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(task, job) for job in work]
            for i, future in enumerate(as_completed(futures), 1):
                name, status = future.result()
                if i % 8 == 0:
                    print(f'{i}/128 {status}: {name}', flush=True)
    summarize()


if __name__ == '__main__':
    main()
