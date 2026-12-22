import sys
import unittest
from pathlib import Path
import json
import numpy as np

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parents[2] / 'macroregions' / 'recurrence-experiments'
sys.path.insert(0, str(PRIOR))
from engine import load_grid, initial_state, copy_state, load_state, step as base_step, accounts
from collapse import prepare
from interventions import step
from coordination import coordinate_transfers


class InterventionTests(unittest.TestCase):
    def test_default_transition_is_unchanged(self):
        for region in ('Europe', 'East Asia'):
            grid = load_grid(region)
            a = initial_state(grid)
            b = copy_state(a)
            for _ in range(30):
                base_step(grid, a, 101)
                step(grid, b, 101)
            for key in a:
                np.testing.assert_array_equal(a[key], b[key], err_msg=f'{region} {key}')

    def test_combined_inheritance_matches_old_network(self):
        source = PRIOR / 'initialization' / 'snapshots' / 'East-Asia-seed101.json'
        meta = json.loads(source.read_text())
        grid = load_grid(meta['region'])
        for capacity in ('retain', 'reset'):
            a, footprint, ids = prepare(grid, load_state(source.with_suffix('.npz')), meta['focal'], f'{capacity}_no_network')
            b = copy_state(a)
            for _ in range(30):
                base_step(grid, a, meta['seed'], footprint=footprint, successor_ids=ids, network=True)
                step(grid, b, meta['seed'], footprint=footprint, successor_ids=ids,
                     fast_recovery=True, preserve_authority=True)
            for key in a:
                np.testing.assert_array_equal(a[key], b[key], err_msg=f'{capacity} {key}')

    def test_coordinated_transfer_matches_volume_and_bidder_moments(self):
        owner = np.array([1, 1, 1, 1, 4])
        ordinary = np.array([2, 1, 3, 1, 5])
        area = np.array([1., 2., 3., 4., 10.])
        districts = np.array([1, 1, 1, 1, 0])
        rng = np.random.default_rng(329)
        gross, two, three = [], [], []
        for _ in range(6000):
            result, audit = coordinate_transfers(owner, ordinary, area, districts, rng)
            self.assertEqual(result[-1], 5)
            self.assertEqual(len(np.unique(result[:4])), 1)
            self.assertAlmostEqual(audit['coordinated_expected_area'], 4.)
            gross.append(audit['coordinated_realized_area'])
            two.append(area[:4][result[:4] == 2].sum())
            three.append(area[:4][result[:4] == 3].sum())
        self.assertAlmostEqual(np.mean(gross), 4., delta=.25)
        self.assertAlmostEqual(np.mean(two), 1., delta=.2)
        self.assertAlmostEqual(np.mean(three), 3., delta=.25)

    def test_no_contacts_cannot_create_a_collective_transfer(self):
        owner = np.array([1, 1, 2, 2])
        result, audit = coordinate_transfers(owner, owner.copy(), np.ones(4), np.ones(4, int), np.random.default_rng(1))
        np.testing.assert_array_equal(result, owner)
        self.assertEqual(audit['coordinated_realized_area'], 0.)


if __name__ == '__main__':
    unittest.main()
