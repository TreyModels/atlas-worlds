"""Cross-file checks of saved experiments, including all restart controls."""
import json
import numpy as np
import pandas as pd
from engine import ROOT, load_grid, load_state, check_state
from initialization import jobs, config_name
from collapse import BRANCHES


def main():
    for job in jobs():
        region, family, level, map_seed, seed = job
        name = config_name(region, family, level, map_seed)
        d = pd.read_csv(ROOT / 'initialization' / 'runs' / f'{name}-seed{seed}.csv')
        assert np.array_equal(d.elapsed, np.arange(0, 2001, 5))
        grid = load_grid(region)
        np.testing.assert_allclose(d.assigned_km2 + d.unassigned_km2, grid['inside'].sum(), rtol=1e-12)
        assert (d.largest_km2 <= d.assigned_km2 + 1e-7).all()
        assert (d.revenue >= 0).all()
    count = 0
    for file in sorted((ROOT / 'initialization' / 'snapshots').glob('*.json')):
        meta = json.loads(file.read_text())
        region, seed, t = meta['region'], meta['seed'], meta['elapsed']
        grid = load_grid(region)
        snapshot = load_state(file.with_suffix('.npz'))
        check_state(grid, snapshot)
        assert t <= 1500
        assert grid['inside'][snapshot['owner'] == meta['focal']].sum() >= 1e6
        baseline = pd.read_csv(ROOT / 'initialization' / 'runs' / f'{region.replace(" ", "-")}-control-0-0-seed{seed}.csv')
        for branch in BRANCHES:
            stem = f'{region.replace(" ", "-")}-seed{seed}-{branch}'
            d = pd.read_csv(ROOT / 'collapse' / 'runs' / f'{stem}.csv')
            assert np.array_equal(d.relative_year, np.arange(0, 501, 5))
            assert d.elapsed.iloc[0] == t and d.elapsed.iloc[-1] == t + 500
            assert d.largest_footprint_share.between(0, 1 + 1e-12).all()
            assert d.footprint_collection_ratio.between(0, 1 + 1e-12).all()
            check_state(grid, load_state(ROOT / 'collapse' / 'endstates' / f'{stem}.npz'))
            if branch == 'undisturbed':
                ref = baseline[(baseline.elapsed >= t) & (baseline.elapsed <= t + 500)].reset_index(drop=True)
                for col in baseline.columns:
                    np.testing.assert_allclose(ref[col], d[col], rtol=1e-12, atol=1e-8)
            else:
                assert d.largest_footprint_share.iloc[0] < .8
        count += 1
    assert count == 8
    print('Validated 304 initialization trajectories, 40 branch trajectories and endstates, and eight exact saved-state control replays.')


if __name__ == '__main__':
    main()
