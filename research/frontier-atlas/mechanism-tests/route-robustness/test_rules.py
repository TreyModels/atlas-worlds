import csv, unittest
import numpy as np
from run import setup, capture_initial, calibrate, probability, load_model, REPO


class Rules(unittest.TestCase):
    def test_calibration_and_probability_bounds(self):
        config = setup('china', list(range(109, 117)), years=2)
        captured = capture_initial(config, 'concentrated')
        old, margin, access, loss, debt, eligible = captured
        for rule in ('margin_only', 'logistic'):
            value = calibrate(rule, captured)
            p = probability(rule, value, margin, access, loss, debt)
            np.testing.assert_allclose(p[eligible].sum(), old[eligible].sum(), rtol=1e-12)
            self.assertTrue(((p >= 0) & (p <= 1)).all())
            self.assertTrue((probability(rule, value+.1, margin, access, loss, debt) >= p).all())

    def test_default_hook_preserves_engine(self):
        config = setup('europe', [109], years=5)
        model, geo, world, initial, regional, components, spatial, _ = config
        direct, checkpoints, events = model.simulate(geo, regional, components, initial, world, 1, 1, 1, spatial('distributed', False))
        hooked, points, changes = load_model(lambda t, old, *args: old).simulate(geo, regional, components, initial, world, 1, 1, 1, spatial('distributed', False))
        for key in direct:
            np.testing.assert_array_equal(direct[key], hooked[key])
        self.assertEqual(checkpoints, points)
        self.assertEqual(events, changes)

    def test_archived_selected_seed_replay(self):
        # One complete history is a validation gate, not the 192-history batch.
        config = setup('china', [1007], years=2000)
        model, geo, world, initial, regional, components, spatial, _ = config
        result, _, _ = load_model(lambda t, old, *args: old).simulate(geo, regional, components, initial, world, 1, 1, 1, spatial('concentrated', False))
        with (REPO/'route-experiment/attempts-and-wins/china-1007.csv').open() as f:
            expected = next(r for r in csv.DictReader(f) if r['profile']=='concentrated' and r['attempt']==r['win']==r['other']=='0' and r['seed']=='1007')
        for key, values in result.items():
            self.assertEqual(str(values[0]), expected[key], key)


if __name__ == '__main__':
    unittest.main()
