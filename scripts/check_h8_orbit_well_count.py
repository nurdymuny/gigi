#!/usr/bin/env python3
"""Exact, small checks of the SU(2), t=3 orbit-well count. No eigensolver."""
from collections import Counter
from fractions import Fraction
from functools import cmp_to_key, lru_cache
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


def compare_energies(left, right):
    """Order r*alpha+d exactly, including the rational source shifts in r."""
    def sign(x):
        return (x > 0) - (x < 0)

    a = left[0] - right[0]
    b = 2 * (left[1] - right[1]) - 3 * a
    # Twice the difference is a*sqrt(33)+b. Square only opposite signs.
    if a * b >= 0:
        return sign(a) or sign(b)
    return sign(a) * sign(33 * a * a - b * b)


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

    def test_handoff_tilt_in_the_moving_source(self):
        for h, lam in product(
            (Fraction(1, 100), Fraction(1, 256)),
            (Fraction(0), Fraction(3, 7), Fraction(4, 3)),
        ):
            s = 1 + lam * h
            a = (1 - s) * (3 - 2 * s)
            b = (1 - s) * ((1 - s) / 3 - s)
            for r1, r23 in ((0, 0), (Fraction(1, 3), 2), (Fraction(7, 5), Fraction(11, 3))):
                u = Fraction(r1 - r23, 2)
                z = -r1 - Fraction(2, 3) * r23
                self.assertEqual(-(a * r1 + b * r23) / (2 * h), lam * u + h * lam**2 * z)
            # The values of U at the point and the orbit come from their row norms.
            self.assertEqual(-(a * Fraction(1, 3) + b * 2) / (2 * h),
                             -Fraction(5, 6) * lam - Fraction(5, 3) * h * lam**2)

    def test_handoff_anchors_and_isolation_from_the_neutral_ledger(self):
        # eta = lambda/lambda_*. The orbit shift in u units is -eta*alpha.
        # Omitted orbit levels start above 11/2 and stay above 2 after that shift.
        self.assertGreater(compare_energies((-Fraction(3, 2), Fraction(11, 2)), (0, 2)), 0)
        energy_key = cmp_to_key(compare_energies)
        delta = min(((-1, 2), (Fraction(1, 2), 0)), key=energy_key)
        for eta in (Fraction(0), Fraction(3, 4), Fraction(1), Fraction(5, 4), Fraction(3, 2)):
            with self.subTest(eta=eta):
                levels = [
                    ((r - (eta if r else 0), d), r)
                    for (r, d, m), count in (origin_ledger(11) + orbit_ledger(11)).items()
                    if m == 0
                    for _ in range(count)
                ]
                levels.sort(key=lambda level: energy_key(level[0]))
                ordered = [r for _, r in levels[:2]]
                if eta == 1:
                    self.assertEqual(sorted(ordered), [0, 1])
                    self.assertEqual(compare_energies(levels[0][0], levels[1][0]), 0)
                else:
                    self.assertEqual(ordered, [0, 1] if eta < 1 else [1, 0])
                higher, third = levels[1][0], levels[2][0]
                gap = (third[0] - higher[0], third[1] - higher[1])
                self.assertGreaterEqual(compare_energies(gap, delta), 0)

    def test_handoff_width_primitive_and_quarter_band(self):
        # For q=w(1-w), differentiate 2(2w-1)/sqrt(q) over q^(3/2).
        for w in (Fraction(1, 4), Fraction(1, 3), Fraction(1, 2), Fraction(3, 4)):
            q, q_prime = w * (1 - w), 1 - 2 * w
            self.assertEqual(4 * q - (2 * w - 1) * q_prime, 1)

        # At the quarter weights sqrt(q)=sqrt(3)/4. Use coefficients of 1/sqrt(3).
        lo, hi = (8 * (2 * w - 1) for w in (Fraction(1, 4), Fraction(3, 4)))
        a = Fraction(5, 6)
        self.assertEqual((hi - lo) / (4 * a), Fraction(12, 5))

        # Independent normalization check: in a constant-coupling pair the two
        # signed detunings are +/- G_half/sqrt(3), giving the same source width.
        self.assertEqual(Fraction(1, 3) / (1 + Fraction(1, 3)), Fraction(1, 4))
        self.assertEqual(2 / a, (hi - lo) / (4 * a))

    def test_tube_bridge_cost_does_not_count_straight_motion_twice(self):
        # Two non-collinear constant velocities in time intervals of length 1.
        # The bridge shift has zero endpoint displacement and no cross term.
        velocities = ((Fraction(1, 2), Fraction(2)), (Fraction(3, 2), Fraction(-1)))
        straight = tuple((a + b) / 2 for a, b in zip(*velocities))
        shift = tuple(tuple(v - u for v, u in zip(row, straight)) for row in velocities)
        kinetic = lambda rows: sum(v * v for row in rows for v in row) / 2
        free_cost = kinetic((straight, straight))
        self.assertEqual(kinetic(velocities), free_cost + kinetic(shift))
        self.assertGreater(kinetic(shift), 0)
        self.assertGreater(free_cost, 0)


if __name__ == "__main__":
    unittest.main()
