import tempfile
from pathlib import Path
import unittest
import numpy as np
import pandas as pd
from engine import load_grid, simulate, copy_state, step, summary, save_state, load_state

ROOT = Path(__file__).resolve().parent


class EngineTests(unittest.TestCase):
    def test_exact_replay_of_published_histories(self):
        for region in ('Europe', 'East Asia'):
            grid = load_grid(region)
            rows, _, _ = simulate(grid, 1)
            old = pd.read_csv(ROOT.parent / 'economy' / 'communities' / f'regional-{region}-local.csv')
            old = old[old.seed == 1].set_index('elapsed')
            new = pd.DataFrame(rows).set_index('elapsed')
            for col in new.columns.drop('largest_id'):
                np.testing.assert_allclose(new[col], old[col], rtol=1e-12, atol=1e-8, err_msg=f'{region}: {col}')

    def test_restart_matches_continuation(self):
        grid = load_grid('Europe')
        _, _, middle = simulate(grid, 103, end=100)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'snapshot.npz'
            save_state(path, middle)
            resumed = load_state(path)
        for _ in range(20):
            step(grid, resumed, 103)
        summary(grid, resumed)  # expire agreements at the final observation, as simulate does
        _, _, continuous = simulate(grid, 103, end=200)
        for key in continuous:
            np.testing.assert_array_equal(resumed[key], continuous[key], err_msg=key)


if __name__ == '__main__':
    unittest.main()
