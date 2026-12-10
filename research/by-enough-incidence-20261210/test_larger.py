import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from larger import X, read_archive_polynomial, require_stage1, require_stage2_events


def event(lo, hi, kind):
    return dict(lo=lo, hi=hi, kind=kind)


class LargerControls(unittest.TestCase):
    def test_gate_receipt_required(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'stage1.json'
            with self.assertRaisesRegex(ValueError, 'Stage 1'):
                require_stage1(path)
            path.write_text('{"stage":1,"status":"PASS"}', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Stage 1'):
                require_stage1(path)

    def test_polynomial_parser_is_exact_and_restricted(self):
        src = "Add(Pow(Symbol('x', real=True), Integer(2)), Mul(Integer(-2), Symbol('s', positive=True)))"
        self.assertEqual(str(read_archive_polynomial(src)), f'{X}**2 - 2*sqrt(3)')
        with self.assertRaisesRegex(ValueError, 'unsupported'):
            read_archive_polynomial("other(Symbol('x', real=True))")

    def test_wrong_late_root_verdict_refused(self):
        events = [event('-.371581725151', '-.371581725150', 'floor_loss'),
                  event('-.008268340672', '-.008268340671', 'excited_tie'),
                  event('.129000000001', '.129000000002', 'excited_tie')]
        require_stage2_events(events)
        events[1]['kind'] = 'floor_gain'
        with self.assertRaisesRegex(ValueError, 'second'):
            require_stage2_events(events)
