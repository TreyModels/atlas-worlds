import unittest
import numpy as np
from coverage import load_grid, prepare, PRIOR


class CoverageTests(unittest.TestCase):
    def test_match_and_quarter_receipts_without_changing_map_or_people(self):
        for region in ('Europe', 'East Asia'):
            g = load_grid(region)
            start = np.load(PRIOR / 'initialization' / 'maps' / f'{region.replace(" ", "-")}-fill-20000-501.npz')['start']
            full, f = prepare(g, start, 'full')
            quarter, q = prepare(g, start, 'quarter')
            matched, m = prepare(g, start, 'matched_total')
            self.assertAlmostEqual(q['initial_domain_receipts'] / f['initial_domain_receipts'], .25)
            self.assertAlmostEqual(m['initial_domain_receipts'] / m['original_domain_receipts'], 1.)
            np.testing.assert_array_equal(full['owner'], matched['owner'])
            np.testing.assert_array_equal(full['people'], quarter['people'])
            self.assertTrue((matched['authority'][matched['owner'] == 0] == 0).all())


if __name__ == '__main__':
    unittest.main()
