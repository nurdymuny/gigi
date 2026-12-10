import unittest
import tempfile
from pathlib import Path
import numpy as np
import core as C


class Controls(unittest.TestCase):
    def test_no_answer_fields(self):
        q = dict(opaque_id='q', neutral_masses=[100.], fingerprint_logits=[2., -2.])
        np.testing.assert_allclose(C.predicted_scores(q, [[1, 0], [0, 1]]), [2., -2.])
        for extra in ('true_formula', 'true_fingerprint', 'smiles'):
            with self.assertRaisesRegex(ValueError, 'query boundary'):
                C.predicted_scores(dict(q, **{extra: 'answer'}), [[1, 0], [0, 1]])

    def test_fingerprint_effect(self):
        q = dict(opaque_id='q', neutral_masses=[100.], fingerprint_logits=[2., -2.])
        self.assertEqual(C.order([7, 9], C.predicted_scores(q, [[1, 0], [0, 1]])).tolist(), [7, 9])
        q['fingerprint_logits'] = [-2., 2.]
        self.assertEqual(C.order([7, 9], C.predicted_scores(q, [[1, 0], [0, 1]])).tolist(), [9, 7])

    def test_library_exclusion(self):
        np.testing.assert_array_equal(C.library_ids([1, 1, 2, 1], ['a', 'np', 'c', 'd'], {'np'}), [0, 3])

    def test_mass_shifts(self):
        mass = np.array([84., 100., 116., 130.])
        ids, err = C.mass_pool(mass, [100.], [-16., 16.])
        np.testing.assert_array_equal(ids, [0, 2])
        np.testing.assert_allclose(err, [0., 0.])
        rng = np.random.default_rng(1)
        mass = np.sort(np.r_[rng.uniform(80, 120, 500), 84.0004, 115.9995])
        ids, err = C.mass_pool(mass, [100.], [-16., 16.])
        brute = np.min(np.abs(mass[:, None] - np.array([116., 84.])), axis=1)/100.*1e6
        np.testing.assert_array_equal(ids, np.flatnonzero(brute <= 10.))
        np.testing.assert_allclose(err, brute[ids])

    def test_charge_and_availability(self):
        table = {'two': (1, 2, 2., 1), 'dimer': (2, 1, 1., 1)}
        rows = [dict(precursor_mz=51., adduct='two', ionization_mode='positive'),
                dict(precursor_mz=201., adduct='dimer', ionization_mode='positive'),
                dict(precursor_mz=100., adduct='unknown', ionization_mode='positive'),
                dict(precursor_mz=51., adduct='two', ionization_mode='negative')]
        m, skip = C.neutral_masses(rows, table)
        np.testing.assert_allclose(m, [100., 100.])
        self.assertEqual(skip, {'unknown_adduct': 1, 'polarity_mismatch': 1})

    def test_view_binding(self):
        groups = [dict(opaque_id='a', start=0, singles=1, merges=1), dict(opaque_id='b', start=2, singles=1, merges=1)]
        C.validate_views(groups, ['a', 'a', 'b', 'b'], np.ones((4, 2)), np.ones((4, 10)))
        with self.assertRaisesRegex(ValueError, 'view binding'):
            C.validate_views(groups, ['b', 'b', 'a', 'a'], np.ones((4, 2)), np.ones((4, 10)))

    def test_hash_and_freeze(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'artifact'; p.write_text('original')
            h = C.sha(p); C.verify(p, h)
            p.write_text('changed')
            with self.assertRaisesRegex(ValueError, 'hash'):
                C.verify(p, h)
            with self.assertRaisesRegex(ValueError, 'freeze'):
                C.verify_freeze(Path(d))

    def test_freeze_tampering(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d); artifact = folder/'scores.json'; artifact.write_text('original')
            C.write_json(folder/'FREEZE.json', dict(evaluated=False, files={'scores.json': C.sha(artifact)}))
            C.verify_freeze(folder)
            artifact.write_text('changed')
            with self.assertRaisesRegex(ValueError, 'hash'):
                C.verify_freeze(folder)

    def test_common_pool_budget(self):
        C.validate_ranking([2, 4], [4, 2], 2)
        for ranking in ([2, 7], [2, 2], [2]):
            with self.assertRaisesRegex(ValueError, 'pool/budget'):
                C.validate_ranking([2, 4], ranking, 2)

    def test_soft_tanimoto_and_ties(self):
        np.testing.assert_allclose(C.soft_tanimoto([[1, 0], [1, 1]], [0., 0.]), [1/3, 1/2])
        np.testing.assert_array_equal(C.order([9, 2, 4], [1., 1., 0.]), [2, 9, 4])
        np.testing.assert_array_equal(C.order([4, 9, 2], [0., 1., 1.]), [2, 9, 4])

    def test_empty_and_random(self):
        self.assertEqual(C.hit([], {1}, 25), 0.)
        self.assertEqual(C.random_hit_probability(10, 0, 5), 0.)
        self.assertEqual(C.random_hit_probability(10, 2, 10), 1.)
        self.assertAlmostEqual(C.random_hit_probability(10, 2, 1), .2)
        C.validate_ranking([], [], 25)

    def test_planted_pipeline(self):
        # Query-self entry is forbidden even though its fingerprint is perfect.
        lib = C.library_ids([1, 1, 1, 1], ['self', 'relative', 'decoy', 'other'], {'self'})
        masses = np.array([84., 84., 84.0003, 120.])
        local, errors = C.mass_pool(masses[lib], [100.], [16.])
        pool = lib[local]
        f = np.array([[1, 0, 1], [0, 1, 0]])
        q = dict(opaque_id='toy', neutral_masses=[100.], fingerprint_logits=[3., -3., 3.])
        ranked = C.rank_methods(pool, f, errors, q, [3., -3., 3.], [-3., 3., -3.], 0, budget=1)
        self.assertEqual(ranked['predicted'], [1])
        self.assertEqual(ranked['soft_tanimoto'], [1])
        self.assertEqual(ranked['mismatched'], [2])
        self.assertEqual(C.hit(ranked['predicted'], {1}, 1), 1.)
        self.assertEqual(C.hit(ranked['mismatched'], {1}, 1), 0.)
        self.assertEqual(len(ranked), 36)

    def test_actual_file_boundary(self):
        # A fresh process installs the same audit hook as the production runner.
        import subprocess, sys
        code = "import run; run.protect_files(); open('np_lists.json', 'w')"
        with tempfile.TemporaryDirectory() as d:
            import os
            env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parent))
            p = subprocess.run([sys.executable, '-c', code], cwd=d, env=env, capture_output=True, text=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn('PermissionError: prohibited', p.stderr)

    def test_holdout_file_boundary(self):
        import subprocess, sys, os
        code = "import run; run.protect_files(True); open('sealed-reservation.json', 'w')"
        with tempfile.TemporaryDirectory() as d:
            env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parent))
            p = subprocess.run([sys.executable, '-c', code], cwd=d, env=env, capture_output=True, text=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn('PermissionError: prohibited', p.stderr)


if __name__ == '__main__':
    unittest.main()
