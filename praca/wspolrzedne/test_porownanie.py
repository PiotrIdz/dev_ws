import math
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import numpy as np
from plan_ab import plan_ab
from porownanie import odroczenie, pary

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src/rws_1/scripts'))


class Kontrola(unittest.TestCase):
    def test_plan(self):
        for b in (1,2,3):
            self.assertCountEqual(plan_ab(b), [(v,w) for v in ('A','B') for w in (0,200)])

    def test_odroczenie(self):
        self.assertEqual(odroczenie('pasmo',4.01,5.,.033),1)
        self.assertEqual(odroczenie('korekta',4.01,5.,.033),0)
        self.assertEqual(odroczenie('pasmo',4.,4.,.033),0)
        self.assertEqual(odroczenie('pasmo',4.,4.01,.033),-1)
        self.assertEqual(odroczenie('pasmo',4.01,4.01,.099),-1)
        self.assertEqual(odroczenie('brak',5.,5.,.033),-1)
        self.assertEqual(odroczenie('pasmo',np.nan,5.,.033),-1)

    def test_znak_par(self):
        rows = []
        for b in (1,2,3):
            for i,(v,w) in enumerate(plan_ab(b),1):
                t = 10*b + w/100 - int(v=='B')
                rows.append(dict(blok=b, proba=i, wersja=v, min_ms=w, gz_wejscie_s=t,
                                 gz_koniec_mrad=t, obraz_s=t, obraz100_s=t, wiek2_ms=w, publikacje=2))
        for r in pary(rows):
            self.assertEqual(r['gz_wejscie_s'], -1 if r['porownanie'].startswith('B') else 2)
        with self.assertRaises(ValueError):
            pary(rows[:-1])


class Sterownik(unittest.TestCase):
    def decyzja(self, center, porownanie):
        import center_camera
        header = SimpleNamespace(stamp=1,frame_id='camera')
        image = SimpleNamespace(width=1280,height=720,header=header,encoding='rgb8')
        info = SimpleNamespace(width=1280,height=720,header=header,k=[1100.,0.,640.,0.,1101.,360.])
        node = SimpleNamespace(pixel_centers=porownanie, image=image, info=info,
                               last_stamp=None, marker='middle', centered=False,
                               joints=dict(turret_yaw_joint=.1,gun_pitch_joint=0.,sensor_pitch_joint=.2),
                               get_logger=Mock(),command=Mock())
        with patch.object(center_camera,'marker_center',return_value=center):
            cmd = center_camera.CenterCamera.step(node)
        self.assertEqual(node.command.publish.call_count, int(cmd is not None))
        return node.used_error,cmd

    def test_srodek_i_prog(self):
        e,cmd = self.decyzja((639.5,359.5),True)
        self.assertEqual(e,(0.,0.))
        self.assertIsNone(cmd)
        self.assertIsNone(self.decyzja((644.,360.),False)[1])
        self.assertIsNotNone(self.decyzja((644.,360.),True)[1])
        self.assertIsNone(self.decyzja(None,True)[1])

    def test_obie_skladowe_polecenia(self):
        for wariant in (False,True):
            e,cmd = self.decyzja((651.,351.),wariant)
            offset = .5 if wariant else 0
            self.assertEqual(e,(11+offset,-9+offset))
            self.assertAlmostEqual(cmd.x,.1-math.atan2(e[0],1100.))
            self.assertAlmostEqual(cmd.z,.2-math.atan2(e[1],1101.))


if __name__ == '__main__':
    unittest.main()
