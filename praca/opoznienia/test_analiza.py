import unittest
import numpy as np
from analiza import confirm, optical_error


class TestAnaliza(unittest.TestCase):
    def test_exact_limit(self):
        t = np.arange(55)/30
        self.assertEqual(confirm(t, np.full(t.size, 4.)), 0.)
        self.assertTrue(np.isnan(confirm(t[:-1], np.zeros(t.size-1))))

    def test_missing_and_outside(self):
        t = np.arange(80)/30
        for bad in (4.01, np.nan):
            e = np.zeros(t.size)
            e[20] = bad
            self.assertAlmostEqual(confirm(t, e), .7)

    def test_gap(self):
        t = np.delete(np.arange(80)/30, [14, 15])
        self.assertAlmostEqual(confirm(t, np.zeros(len(t))), 16/30)
        self.assertEqual(confirm(t, np.zeros(len(t)), .1), 0)

    def test_known_pose(self):
        expected = 1000*np.arctan2(np.hypot(.05,.70),4.86)
        self.assertAlmostEqual(optical_error(0.,0.),expected)


if __name__ == '__main__':
    unittest.main()
