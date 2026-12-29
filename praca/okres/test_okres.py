import unittest
import numpy as np
from plan_okres import plan
from ocena_okres import deferred, pairs, summary, confirm


class PeriodTest(unittest.TestCase):
    def test_schedule(self):
        for i in (1,2,3):
            self.assertEqual(sorted(plan(i)), [(p,a) for p in (1700,1800,1900) for a in (0,200)])

    def test_delay_requires_both_neighbours_and_another_command(self):
        self.assertEqual(deferred(5,6,66,'pasmo','korekta'),1)
        self.assertEqual(deferred(5,6,66,'pasmo','pasmo'),0)
        self.assertEqual(deferred(5,6,67,'pasmo','korekta'),-1)
        self.assertEqual(deferred(4,6,33,'pasmo','korekta'),-1)
        self.assertEqual(deferred(5,np.nan,33,'pasmo','korekta'),-1)

    def test_fixed_confirmation(self):
        t = np.arange(37)*.05
        self.assertEqual(confirm(t,np.full(37,4.)),0)
        self.assertTrue(np.isnan(confirm(t[:-1],np.zeros(36))))

    def test_pairing_missing_and_sign(self):
        rows = []
        for b in (1,2,3):
            for i,(p,a) in enumerate(plan(b),1):
                rows.append(dict(blok=b,proba=i,okres_ms=p,minimum_ms=a,
                                 os_ms=np.nan if b==1 and a else 1000-a,
                                 ostatni_ms=1,pierwszy_ms=1,obraz_ms=3*a,wiek2_ms=a,
                                 koniec_mrad=1,polecenia=2,odroczenie=0))
        data = list(pairs(rows))
        self.assertEqual(len(data),9)
        for r in summary(data):
            self.assertEqual(r['n_os_ms'],2)
            self.assertEqual(r['mediana_os_ms'],-200)
            self.assertEqual(r['mediana_obraz_ms'],600)
        with self.assertRaises(ValueError):
            list(pairs(rows[:-1]))
