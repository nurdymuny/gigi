"""Exact analytic controls and refusal tests for the Step 4 geometric floors."""

import copy
from contextlib import redirect_stdout
from fractions import Fraction
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import sympy as s

import check_h8_geometric_charge_floor as gate


ROOT = Path(__file__).resolve().parent.parent
RECEIPT = ROOT / "research/h8-step3-certified-20261128/receipt.json"


class RegisteredControls(unittest.TestCase):
    def setUp(self):
        self.receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))

    def test_exact_outward_enclosure(self):
        expected = Fraction(123, 4)
        self.assertEqual(gate.floor_squared(6, 3, Fraction(75, 4)), expected)
        self.assertEqual(gate.floor_squared(-6, 3, Fraction(75, 4)), expected)
        self.assertEqual(gate.floor_squared(0, 3, Fraction(75, 4)), Fraction(75, 4))
        lo, hi = gate.sqrt_enclosure(expected, 10)
        self.assertEqual(lo, Fraction("5.5452682532"))
        self.assertEqual(hi - lo, Fraction(1, 10**10))
        self.assertLess(lo * lo, expected)
        self.assertGreater(hi * hi, expected)

    def test_five_fixed_thresholds_both_signs(self):
        result = gate.certify(self.receipt)
        self.assertEqual(result["status"], "CERTIFIED")
        self.assertEqual(result["charges"], [-6, 6])
        self.assertEqual(result["floor_squared"], "123/4")
        expected = [
            ("0.002", "5.12221"), ("0.004", "5.12196"), ("0.03", "5.11796"),
            ("0.05", "5.11395"), ("0.07", "5.11399"),
        ]
        self.assertEqual([(row["g2"], row["neutral_ceiling"]) for row in result["couplings"]], expected)
        for row in result["couplings"]:
            self.assertGreater(Fraction(row["margin_lower"]), Fraction("0.423"))

    def assert_charge_five_result(self, result):
        self.assertEqual(result["status"], "CERTIFIED")
        self.assertEqual(result["charges"], [-5, 5])
        self.assertEqual(Fraction(result["floor_squared"]), Fraction(325, 12), "charge-five radicand")
        lo, hi = map(Fraction, result["floor_enclosure"])
        self.assertEqual(lo, Fraction("5.2041649986"))
        self.assertEqual(hi, Fraction("5.2041649987"))
        self.assertLess(lo*lo, Fraction(325, 12))
        self.assertGreater(hi*hi, Fraction(325, 12))
        expected = [
            ("0.002", "5.12221", "0.0819549986"),
            ("0.004", "5.12196", "0.0822049986"),
            ("0.03", "5.11796", "0.0862049986"),
            ("0.05", "5.11395", "0.0902149986"),
            ("0.07", "5.11399", "0.0901749986"),
        ]
        self.assertEqual([(row["g2"], row["neutral_ceiling"], row["margin_lower"])
                          for row in result["couplings"]], expected)

    def test_charge_five_cli_evaluates_both_signs(self):
        with TemporaryDirectory() as root:
            output = Path(root) / "five.json"
            with patch("sys.argv", ["checker", "--charge", "5", "--output", str(output)]), patch.object(
                gate, "floor_squared", wraps=gate.floor_squared
            ) as projection, redirect_stdout(io.StringIO()):
                self.assertEqual(gate.main(), 0)
            self.assertEqual([call.args[0] for call in projection.call_args_list], [-5, 5])
            self.assert_charge_five_result(json.loads(output.read_text(encoding="utf-8")))

    def test_charge_five_relabelled_six_fails_the_contract(self):
        with patch.object(gate, "floor_squared", return_value=Fraction(123, 4)):
            result = gate.certify(self.receipt, charge=5)
        with self.assertRaisesRegex(AssertionError, "charge-five radicand"):
            self.assert_charge_five_result(result)

    def test_charge_five_disagreeing_sign_refuses(self):
        def sign_dependent(m, t, sigma2):
            return sigma2 + Fraction((m if m < 0 else 6)**2, t)
        with patch.object(gate, "floor_squared", sign_dependent):
            with self.assertRaisesRegex(ValueError, "charge-sign floors disagree"):
                gate.certify(self.receipt, charge=5)

    def test_charge_five_weakened_bounds_refuse(self):
        for radicand in (Fraction(75, 4), Fraction(25, 3), Fraction(250**2, 2700),
                         Fraction("5.12221")**2):
            with self.subTest(radicand=radicand), patch.object(
                gate, "floor_squared", return_value=radicand
            ):
                with self.assertRaisesRegex(ValueError, r"does not strictly clear.*0\.002"):
                    gate.certify(self.receipt, charge=5)

    def test_charge_four_cli_exact_comparison(self):
        with TemporaryDirectory() as root:
            output = Path(root) / "four.json"
            with patch("sys.argv", ["checker", "--charge", "4", "--output", str(output)]), redirect_stdout(
                io.StringIO()
            ):
                code = gate.main()
            result = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(code, 0, result)
        self.assertEqual(result["status"], "CERTIFIED")
        self.assertEqual(result["charges"], [-4, 4])
        self.assertEqual(result["method"], "axial_transverse_projection")
        self.assertEqual(Fraction(result["floor_squared"]), Fraction(361, 12))
        lo, hi = map(Fraction, result["floor_enclosure"])
        self.assertEqual(lo, Fraction("5.4848275573"))
        self.assertEqual(hi, Fraction("5.4848275574"))
        self.assertLess(lo*lo, Fraction(361, 12))
        self.assertGreater(hi*hi, Fraction(361, 12))
        expected = [
            ("0.002", "5.12221", "0.3626175573"),
            ("0.004", "5.12196", "0.3628675573"),
            ("0.03", "5.11796", "0.3668675573"),
            ("0.05", "5.11395", "0.3708775573"),
            ("0.07", "5.11399", "0.3708375573"),
        ]
        self.assertEqual([(row["g2"], row["neutral_ceiling"], row["margin_lower"])
                          for row in result["couplings"]], expected)

    def test_charge_four_split_evaluates_both_signs(self):
        with patch.object(gate, "split_floor_squared", wraps=gate.split_floor_squared) as split:
            gate.certify(self.receipt, charge=4)
        self.assertEqual([call.args for call in split.call_args_list], [(-4, 3), (4, 3)])
        with patch.object(gate, "split_floor_squared", side_effect=[Fraction(361, 12), Fraction(325, 12)]):
            with self.assertRaisesRegex(ValueError, "charge-sign floors disagree"):
                gate.certify(self.receipt, charge=4)

    def test_charge_four_weakened_bounds_refuse(self):
        mutants = {
            "pooled": Fraction(289, 12),
            "no axial drift": Fraction(25, 3),
            "no transverse drift": Fraction(289, 12),
            "no charge projection": Fraction(75, 4),
            "tie": Fraction("5.12221")**2,
        }
        for name, radicand in mutants.items():
            with self.subTest(mutant=name), patch.object(gate, "split_floor_squared", return_value=radicand):
                with self.assertRaisesRegex(ValueError, r"does not strictly clear.*0\.002"):
                    gate.certify(self.receipt, charge=4)

    def assert_charge_three_result(self, result):
        self.assertEqual(result["status"], "CERTIFIED")
        self.assertEqual(result["charges"], [-3, 3])
        self.assertEqual(result["method"], "odd_axial_parity_projection")
        terms = tuple(map(Fraction, result["floor_terms_squared"]))
        self.assertEqual(terms, (Fraction(75, 4), Fraction(6)), "odd axial and transverse radicands")
        self.assertNotIn("floor_squared", result)
        lo, hi = map(Fraction, result["floor_enclosure"])
        self.assertEqual(lo, Fraction("6.7796167617"))
        self.assertEqual(hi, Fraction("6.7796167618"))
        a, b = terms
        lo_cross, hi_cross = lo**2 - a - b, hi**2 - a - b
        self.assertGreater(lo_cross, 0)
        self.assertLess(lo_cross**2, 4*a*b)
        self.assertGreater(hi_cross**2, 4*a*b)
        expected = [
            ("0.002", "5.12221", "1.6574067617"),
            ("0.004", "5.12196", "1.6576567617"),
            ("0.03", "5.11796", "1.6616567617"),
            ("0.05", "5.11395", "1.6656667617"),
            ("0.07", "5.11399", "1.6656267617"),
        ]
        self.assertEqual([(row["g2"], row["neutral_ceiling"], row["margin_lower"])
                          for row in result["couplings"]], expected)

    def test_charge_three_cli_exact_comparison(self):
        with TemporaryDirectory() as root:
            output = Path(root) / "three.json"
            with patch("sys.argv", ["checker", "--charge", "3", "--output", str(output)]), redirect_stdout(
                io.StringIO()
            ):
                code = gate.main()
            result = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(code, 0, result)
        self.assert_charge_three_result(result)

    def test_charge_three_evaluates_both_signs(self):
        with self.assertRaisesRegex(ValueError, "odd axial parity requires odd charge"):
            gate.odd_split_terms_squared(4, 3)
        with patch.object(gate, "odd_split_terms_squared", wraps=gate.odd_split_terms_squared) as floor:
            gate.certify(self.receipt, charge=3)
        self.assertEqual([call.args for call in floor.call_args_list], [(-3, 3), (3, 3)])
        distinct = [(Fraction(75, 4), Fraction(6)), (Fraction(27, 4), Fraction(6))]
        with patch.object(gate, "odd_split_terms_squared", side_effect=distinct):
            with self.assertRaisesRegex(ValueError, "charge-sign floors disagree"):
                gate.certify(self.receipt, charge=3)

    def test_charge_three_without_odd_upgrade_or_at_tie_refuses(self):
        for terms in ((Fraction(27, 4), Fraction(6)), (Fraction("5.12221")**2, Fraction(0))):
            with self.subTest(terms=terms), patch.object(gate, "odd_split_terms_squared", return_value=terms):
                with self.assertRaisesRegex(ValueError, r"does not strictly clear.*0\.002"):
                    gate.certify(self.receipt, charge=3)

    def test_charge_three_missing_transverse_drift_fails_the_contract(self):
        # The weaker floor would still clear; the exact radicand must catch the change.
        with patch.object(gate, "odd_split_terms_squared", return_value=(Fraction(75, 4), Fraction(3))):
            result = gate.certify(self.receipt, charge=3)
        with self.assertRaisesRegex(AssertionError, "odd axial and transverse radicands"):
            self.assert_charge_three_result(result)

    def test_charge_two_cli_exact_comparison(self):
        with TemporaryDirectory() as root:
            output = Path(root) / "two.json"
            with patch("sys.argv", ["checker", "--charge", "2", "--output", str(output)]), redirect_stdout(
                io.StringIO()
            ):
                code = gate.main()
            result = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(code, 0, result)
        self.assertEqual(result["status"], "CERTIFIED")
        self.assertEqual(result["charges"], [-2, 2])
        self.assertEqual(result["method"], "paired_transverse_rotors")
        self.assertEqual(Fraction(result["floor_squared"]), Fraction(361, 12))
        lo, hi = map(Fraction, result["floor_enclosure"])
        self.assertEqual(lo, Fraction("5.4848275573"))
        self.assertEqual(hi, Fraction("5.4848275574"))
        self.assertLess(lo*lo, Fraction(361, 12))
        self.assertGreater(hi*hi, Fraction(361, 12))
        expected = [
            ("0.002", "5.12221", "0.3626175573"),
            ("0.004", "5.12196", "0.3628675573"),
            ("0.03", "5.11796", "0.3668675573"),
            ("0.05", "5.11395", "0.3708775573"),
            ("0.07", "5.11399", "0.3708375573"),
        ]
        self.assertEqual([(row["g2"], row["neutral_ceiling"], row["margin_lower"])
                          for row in result["couplings"]], expected)

    def test_charge_two_checks_both_signs_not_the_charge_four_result(self):
        with patch.object(gate, "paired_transverse_floor_squared", wraps=gate.paired_transverse_floor_squared) as floor:
            gate.certify(self.receipt, charge=2)
        self.assertEqual([call.args for call in floor.call_args_list], [(-2, 3), (2, 3)])
        with patch.object(gate, "paired_transverse_floor_squared", side_effect=[Fraction(361, 12), Fraction(75, 4)]):
            with self.assertRaisesRegex(ValueError, "charge-sign floors disagree"):
                gate.certify(self.receipt, charge=2)

    def test_charge_two_vacuum_without_rotation_or_tie_refuses(self):
        for radicand in (Fraction(75, 4), Fraction("5.12221")**2):
            with self.subTest(radicand=radicand), patch.object(
                gate, "paired_transverse_floor_squared", return_value=radicand
            ):
                with self.assertRaisesRegex(ValueError, r"does not strictly clear.*0\.002"):
                    gate.certify(self.receipt, charge=2)

    def test_charge_one_cli_exact_comparison(self):
        with TemporaryDirectory() as root:
            output = Path(root) / "one.json"
            with patch("sys.argv", ["checker", "--charge", "1", "--output", str(output)]), redirect_stdout(
                io.StringIO()
            ):
                code = gate.main()
            result = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(code, 0, result)
        self.assertEqual(result["status"], "CERTIFIED")
        self.assertEqual(result["charges"], [-1, 1])
        self.assertEqual(result["method"], "odd_axial_parity_projection")
        a, b = map(Fraction, result["floor_terms_squared"])
        self.assertEqual((a, b), (Fraction(75, 4), Fraction(10, 3)))
        lo, hi = map(Fraction, result["floor_enclosure"])
        self.assertEqual((lo, hi), (Fraction("6.1558688772"), Fraction("6.1558688773")))
        self.assertGreater(lo**2 - a - b, 0)
        self.assertLess((lo**2 - a - b)**2, 4*a*b)
        self.assertGreater((hi**2 - a - b)**2, 4*a*b)
        targets = [
            ("0.002", "5.12221", "1.0336588772"),
            ("0.004", "5.12196", "1.0339088772"),
            ("0.03", "5.11796", "1.0379088772"),
            ("0.05", "5.11395", "1.0419188772"),
            ("0.07", "5.11399", "1.0418788772"),
        ]
        self.assertEqual([(row["g2"], row["neutral_ceiling"], row["margin_lower"])
                          for row in result["couplings"]], targets)

    def test_charge_one_both_signs_and_refusals(self):
        with patch.object(gate, "odd_split_terms_squared", wraps=gate.odd_split_terms_squared) as floor:
            gate.certify(self.receipt, charge=1)
        self.assertEqual([call.args for call in floor.call_args_list], [(-1, 3), (1, 3)])
        for terms in ((Fraction(27, 4), Fraction(10, 3)), (Fraction("5.12221")**2, Fraction(0))):
            with self.subTest(terms=terms), patch.object(gate, "odd_split_terms_squared", return_value=terms):
                with self.assertRaisesRegex(ValueError, r"does not strictly clear.*0\.002"):
                    gate.certify(self.receipt, charge=1)
        unequal = [(Fraction(75, 4), Fraction(10, 3)), (Fraction(75, 4), Fraction(6))]
        with patch.object(gate, "odd_split_terms_squared", side_effect=unequal):
            with self.assertRaisesRegex(ValueError, "charge-sign floors disagree"):
                gate.certify(self.receipt, charge=1)

    def test_strict_comparison_refuses_tie(self):
        with patch.object(gate, "floor_squared", return_value=Fraction("5.12221") ** 2):
            with self.assertRaisesRegex(ValueError, r"does not strictly clear.*0\.002"):
                gate.certify(self.receipt)

    def test_removing_either_projection_refuses(self):
        mutations = (
            lambda m, t, sigma2: sigma2,
            lambda m, t, sigma2: Fraction(m * m, t),
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation), patch.object(gate, "floor_squared", mutation):
                with self.assertRaisesRegex(ValueError, "does not strictly clear"):
                    gate.certify(self.receipt)

    def test_old_t7_formula_refuses(self):
        # (225+36)/(30 sqrt(3)) is the old floor, not a new fit.
        with patch.object(gate, "floor_squared", return_value=Fraction(261**2, 2700)):
            with self.assertRaisesRegex(ValueError, "does not strictly clear"):
                gate.certify(self.receipt)

    def test_refuses_bad_receipts(self):
        for mutation, message in (
            (lambda r: r["couplings"].pop(), "five"),
            (lambda r: r["couplings"].__setitem__(1, copy.deepcopy(r["couplings"][0])), "coupling"),
            (lambda r: r["couplings"][0].__setitem__("g2", "0.003"), "coupling"),
            (lambda r: r["setting"].__setitem__("s", "1.01"), "setting"),
            (lambda r: r.__setitem__("all_certified", False), "not certified"),
            (lambda r: r["couplings"][0].__setitem__("verdict", "ESTIMATE"), "not certified"),
            (lambda r: r["couplings"][0]["mu2_certified_upper"].__setitem__(
                "K-mu*M_negative_definite", False), "not certified"),
            (lambda r: r["couplings"][0]["mu2_certified_upper"].__setitem__(
                "mu_star_exact", "512220/100000"), "ceiling changed"),
        ):
            amended = copy.deepcopy(self.receipt)
            mutation(amended)
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                gate.certify(amended)

    def test_edited_source_cannot_leave_a_stale_pass(self):
        with TemporaryDirectory() as root:
            source = Path(root) / "edited.json"
            output = Path(root) / "out.json"
            self.receipt["couplings"][0]["integration"]["failed_boxes"] = 1
            source.write_text(json.dumps(self.receipt), encoding="utf-8")
            output.write_text('{"status": "CERTIFIED"}', encoding="utf-8")
            with patch.object(gate, "RECEIPT", source), patch(
                "sys.argv", ["checker", "--output", str(output)]
            ), redirect_stdout(io.StringIO()):
                self.assertEqual(gate.main(), 1)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8"))["status"], "REFUSED")


