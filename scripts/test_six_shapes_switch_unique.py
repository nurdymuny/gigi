import unittest

from mpmath import iv

from check_six_shapes_switch_unique import C3, SWITCH_BOUNDS, published_gates


class SwitchGates(unittest.TestCase):
    def test_each_published_bound_is_required(self):
        good = {name: iv.mpf(threshold).b + iv.mpf("0.001") for name, threshold in SWITCH_BOUNDS.items()}
        good[C3] = iv.mpf("0.001")
        self.assertTrue(all(published_gates(good).values()))
        for name, old_pass in zip(SWITCH_BOUNDS, ("2.51", "0.98", "1.56", "1.06")):
            with self.subTest(name=name):
                changed = {**good, name: iv.mpf(old_pass)}
                self.assertEqual([key for key, ok in published_gates(changed).items() if not ok], [name])
        self.assertFalse(published_gates({**good, C3: iv.mpf(0)})[C3])


if __name__ == "__main__":
    unittest.main()
