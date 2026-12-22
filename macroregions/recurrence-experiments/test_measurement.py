import unittest
from measurement import measure, km_at


class MeasurementTests(unittest.TestCase):
    def test_confirmation_exit_and_censoring(self):
        result = measure(range(0, 55, 5), [0, 11, 11, 11, 9, 7, 11, 11, 11, 7, 7], 10, 10, .8)
        self.assertEqual(result['first_confirmed'], 15)
        self.assertEqual(result['n_losses'], 2)
        self.assertEqual(result['n_returns'], 1)
        self.assertEqual(result['losses'][0]['loss'], 25)
        self.assertEqual(result['losses'][0]['return_onset'], 30)
        self.assertEqual(result['losses'][0]['return_confirmed'], 40)
        self.assertEqual(result['losses'][1]['exposure'], 5)
        self.assertFalse(result['losses'][1]['observed_return'])

    def test_brief_entry_does_not_qualify(self):
        r = measure([0, 5, 10, 15, 20], [0, 11, 11, 9, 0], 10, 25)
        self.assertFalse(r['formed'])
        self.assertEqual(r['n_losses'], 0)

    def test_equal_boundary_stays_consolidated(self):
        r = measure([0, 5, 10, 15], [10, 8, 7, 10], 10, 0, .8)
        self.assertEqual(r['losses'][0]['loss'], 10)
        self.assertEqual(r['losses'][0]['return_confirmed'], 15)

    def test_pending_return_is_censored(self):
        r = measure(range(0, 35, 5), [10, 10, 10, 0, 10, 10, 10], 10, 15)
        self.assertFalse(r['formed'])
        r = measure(range(0, 40, 5), [10, 10, 10, 10, 0, 10, 10, 10], 10, 15)
        self.assertEqual(r['n_returns'], 0)

    def test_product_limit_tied_censor(self):
        events = [dict(exposure=10, observed_return=True), dict(exposure=10, observed_return=False),
                  dict(exposure=20, observed_return=True)]
        self.assertAlmostEqual(km_at(events, 10), 1/3)
        self.assertAlmostEqual(km_at(events, 20), 1)


if __name__ == '__main__':
    unittest.main()