class H8Assembly(unittest.TestCase):
    def setUp(self):
        self.neutral = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.paths = {}
        for m, word in enumerate(("one", "two", "three", "four", "five", "six"), 1):
            folder = self.root / f"h8-charge-{word}-geometric-20261129"
            folder.mkdir()
            self.paths[m] = folder / "receipt.json"
            report = gate.certify(self.neutral, charge=m)
            report["t8_sha256_lf"] = gate.RECEIPT_SHA256_LF
            self.paths[m].write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    def test_all_sectors_have_a_strict_margin_against_all_five_ceilings(self):
        report = gate.certify_h8(self.neutral, self.root)
        self.assertEqual(report["status"], "CERTIFIED")
        self.assertEqual(report["kind"], "registered_reduced_h8_ordering")
        self.assertEqual(report["covered_charge_magnitudes"], list(range(1, 7)))
        self.assertEqual(report["tail"]["minimum_abs_charge"], 7)
        self.assertEqual(Fraction(report["tail"]["floor_squared"]), Fraction(274**2, 2700))
        self.assertEqual(report["uniform_charged_floor_lower"], "5.2041649986")
        self.assertEqual(report["limiting_charge_magnitude"], 5)
        self.assertEqual([row["margin_lower"] for row in report["couplings"]], [
            "0.0819549986", "0.0822049986", "0.0862049986", "0.0902149986", "0.0901749986",
        ])

    def test_tail_junction_and_exact_strict_comparison(self):
        self.assertEqual(gate.t7_floor_squared(7), Fraction(274**2, 2700))
        self.assertEqual(gate.t7_floor_squared(15), Fraction(15**2, 3))
        self.assertEqual(gate.t7_floor_squared(16), Fraction(16**2, 3))
        for tail in (Fraction("5.12221")**2, Fraction(25)):
            with self.subTest(tail=tail), patch.object(gate, "t7_floor_squared", return_value=tail):
                with self.assertRaisesRegex(ValueError, r"tail does not strictly clear.*0\.002"):
                    gate.certify_h8(self.neutral, self.root)

    def test_edited_sector_receipts_cannot_certify(self):
        archive = self.paths[4]
        saved = archive.read_text(encoding="utf-8")
        for edit in (
            lambda r: r["charges"].pop(0),
            lambda r: r["couplings"].pop(),
            lambda r: r["couplings"].__setitem__(1, copy.deepcopy(r["couplings"][0])),
            lambda r: r["couplings"][0].__setitem__("margin_lower", "9"),
        ):
            data = json.loads(saved)
            edit(data)
            archive.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "charge 4.*replay"):
                gate.certify_h8(self.neutral, self.root)

    def test_missing_charge_replaces_previous_closure_receipt_with_refusal(self):
        self.paths[1].unlink()
        output = self.root / "out.json"
        output.write_text('{"status": "CERTIFIED"}', encoding="utf-8")
        with patch.object(gate, "RESEARCH", self.root), patch(
            "sys.argv", ["checker", "--h8", "--output", str(output)]
        ), redirect_stdout(io.StringIO()):
            self.assertEqual(gate.main(), 1)
        result = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(result["status"], "REFUSED")
        self.assertIn("charge 1", result["reason"])


class ExactGeometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q = q = s.Matrix(3, 3, s.symbols("q:9", real=True))
        cls.a, cls.g = a, g = s.symbols("a g", positive=True)
        cls.omega = (a, 1 / a, 1 / a)
        cls.W0 = sum(w * q[k, :].dot(q[k, :]) for k, w in enumerate(cls.omega)) / 2
        cls.W = cls.W0 - g * q.det()
        cls.grad = s.Matrix(3, 3, [s.diff(cls.W, x) for x in q])
        cls.circle = s.Matrix.vstack(s.zeros(1, 3), -q[2, :], q[1, :])
        cls.colours = [
            s.Matrix.vstack(*(s.Matrix([y]).cross(q[k, :]) for k in range(3)))
            for y in s.eye(3).tolist()
        ]
        cls.compensation = -g*a*sum(
            (q[0, k]*field for k, field in enumerate(cls.colours)), s.zeros(3)
        )

    @staticmethod
    def contract(left, right):
        return sum(a*b for a, b in zip(left, right))

    def assert_zero(self, value):
        self.assertEqual(s.expand(value), 0)

    def test_original_invariances_and_laplacian(self):
        self.assert_zero(sum(s.diff(self.W, x, 2) for x in self.q) - 3 * (self.a + 2 / self.a))
        potential = self.contract(self.grad, self.grad) / 2
        for vector in [self.circle, *self.colours]:
            self.assert_zero(self.contract(self.grad, vector))
            self.assert_zero(sum(s.diff(v, x) for v, x in zip(vector, self.q)))
            self.assert_zero(sum(v * s.diff(potential, x) for v, x in zip(vector, self.q)))

    def test_full_completed_square_and_equality_ray(self):
        q, a, g = self.q, self.a, self.g
        z = self.circle - self.compensation
        tail = q[0, :] - g / a * q[1, :].cross(q[2, :])
        contract = self.contract
        self.assert_zero(contract(z, self.grad))
        self.assert_zero(a**2 * contract(self.grad, self.grad) - contract(z, z) - a**4 * tail.dot(tail))
        ray = dict(zip(q, [0, 0, 0, 2, 0, 0, 0, 0, 0]))
        self.assert_zero(tail.dot(tail).subs(ray))
        self.assertEqual(contract(z, z).subs(ray), 4)
        wrong_z = self.circle + self.compensation
        identity = dict(zip(q, s.eye(3)))
        self.assertNotEqual(s.expand(a**2 * contract(self.grad, self.grad) - contract(wrong_z, wrong_z)
                                     - a**4 * tail.dot(tail)).subs(identity), 0)

    def test_exact_axial_transverse_split(self):
        q, a = self.q, self.a
        z = self.circle - self.compensation
        self.assertEqual(z[0, :], s.zeros(1, 3))
        self.assert_zero(sum(s.diff(self.W, x, 2) for x in q[0, :]) - 3*a)
        self.assert_zero(sum(s.diff(self.W, x, 2) for x in q[1:, :]) - 6/a)
        normal = self.grad[1:, :]
        turning = z[1:, :]
        self.assert_zero(self.contract(turning, turning) - a**2*self.contract(normal, normal))
        self.assert_zero(self.contract(turning, normal))

    def test_fixed_axial_circular_blocks_and_both_charge_actions(self):
        q, a, g = self.q, self.a, self.g
        b, c = q[1, :], q[2, :]
        r = s.Symbol("r", positive=True)
        axis = s.Matrix([[1, 0, 0]])
        u = 1/a

        def planes(b, c):
            zb, zc = b[1] + s.I*b[2], c[1] + s.I*c[2]
            return s.Matrix([b[0] + s.I*c[0], (zb + s.I*zc)/s.sqrt(2), (zb - s.I*zc)/s.sqrt(2)])

        modes = planes(b, c)
        coords = list(b) + list(c)
        transform = s.Matrix([part for z in modes for part in (s.re(z), s.im(z))]).jacobian(coords)
        self.assertEqual(transform.T*transform, s.eye(6))
        fixed = dict(zip(q[0, :], (r, 0, 0)))
        drift = self.grad.subs(fixed)
        expected = s.diag(u, u+g*r, u-g*r)*modes
        for residual in planes(drift[1, :], drift[2, :]) - expected:
            self.assert_zero(residual)

        spatial = s.Matrix([*-c, *b])
        colour = s.Matrix([*axis.cross(b), *axis.cross(c)])
        for residual in modes.jacobian(coords)*spatial - s.I*s.diag(1, 1, -1)*modes:
            self.assert_zero(residual)
        for residual in modes.jacobian(coords)*colour - s.I*s.diag(0, 1, 1)*modes:
            self.assert_zero(residual)

        longitudinal = modes[0]**2
        paired = modes[1]*s.conjugate(modes[2])
        unpaired = s.conjugate(modes[2])**2
        for polynomial, colour_index in ((longitudinal, 0), (paired, 0), (unpaired, -2)):
            for sign, p in ((1, polynomial), (-1, s.conjugate(polynomial))):
                dp = s.Matrix([p]).jacobian(coords)
                self.assert_zero((dp*spatial)[0] - s.I*2*sign*p)
                self.assert_zero((dp*colour)[0] - s.I*colour_index*sign*p)

    def test_soft_plane_unpaired_control_by_exact_gaussian_energy(self):
        # Measure energy in units of u; the free plane at gr/u=1 uses a finite-width packet.
        x, y = s.symbols("x y", real=True)
        eps = s.Rational(1, 2)

        def energy(w, l):
            beta = w if w else eps
            z = x + s.I*y if l >= 0 else x - s.I*y
            f = z**abs(l)

            def mean(polynomial):
                def moment(k):
                    return 0 if k % 2 else s.factorial2(k - 1)/(2*beta)**(k//2)
                return s.expand(sum(c*moment(i)*moment(j) for (i, j), c in
                                    s.Poly(polynomial, x, y).terms()))

            density = s.conjugate(f)*f
            df = [s.diff(f, v) - beta*v*f for v in (x, y)]
            kinetic = sum(s.conjugate(d)*d for d in df)
            potential = w**2*(x*x+y*y)*density
            return (mean(kinetic) + mean(potential))/(2*mean(density))

        for r, expected in ((s.Integer(0), (5, 5)), (eps, (5, 5)),
                            (s.Integer(1), (s.Rational(21, 4), s.Rational(11, 2))),
                            (s.Rational(3, 2), (6, 7))):
            hard, soft = 1+r, abs(1-r)
            longitudinal = energy(1, 2) + energy(hard, 0) + energy(soft, 0)
            paired = energy(1, 0) + energy(hard, 1) + energy(soft, -1)
            self.assertEqual((longitudinal, paired), expected)
            self.assertGreaterEqual(longitudinal, 5)
            self.assertGreaterEqual(paired, 5)

        unpaired_at_soft = energy(1, 0) + energy(2, 0) + energy(0, -2)
        self.assertEqual(unpaired_at_soft, s.Rational(15, 4))
        self.assertLess(unpaired_at_soft, 5)

    def test_colour_half_turn_forces_only_the_in_plane_odd_sign(self):
        # A non-axis-aligned exact fixture with nonzero normal and in-plane axial components.
        x, b, c = (s.Matrix([v]) for v in ((3, 4, -2), (1, 2, -1), (2, -1, 3)))
        n = b.cross(c)
        colour = 2*n.T*n/n.dot(n) - s.eye(3)
        self.assertEqual(colour.det(), 1)
        self.assertEqual(colour.T*colour, s.eye(3))
        self.assertEqual(b*colour, -b)
        self.assertEqual(c*colour, -c)
        self.assertEqual(n*colour, n)
        q = s.Matrix.vstack(x, b, c)
        spatial = s.diag(1, -1, -1)*q
        turned = spatial*colour
        self.assertEqual(turned[1:, :], q[1:, :])
        self.assertEqual(turned[0, :]*colour, x)

        def charged_shape(point, magnitude):
            z = point[1, :] + s.I*point[2, :]
            p = z.dot(z)**(magnitude//2)
            return p*point[0, :].dot(z) if magnitude % 2 else p

        for magnitude in (1, 3, 4):
            initial = s.expand(charged_shape(q, magnitude))
            self.assertNotEqual(initial, 0)
            self.assert_zero(charged_shape(turned, magnitude) - (-1)**magnitude*initial)

        # Odd charge without colour invariance does not force an axial flip.
        nonsinglet = lambda point: (point[1, 0] + s.I*point[2, 0])**3
        self.assertNotEqual(nonsinglet(q), 0)
        self.assert_zero(nonsinglet(spatial) + nonsinglet(q))
        self.assert_zero(nonsinglet(turned) - nonsinglet(q))

        # A full axial inversion, unlike the half-turn, does not fix the shifted centre.
        a, g = s.Integer(2), s.Rational(3, 5)
        base = (a*x - g*n).dot(a*x - g*n)
        rotated = a*turned[0, :] - g*n
        inverted = -a*x - g*n
        self.assertEqual(rotated.dot(rotated), base)
        self.assertEqual(inverted.dot(inverted) - base, 4*a*g*x.dot(n))
        self.assertNotEqual(inverted.dot(inverted), base)

    def test_harmonic_singlet_energy_and_charge_ledger(self):
        q = self.q
        z = q[1, :] + s.I * q[2, :]
        u = 1 / self.a
        perpendicular_r2 = sum(q[k, :].dot(q[k, :]) for k in (1, 2))
        p = z.dot(z)
        rows = [(s.Integer(1), 0, 0), (perpendicular_r2 - 3/u, 0, 2*u)]
        for sign in (-1, 1):
            choose = lambda v: v if sign == 1 else s.conjugate(v)
            rows += [(choose(q[0, :].dot(z)), sign, self.a + u),
                     (choose(p), 2*sign, 2*u),
                     (choose(q[0, :].dot(z)*p), 3*sign, self.a + 3*u),
                     (choose(p**2), 4*sign, 4*u),
                     (choose(q[0, :].dot(z)*p**2), 5*sign, self.a + 5*u),
                     (choose(p**3), 6*sign, 6*u)]
        drift = self.grad.subs(self.g, 0)
        for polynomial, m, excitation in rows:
            with self.subTest(m=m, excitation=excitation):
                lap = sum(s.diff(polynomial, x, 2) for x in q)
                deriv = s.Matrix(3, 3, [s.diff(polynomial, x) for x in q])
                self.assert_zero(self.contract(drift, deriv) - lap/2 - excitation*polynomial)
                self.assert_zero(self.contract(self.circle, deriv) - s.I*m*polynomial)
                for field in self.colours:
                    self.assert_zero(self.contract(field, deriv))

    def test_origin_vacuum_perturbation_through_second_order(self):
        # Use only Gaussian-times-polynomial coefficients, not the non-L2 exp(-W).
        det = self.q.det()
        g = self.g
        grad0 = self.grad.subs(g, 0)
        grad_det = s.Matrix(3, 3, [s.diff(det, x) for x in self.q])
        v1 = -self.contract(grad0, grad_det)
        v2 = self.contract(grad_det, grad_det)/2
        coefficients = [s.Integer(1), det, det**2/2]

        def h0_minus_sigma(f):
            gradient = s.Matrix(3, 3, [s.diff(f, x) for x in self.q])
            laplacian = sum(s.diff(f, x, 2) for x in self.q)
            return self.contract(grad0, gradient) - laplacian/2

        self.assert_zero(h0_minus_sigma(coefficients[0]))
        self.assert_zero(h0_minus_sigma(coefficients[1]) + v1*coefficients[0])
        self.assert_zero(h0_minus_sigma(coefficients[2]) + v1*coefficients[1] + v2*coefficients[0])
        # Deleting the second-order correction must leave a real residual.
        self.assertNotEqual(s.expand(v1*coefficients[1] + v2*coefficients[0]), 0)

    def test_charge_six_bessel_pairings_by_gaussian_moments(self):
        self.check_bessel_pairings(6)

    def test_charge_five_bessel_pairings_by_gaussian_moments(self):
        self.check_bessel_pairings(5)

    def test_charge_four_partial_pairings_by_gaussian_moments(self):
        self.check_bessel_pairings(4)

    def test_charge_three_raised_axial_cost_by_gaussian_moments(self):
        self.check_bessel_pairings(3)

    def test_charge_one_raised_axial_cost_by_gaussian_moments(self):
        self.check_bessel_pairings(1)

    def check_bessel_pairings(self, charge):
        # Oscillator coordinates y = sqrt(omega) q: the Gaussian weight is exp(-|y|^2).
        y = self.q
        x = list(y)
        a = self.a
        u = 1 / a
        z = y[1, :] + s.I * y[2, :]
        def poly(value):
            return s.Poly(value, *x, domain=s.QQ_I)

        polynomial = z.dot(z)**(charge//2)
        if charge % 2:
            polynomial *= y[0, :].dot(z)
        f = poly(polynomial)
        excitation = charge*u + (a if charge % 2 else 0)
        circle_norm2 = (3 + charge)/u
        fbar = poly(s.conjugate(f.as_expr()))
        ys = [poly(v) for v in x]
        d = [f.diff(v) - p*f for v, p in zip(x, ys)]
        dbar = [fbar.diff(v) - p*fbar for v, p in zip(x, ys)]
        c = [poly(v) for v in self.circle]

        def mean(p):
            def moment(k):
                return s.Integer(0) if k % 2 else s.factorial2(k - 1)/2**(k//2)
            return s.expand(sum(coeff*s.prod(moment(k) for k in exponents)
                                for exponents, coeff in p.terms()))

        density = fbar*f
        norm = mean(density)
        weights = [w for w in self.omega for _ in range(3)]
        moments = [mean(v*v*density) / norm for v in ys]
        radial = [w*mean(fbar*v*dv)/norm for w, v, dv in zip(weights, ys, d)]
        angular = -s.I*sum(mean(fbar*v*dv) for v, dv in zip(c, d)) / norm
        sigma = 3*(a + 2*u)/2
        potential = [w*v/2 for w, v in zip(weights, moments)]
        kinetic = [w*mean(left*right)/(2*norm) for w, left, right in zip(weights, dbar, d)]
        p, k = sum(potential), sum(kinetic)
        sigma_a, sigma_b = 3*a/2, 3*u
        self.assert_zero(sum(radial[:3]) + sigma_a)
        self.assert_zero(sum(radial[3:]) + sigma_b)
        self.assert_zero(angular - charge)
        self.assert_zero(mean(density*sum((a*b for a, b in zip(ys, c)), poly(0))))
        self.assert_zero(2*p - (sigma + excitation))
        self.assert_zero(k - p)
        self.assert_zero(sum(moments[3:])/u - circle_norm2)
        self.assertEqual(s.sign((4*p*k - sigma**2 - charge**2/a**2).subs(a, s.sqrt(3))), 1)
        if charge in (1, 3, 4):
            pa, pb = sum(potential[:3]), sum(potential[3:])
            ka, kb = sum(kinetic[:3]), sum(kinetic[3:])
            axial_energy = sigma_a + (a if charge % 2 else 0)
            self.assert_zero(pa + ka - axial_energy)
            self.assert_zero(4*pa*ka - axial_energy**2)
            self.assert_zero(2*a**2*pb - circle_norm2)
            self.assertEqual(s.sign((4*pb*kb - sigma_b**2 - charge**2/a**2).subs(a, s.sqrt(3))), 1)


if __name__ == "__main__":
    unittest.main()
