import unittest
import numpy as np
import pandas as pd
from engine import load_grid, initial_state, copy_state, step, accounts
from collapse import spatial_split, prepare, durable_identity


class CollapseTests(unittest.TestCase):
    def setUp(self):
        self.grid = load_grid('East Asia')
        self.state = initial_state(self.grid)
        counts = np.bincount(self.state['owner'], weights=self.grid['area'])
        self.focal = int(np.argmax(counts[1:]) + 1)

    def test_partition_conserves_land_and_limits_split_imbalance(self):
        new, ids = spatial_split(self.grid, self.state, self.focal)
        old = self.state['owner']
        np.testing.assert_array_equal(new[old != self.focal], old[old != self.focal])
        original = self.grid['area'][old == self.focal].sum()
        shares = np.array([self.grid['area'][new == i].sum() / original for i in ids])
        self.assertAlmostEqual(shares.sum(), 1.)
        self.assertTrue(((shares > .23) & (shares < .27)).all())

    def test_reset_and_retained_branches_share_identical_split(self):
        retained, footprint, ids = prepare(self.grid, self.state, self.focal, 'retain_no_network')
        reset, other, other_ids = prepare(self.grid, self.state, self.focal, 'reset_network')
        np.testing.assert_array_equal(retained['owner'], reset['owner'])
        np.testing.assert_array_equal(footprint, other)
        self.assertEqual(ids, other_ids)
        self.assertTrue((reset['authority'][footprint] == .25).all())
        np.testing.assert_array_equal(retained['authority'], self.state['authority'])

    def test_durability_does_not_stitch_rivals(self):
        rows = []
        for t in range(0, 101, 5):
            rows.append(dict(relative_year=t, polity_id=1 if t < 40 else 2 if t < 80 else 3,
                             footprint_share=.9))
        self.assertIsNone(durable_identity(pd.DataFrame(rows), .8)[0])
        rows.extend(dict(relative_year=t, polity_id=4, footprint_share=.9) for t in range(0, 51, 5))
        self.assertEqual(durable_identity(pd.DataFrame(rows), .8), (50, 4, 0))

    def test_network_only_affects_declared_footprint_and_successors(self):
        a, footprint, ids = prepare(self.grid, self.state, self.focal, 'reset_no_network')
        b = copy_state(a)
        step(self.grid, a, 103)
        step(self.grid, b, 103, footprint=footprint, successor_ids=ids, network=True)
        # Identical ownership and people at the first transition: no conquest bonus.
        np.testing.assert_array_equal(a['owner'], b['owner'])
        np.testing.assert_array_equal(a['people'], b['people'])
        eligible = footprint & np.isin(b['owner'], ids)
        np.testing.assert_array_equal(a['authority'][~eligible], b['authority'][~eligible])
        self.assertTrue((b['authority'][eligible] >= a['authority'][eligible]).all())
        self.assertTrue((b['authority'][eligible] > a['authority'][eligible]).any())


if __name__ == '__main__':
    unittest.main()
