"""Validate derived results and source linkage without rerunning a simulation."""
import ast
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from recalculate import HERE, REPO, REFERENCE, FRACTIONS


def main():
    node = ast.parse((REPO / 'macroregions/economy/allegiance/summarize.py').read_text())
    target = next(ast.literal_eval(n.value) for n in node.body if isinstance(n, ast.Assign)
                  and any(isinstance(t, ast.Name) and t.id == 'targets' for t in n.targets))
    assert REFERENCE == target['Europe']
    r = pd.read_csv(HERE / 'recalculated/runs.csv')
    assert len(r) == 12000
    key = ['suite', 'region', 'arm', 'map_seed', 'seed']
    assert len(r[key].drop_duplicates()) == 400
    assert not r.duplicated(key + ['rome_fraction', 'duration', 'exit_ratio']).any()
    np.testing.assert_allclose(r.threshold_km2, r.rome_fraction * REFERENCE)
    assert r.raw_scale_years.between(0, 2000).all()
    assert (r.n_returns <= r.n_losses).all()
    for _, g in r.groupby(key + ['duration', 'exit_ratio']):
        g = g.sort_values('rome_fraction')
        assert (g.formed.astype(int).diff().dropna() <= 0).all()
        assert (g.raw_scale_years.diff().dropna() <= 0).all()
    for _, g in r.groupby(key + ['rome_fraction', 'exit_ratio']):
        g = g.sort_values('duration')
        assert (g.formed.astype(int).diff().dropna() <= 0).all()
    s = pd.read_csv(HERE / 'recalculated/summary.csv')
    assert (s[s.suite == 'checkpoint'].n == 24).all()
    assert (s[s.suite == 'initialization'].n == 8).all()
    group = ['suite', 'region', 'arm', 'map_seed', 'rome_fraction', 'duration', 'exit_ratio']
    expected = r.groupby(group).formed.sum().sort_index()
    actual = s.set_index(group).formed.sort_index()
    pd.testing.assert_series_equal(expected, actual)
    ledger = pd.read_csv(HERE / 'recalculated/same-label-spells.csv')
    assert len(ledger) == 480
    events = pd.read_csv(HERE / 'chronology.csv', keep_default_na=False)
    sources = pd.read_csv(HERE / 'chronology-sources.csv', keep_default_na=False)
    assert len(events) == 39 and events.case.nunique() == 4 and len(sources) == 34
    assert (events.date_start <= events.date_end).all()
    assert set(x for ids in events.source_ids for x in ids.split(';')) <= set(sources.source_id)
    metadata = json.loads((HERE / 'recalculated/reference.json').read_text())
    for file, digest in metadata['input_sha256'].items():
        assert hashlib.sha256((REPO / file).read_bytes()).hexdigest() == digest
    print('Validated 39 events, 34 sources, 400 saved histories, 12000 metric records and480 same-label records.')


if __name__ == '__main__':
    main()
