import unittest

import numpy as np

from wejscia import STEP, entries


class TestEntries(unittest.TestCase):
    def setUp(self):
        self.t = np.arange(0, 12_000_000_001, STEP, dtype=np.int64)

    def test_no_entry(self):
        self.assertEqual(entries(self.t, self.t < 0), (None,) * 4)

    def test_exact_confirmation_and_unconfirmed_return(self):
        t = self.t
        inside = ((t >= 100_000_000) & (t <= 1_900_000_000)) | (t >= 11_000_000_000)
        self.assertEqual(entries(t, inside),
                         (100_000_000, 100_000_000, 11_000_000_000, 1_800_000_000))

    def test_exit_before_end(self):
        self.assertEqual(entries(self.t, self.t < 1_800_000_000),
                         (0, None, None, 1_795_000_000))

    def test_first_passage_and_return_with_offset(self):
        t = self.t[:-1] + 2_000_000
        inside = (t < 70_000_000) | (t >= 3_000_000_000)
        self.assertEqual(entries(t, inside),
                         (2_000_000, 3_002_000_000, 3_002_000_000, 65_000_000))

    def test_incomplete_or_discontinuous_window(self):
        for i in [0, 17, -1]:
            with self.subTest(i=i), self.assertRaises(ValueError):
                t = np.delete(self.t, i)
                entries(t, t >= 0)


if __name__ == '__main__':
    unittest.main()
