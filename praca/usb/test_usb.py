import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import cv2
import numpy as np

import usb
import zestawienie


def target(x=0):
    frame = np.full((usb.H, usb.W), 240, np.uint8)
    cv2.circle(frame, (usb.W//2 + x, usb.H//2), 24, 20, -1)
    return frame


class TestUSB(unittest.TestCase):
    def setUp(self):
        self.t = np.arange(301, dtype=np.int64)*20_000_000
        self.xy = np.zeros((len(self.t), 2))

    def test_detector_center_and_two_circles(self):
        a = target()
        np.testing.assert_allclose(usb.locate(a), [.5, .5])
        self.assertTrue(np.isnan(usb.locate(np.minimum(a, target(80)))).all())
        self.assertTrue(np.isnan(usb.locate(target(190))).all())

    def test_boundary_and_age(self):
        self.xy[50] = [4, 0]
        self.xy[60] = [4.1, 0]
        r = list(usb.compare(self.t, self.xy, 200))
        self.assertEqual((r[10]['wczesniej'],r[10]['ocena']), (50, 'starsza_w_pasmie'))
        self.assertEqual(r[20]['ocena'], 'starsza_poza')
        self.assertEqual(r[-1]['teraz'], 249)

    def test_not_using_a_younger_image(self):
        self.t[40] += 1
        self.assertEqual(next(usb.compare(self.t,self.xy,200))['wczesniej'],39)

    def test_invalid_frame(self):
        self.xy[45] = np.nan
        self.assertEqual(next(usb.compare(self.t,self.xy,200))['ocena'],'brak')

    def test_gap_and_time_order(self):
        self.t[46:] += 60_000_000
        self.assertEqual(next(usb.compare(self.t,self.xy,200))['ocena'],'brak')
        self.t[46] = self.t[45]
        with self.assertRaises(ValueError):
            list(usb.compare(self.t,self.xy,200))

    def test_capture_and_analysis_without_device(self):
        class Fake:
            tick = 0

            def read(self):
                self.tick += 1
                x = int(np.clip((self.tick-122)*50/55, 0, 50))
                return True, cv2.cvtColor(target(x), cv2.COLOR_GRAY2BGR)

            def isOpened(self):
                return True

            def set(self, *args):
                return True

            def release(self):
                pass

        cam = Fake()
        with tempfile.TemporaryDirectory() as d, patch.object(cv2,'VideoCapture',return_value=cam), \
                patch.object(cv2,'imshow'), patch.object(cv2,'destroyAllWindows'), \
                patch.object(cv2,'waitKey',return_value=ord('3')), \
                patch.object(usb.time,'monotonic_ns',side_effect=lambda:cam.tick*33_333_334), \
                redirect_stdout(StringIO()):
            usb.record(0,Path(d))
            run, = Path(d).iterdir()
            self.assertEqual(json.loads((run/'opis.json').read_text())['tryb'],'prawo')
            self.assertTrue((run/'przebieg.png').stat().st_size>1000)
            before = (run/'wynik.csv').read_bytes()
            rows = usb.analyze(run)
            self.assertEqual(before,(run/'wynik.csv').read_bytes())
            self.assertTrue(all(r['kontrola']=='OK' for r in rows))
            self.assertTrue(rows[1]['starsza_w_pasmie'] > rows[0]['starsza_w_pasmie'] > 0)

    def test_first_three_valid_attempts(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(StringIO()):
            root = Path(d)
            for i in range(5):
                p = root/str(i)
                p.mkdir()
                (p/'opis.json').write_text(json.dumps(dict(tryb='lewo',kamera=0,
                    szerokosc=1280,wysokosc=720,opencv='4.6.0')))
                usb.table(p/'wynik.csv',[dict(tryb='lewo',minimum_ms=age,
                    niezgodne_proc=i, kontrola='OK' if i!=1 else 'luka') for age in (200,300)])
            out = zestawienie.report(root)
            self.assertEqual(len(out),6)
            self.assertEqual(out[0]['mediana_proc'],'')
            self.assertEqual(out[2]['mediana_proc'],2)
            self.assertEqual(out[2]['max_proc'],3)

    def test_single_crossing_and_return(self):
        # Kontrola matematyczna wskaźnika, bez nagrań z kamery.
        t = np.rint(np.arange(181)*usb.NS/30).astype(np.int64)
        for seconds, positions, counts, p95 in [
            ([2, 4], [0, 50], [6, 9], 5),
            ([2, 2.5], [0, 50], [6, 9], 20),
            ([2, 2.45, 3.05, 4], [0, 10, 0, 50], [18, 27], None),
        ]:
            x = np.interp(t/usb.NS, seconds, positions)
            xy = np.column_stack((x, np.zeros_like(x)))
            for age, expected in zip((200, 300), counts):
                with self.subTest(seconds=seconds, age=age):
                    pairs = list(usb.compare(t, xy, age))
                    self.assertEqual(len(pairs), 120)
                    self.assertFalse(any(p['ocena']=='brak' for p in pairs))
                    self.assertEqual(sum(p['ocena']!='zgodne' for p in pairs), expected)
                    if age == 200 and p95 is not None:
                        shift = [p['przesuniecie_px'] for p in pairs]
                        self.assertAlmostEqual(np.percentile(shift, 95), p95)

    def test_stationary(self):
        for age in [200,300]:
            rows = list(usb.compare(self.t,self.xy,age))
            self.assertTrue(all(r['ocena']=='zgodne' for r in rows))
            self.assertTrue(all(r['roznica_ms']==age for r in rows))


if __name__ == '__main__':
    unittest.main()
