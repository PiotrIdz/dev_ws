import unittest
import numpy as np
from ocena import angle, schedule, summarize


class Checks(unittest.TestCase):
    def test_axes(self):
        basis = np.eye(3)
        self.assertAlmostEqual(angle(basis[0], basis[2]), 500*np.pi)
        self.assertAlmostEqual(angle(basis[1], -2*basis[1]), 1000*np.pi)
        self.assertAlmostEqual(angle(basis[2], 5*basis[2]), 0)

    def test_schedule(self):
        for block in (1,2,3):
            self.assertEqual(set(schedule(block)), {(a,w,p) for a in (.1,.2)
                             for w in (0,200,300) for p in (15,75)})

    def test_pairs(self):
        rows = []
        for b in (1,2,3):
            for a,w,p in schedule(b):
                t = ([1,2,5] if not w else [3,5,6])[b-1]
                rows.append(dict(blok=b, rad=a, wariant_ms=w, faza_ms=p, wejscie_s=t,
                                 wejscie_100ms_s=t, rozbieznosc2=0, publikacje=1,
                                 gz_koniec_mrad=1, obrot2_mrad=1))
        self.assertEqual(summarize(rows)[1]['para_s'], 2)
        with self.assertRaises(ValueError):
            summarize(rows[:-1])


if __name__ == '__main__':
    unittest.main()
