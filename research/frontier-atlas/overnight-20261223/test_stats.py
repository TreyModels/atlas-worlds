import unittest
from stats_helpers import mcse,sign_flip,holm


class StatsTests(unittest.TestCase):
    def test_mcse(self):
        self.assertAlmostEqual(mcse([1,2,3]),(1/3)**.5)
        self.assertIsNone(mcse([1]))

    def test_sign_flip(self):
        self.assertEqual(sign_flip([1,1,1]),.25)
        self.assertEqual(sign_flip([0,0]),1.)

    def test_holm(self):
        self.assertEqual(holm([.01,.04,.03]),[.03,.06,.06])


if __name__=='__main__': unittest.main()
