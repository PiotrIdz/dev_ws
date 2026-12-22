from pathlib import Path
import cv2
import sys
import unittest
from types import SimpleNamespace
import numpy as np
from analiza_serii import PRACA, plan, pary, porownanie, F, optical_coordinates, przesuniecie

sys.path.insert(0, str(PRACA.parent / 'src/rws_1/scripts'))
from camera_markers import marker_center


class Weryfikacja(unittest.TestCase):
    def test_maski(self):
        for size in (10, 11, 64):
            rgb = np.zeros((720, 1280, 3), np.uint8)
            rgb[300:300+size, 500:500+size] = (0, 255, 255)
            msg = SimpleNamespace(width=1280, height=720, step=3840, data=rgb.data)
            center = marker_center(msg, 'middle')
            np.testing.assert_allclose(center, np.array([500, 300]) + (size-1)/2)

    def test_zapisane_obrazy(self):
        for name in ('plytka', 'kula'):
            path = Path(__file__).parent / 'seria_02' / (name + '.png')
            rgb = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2RGB)
            h,w,_ = rgb.shape
            msg = SimpleNamespace(width=w, height=h, step=w*3, data=rgb.data)
            center = marker_center(msg, 'middle')
            np.testing.assert_allclose(center, [639.5, 359.5], rtol=0, atol=1e-8)

    def test_znak(self):
        x,y,z = optical_coordinates(0., 0.)
        uv = F*np.array([x,y])/z
        u,v = uv + przesuniecie(*uv,z) - .5
        q = np.array([(0.,0.)], dtype=[('yaw',float),('pitch',float)])
        kl = np.array([(u,v)], dtype=[('du',float),('dv',float)])
        wynik = porownanie(kl,q)
        self.assertAlmostEqual(wynik['elipsa_px'], np.sqrt(.5))
        self.assertAlmostEqual(wynik['po_px'], 0.)

    def test_plan_i_parowanie(self):
        rows = []
        for b in (1,2,3):
            self.assertEqual(set(plan(b)), {(a,w,15) for a in (.2,-.2) for w in (0,200)})
            for a,w,_ in plan(b):
                rows.append(dict(blok=b, rad=a, wariant_ms=w, wejscie_s=b+w/100,
                                 wejscie_100ms_s=b+w/100, gz_wejscie_s=b+w/100, rozbieznosc2=-1, wynik2='pasmo',
                                 publikacje=2))
        self.assertEqual([r['roznica_s'] for r in pary(rows)], [2]*6)
        self.assertTrue(all(r['odroczenie'] == -1 for r in pary(rows)))
        with self.assertRaises(ValueError):
            pary(rows[:-1])
