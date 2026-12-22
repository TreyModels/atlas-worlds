"""Re-express saved histories against a documented Roman territorial reference.

No simulation. Rome's archived 117 CE footprint *inside the European reporting
window* is the denominator, not the whole Roman Empire and not a power index.
"""
from pathlib import Path
import hashlib
import itertools
import json
import sys
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / 'macroregions' / 'recurrence-experiments'))
from measurement import measure

REFERENCE = 2588186.2046526754
FRACTIONS = (.6, .7, .8, 1., 2.)
OUT = HERE / 'recalculated'


def inputs():
    for region, arm in itertools.product(('Europe', 'East Asia'), ('baseline', 'local')):
        path = REPO / 'macroregions' / 'economy' / 'communities' / f'regional-{region}-{arm}.csv'
        d = pd.read_csv(path)
        for seed, g in d.groupby('seed'):
            yield dict(suite='checkpoint', region=region, arm=arm, map_seed=0, seed=int(seed)), g, path
    # The continuation has a separate eight-seed denominator for every map.
    folder = REPO / 'macroregions' / 'recurrence-experiments' / 'initialization'
    for row in pd.read_csv(folder / 'endpoints.csv').to_dict('records'):
        region, family, level, map_seed, seed = (row[k] for k in ('region', 'family', 'level', 'map_seed', 'seed'))
        name = f'{region.replace(" ", "-")}-{family}-{level:g}-{int(map_seed)}-seed{int(seed)}.csv'
        path = folder / 'runs' / name
        yield dict(suite='initialization', region=region, arm=f'{family}-{level:g}',
                   map_seed=int(map_seed), seed=int(seed)), pd.read_csv(path), path


def label_spells():
    """Same-label duration at the saved 25-year cadence, with no gap imputation."""
    records = []
    for region, arm in itertools.product(('Europe', 'East Asia'), ('baseline', 'local')):
        folder = REPO / 'macroregions' / 'economy' / 'communities'
        d = pd.read_csv(folder / f'polities-{region}-{arm}.csv')
        assert not d.duplicated(['seed', 'elapsed', 'polity']).any()
        regional = pd.read_csv(folder / f'regional-{region}-{arm}.csv')
        for seed, g in d.groupby('seed'):
            wide = g.pivot(index='elapsed', columns='polity', values='area_km2').fillna(0).sort_index()
            assert np.array_equal(wide.index, np.arange(0, 2001, 25))
            old = regional[(regional.seed == seed) & (regional.elapsed % 25 == 0)].sort_values('elapsed')
            np.testing.assert_allclose(wide.max(axis=1), old.largest_km2, rtol=1e-12, atol=1e-7)
            for fraction in FRACTIONS:
                threshold = REFERENCE * fraction
                longest = 0
                spell_count = 0
                qualifying = set()
                for label in wide:
                    high = wide[label].to_numpy() >= threshold
                    begin = None
                    for i, flag in enumerate(high):
                        if flag and begin is None:
                            begin = i
                        if begin is not None and (not flag or i == len(high) - 1):
                            end = i if flag else i - 1
                            duration = (end - begin) * 25
                            longest = max(longest, duration)
                            if duration >= 50:
                                spell_count += 1
                                qualifying.add(label)
                            begin = None
                records.append(dict(region=region, arm=arm, seed=int(seed), rome_fraction=fraction,
                    threshold_km2=threshold, observed_same_label_50yr=bool(qualifying),
                    qualifying_labels=len(qualifying), observed_50yr_spells=spell_count,
                    longest_sampled_span=longest, cadence_years=25))
    pd.DataFrame(records).to_csv(OUT / 'same-label-spells.csv', index=False)


def main():
    OUT.mkdir(exist_ok=True)
    runs, events, hashes = [], [], {}
    count = 0
    for key, g, path in inputs():
        g = g.sort_values('elapsed')
        assert np.array_equal(g.elapsed, np.arange(0, 2001, 5))
        assert len(g) == 401
        count += 1
        relative = path.relative_to(REPO).as_posix()
        if relative not in hashes:
            hashes[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
        for fraction, duration, exit_ratio in itertools.product(FRACTIONS, (0, 25, 50), (1., .8)):
            threshold = REFERENCE * fraction
            result = measure(g.elapsed, g.largest_km2, threshold, duration, exit_ratio)
            losses = result.pop('losses')
            params = {**key, 'rome_fraction': fraction, 'threshold_km2': threshold,
                      'duration': duration, 'exit_ratio': exit_ratio}
            runs.append({**params, **result,
                         'raw_scale_years': int((g.largest_km2.iloc[:-1] >= threshold).sum()) * 5,
                         'max_rome_fraction': float(g.largest_km2.max() / REFERENCE),
                         'endpoint_rome_fraction': float(g.largest_km2.iloc[-1] / REFERENCE)})
            events.extend({**params, 'event': i + 1, **event} for i, event in enumerate(losses))
    assert count == 400
    d = pd.DataFrame(runs)
    d.to_csv(OUT / 'runs.csv', index=False)
    pd.DataFrame(events).to_csv(OUT / 'losses.csv', index=False)
    keys = ['suite', 'region', 'arm', 'map_seed', 'rome_fraction', 'threshold_km2', 'duration', 'exit_ratio']
    s = d.groupby(keys).agg(n=('seed', 'size'), formed=('formed', 'sum'),
        runs_with_loss=('n_losses', lambda x: int((x > 0).sum())),
        runs_with_return=('n_returns', lambda x: int((x > 0).sum())),
        loss_events=('n_losses', 'sum'), return_events=('n_returns', 'sum'),
        median_raw_scale_years=('raw_scale_years', 'median'),
        median_endpoint_rome_fraction=('endpoint_rome_fraction', 'median')).reset_index()
    s.to_csv(OUT / 'summary.csv', index=False)
    (OUT / 'reference.json').write_text(json.dumps(dict(reference_name='rome_europe_window_117_CE',
        reference_km2=REFERENCE, source='macroregions/economy/allegiance/summarize.py',
        historical_source='Cliopatria v0.0.1; geometric area clipped to European reporting land',
        interpretation='In-window territorial scale only; neither whole-empire equivalence nor hegemony',
        fractions=list(FRACTIONS), temporal_cadence_years=5,
        raw_scale_years='Sample-and-hold five-year intervals; exclude final endpoint from elapsed-year count',
        histories=count, new_simulations=0, input_sha256=hashes), indent=2) + '\n')
    label_spells()
    print(s.query('suite == "checkpoint" and arm == "local" and duration == 50 and exit_ratio == .8')[
        ['region', 'rome_fraction', 'threshold_km2', 'n', 'formed', 'runs_with_loss', 'runs_with_return']].to_string(index=False))


if __name__ == '__main__':
    main()
