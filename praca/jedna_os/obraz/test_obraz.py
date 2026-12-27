import unittest
from pathlib import Path
import numpy as np
from analiza import read, last, background


class TestImages(unittest.TestCase):
    def test_choice(self):
        times = np.array([3,5,5,9])
        self.assertEqual(last(times, 5), 2)
        self.assertEqual(last(times, 8), 2)
        with self.assertRaises(ValueError):
            last(times, 2)

    def test_no_interpolation(self):
        times = np.array([0,31,62,95,132,165,198,231])
        self.assertEqual(times[last(times, 200)], 198)
        self.assertEqual(background(times, times*0+12, 0, 232, 150), 0)

    def test_gap_selected_twice(self):
        base, trials = read(Path(__file__).parent/'seria_04'/'1A')
        self.assertEqual(base['rozne_klatki'], 2)
        self.assertEqual(base['termin_w_luce'], 2)
        self.assertEqual(trials[0]['stary'], trials[3]['stary'])
        self.assertEqual(trials[0]['odbior1_ms'], 1499)
        self.assertEqual(trials[0]['roznica_px'], trials[3]['roznica_px'])
        self.assertAlmostEqual(trials[0]['wg_zdjecia_px'], 3.5815524, places=6)
        self.assertEqual(trials[0]['stary_wg_zdjecia'], trials[0]['stary']+1)
        self.assertEqual(trials[3]['stary_wg_zdjecia'], trials[3]['stary'])

    def test_pilot(self):
        root = Path(__file__).parent/'seria_03'
        base, trials = read(root/'0A')
        self.assertEqual(base['rgb'], 121)
        self.assertEqual(base['odbior_luki'], 0)
        self.assertEqual(len(trials), 6)
        for row in trials:
            limit = 1800+row['zmiana_ns']/1e6
            self.assertLessEqual(row['odbior1_ms'],limit-row['odstep_ms'])
            self.assertLessEqual(row['odbior2_ms'],limit)
            self.assertLess(row['stary'],row['nowy'])
            self.assertAlmostEqual(row['procent'],100*row['roznica_px']/base['zakres_px'])
        self.assertAlmostEqual(trials[0]['roznica_px'],4.1289954,places=6)
        self.assertEqual(read(root/'0B')[0]['zdjecia_luki'],1)


if __name__ == '__main__':
    unittest.main()
