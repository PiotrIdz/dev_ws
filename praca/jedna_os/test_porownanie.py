import unittest

import numpy as np

from kontrola import model, rows
from porownanie import gazebo, measure


class TestOneAxis(unittest.TestCase):
    def setUp(self):
        self.t = np.arange(-60, 260)/100
        self.x = np.clip(self.t/1.5, 0, 1)

    def test_linear(self):
        m = measure(self.t, self.x, 1.5)
        self.assertAlmostEqual(m['t10_90_s'], 1.2)
        self.assertAlmostEqual(m['D200_proc'], 0)
        self.assertAlmostEqual(m['D300_proc'], 100/15)
        self.assertAlmostEqual(m['nadwyzka300_pp'], 0)

    def test_reversed_axis_and_delayed_start(self):
        m = measure(self.t+.08, 230-100*self.x, 1.5)
        self.assertAlmostEqual(m['t50_s'], .83)
        self.assertAlmostEqual(m['D300_jedn'], 100/15)
        self.assertAlmostEqual(m['zakres'], -100)

    def test_sampling_at_thirty_hz(self):
        t = (np.arange(-20,80)+.25)/30
        for duration in (.75, 1.5):
            m = measure(t, np.clip(t/duration, 0, 1), duration)
            self.assertGreater(m['D200_proc'], 0)
            for suffix in ('', '_wczesniej', '_pozniej'):
                self.assertAlmostEqual(m[f'nadwyzka200{suffix}_pp'], 0)

    def test_incomplete_or_invalid(self):
        for t, x in [(self.t, self.x*0), (self.t, np.full_like(self.x,np.nan)),
                     (self.t[::10], self.x[::10]), (self.t[70:], self.x[70:]),
                     (self.t[:-40], self.x[:-40]), (self.t[::-1], self.x[::-1])]:
            with self.assertRaises(ValueError):
                measure(t,x,1.5)

    def test_step_response(self):
        ref = np.ones(21)
        np.testing.assert_allclose(model(ref, 0), 1 - .9**np.arange(21))

    def test_replay(self):
        original = list(gazebo())
        verified = list(rows())
        self.assertEqual(len(verified), 6)
        for a, b in zip(original, verified):
            for key in ('seria', 'proba', 'T_s'):
                self.assertEqual(a[key], b[key])
            self.assertAlmostEqual(a['D200_proc'], b['D200_proc'], places=6)
            self.assertLess(abs(b['D200_proc']-b['model_D200_proc']), .015)
            self.assertLess(b['rms_urad'], 14)
            for hz in (30, 60):
                self.assertLess(b[f'min_{hz}Hz_pp'], b[f'maks_{hz}Hz_pp'])

    def test_archived_yaw(self):
        rows = list(gazebo())
        self.assertEqual(len(rows), 6)
        for row in rows:
            self.assertAlmostEqual(row['zakres'], .1, places=5)
            self.assertLess(abs(row['t10_90_s']-.8*row['T_s']), .01)
            self.assertLess(row['D200_proc'], row['D300_proc'])


if __name__ == '__main__':
    unittest.main()
