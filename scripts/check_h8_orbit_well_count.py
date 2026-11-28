#!/usr/bin/env python3
"""Exact, small checks of the SU(2), t=3 orbit-well count. No eigensolver."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
import unittest


def spin_triples(degrees):
    spins = [range(n, -1, -2) for n in degrees]
    return sum(abs(a - b) <= c <= a + b for a, b, c in product(*spins))


@lru_cache(maxsize=None)
def row_weights(degree):
    # A monomial in three colour coordinates of weights -1, 0, 1.
    return Counter(
        high - low
        for low in range(degree + 1)
        for high in range(degree - low + 1)
    )


def singlets_by_weight(degrees):
    weights = Counter({0: 1})
    for degree in degrees:
        combined = Counter()
        for old_weight, old_count in weights.items():
            for weight, count in row_weights(degree).items():
                combined[old_weight + weight] += old_count * count
        weights = combined
    return weights[0] - weights[1]


def below_cut(r, d, twice_cut):
    # r*(sqrt(33)-3)/2 + d < twice_cut/2, without rounding.
    rhs = twice_cut + 3 * r - 2 * d
    return rhs > 0 and 33 * r * r < rhs * rhs


def origin_ledger(twice_cut):
    levels = Counter()
    for axial, plus, minus in product(range((twice_cut + 1) // 2), repeat=3):
        d = 3 * axial + plus + minus
        if below_cut(0, d, twice_cut):
            count = spin_triples((axial, plus, minus))
            if count:
                levels[0, d, plus - minus] += count
    return levels


def orbit_ledger(twice_cut):
    levels = Counter()
    # Every positive frequency in these units exceeds or equals 1.
    for c, b, jplus, jminus, kplus, kminus in product(
        range((twice_cut + 1) // 2), repeat=6
    ):
        r = 1 + c + b
        d = 3 * b + 2 * (jplus + jminus) + 4 * (kplus + kminus)
        if below_cut(r, d, twice_cut):
            m = 2 * (jplus - jminus) + kplus - kminus
            levels[r, d, m] += 1
    return levels


def ledger_from_rows(rows):
    return Counter((r, d, m) for r, d, charges in rows for m in charges)


class OrbitWellCount(unittest.TestCase):
    def test_colour_count_all_grades_through_eight(self):
        for degrees in product(range(9), repeat=3):
            with self.subTest(degrees=degrees):
                self.assertEqual(spin_triples(degrees), singlets_by_weight(degrees))

    def test_origin_has_volume_state_but_no_one_quantum_singlet(self):
        self.assertEqual(singlets_by_weight((1, 1, 1)), 1)
        for degrees in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            self.assertEqual(singlets_by_weight(degrees), 0)

    def test_unsourced_ledger_through_eleven_halves(self):
        origin = origin_ledger(11)
        orbit = orbit_ledger(11)
        self.assertEqual(origin, ledger_from_rows([
            (0, 0, [0]),
            (0, 2, [-2, 0, 2]),
            (0, 4, [-4, -2, -1, 0, 0, 1, 2, 4]),
            (0, 5, [0]),
        ]))
        self.assertEqual(orbit, ledger_from_rows([
            (1, 0, [0]),
            (2, 0, [0]),
            (3, 0, [0]),
            (4, 0, [0]),
            (1, 2, [-2, 2]),
            (2, 2, [-2, 2]),
            (1, 4, [-4, -1, 0, 1, 4]),
        ]))
        self.assertEqual(sum(origin.values()), 13)
        self.assertEqual(sum(orbit.values()), 13)
        by_charge = Counter()
        for (_, _, m), count in (origin + orbit).items():
            by_charge[m] += count
        self.assertEqual(by_charge, {-4: 2, -2: 4, -1: 2, 0: 10, 1: 2, 2: 4, 4: 2})

    def test_unsourced_cut_isolates_two_neutral_levels(self):
        self.assertEqual(
            origin_ledger(3) + orbit_ledger(3),
            Counter({(0, 0, 0): 1, (1, 0, 0): 1}),
        )

    def test_sourced_endpoint_order_without_float_eigenvalues(self):
        s = Fraction(23, 20)
        helike_sq = 2 * s * (Fraction(5, 3) - s)
        charge_one_sq = s * 4 * (5 - s) / 3
        a, c = 5 * s, 2 * s**2
        off_diag_sq = Fraction(2, 3) * s**2 * (5 - 2 * s)**2
        # M - helike_sq * I is positive definite; lambda_min(M) <= c.
        self.assertGreater(a - helike_sq, 0)
        self.assertGreater((a - helike_sq) * (c - helike_sq) - off_diag_sq, 0)
        self.assertLess(c, 4 * helike_sq)
        self.assertGreater(charge_one_sq, helike_sq)


if __name__ == "__main__":
    unittest.main()
