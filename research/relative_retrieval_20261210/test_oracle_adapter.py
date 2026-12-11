import copy
import tempfile
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
import core as C
import evaluate_mac_oracle as E


def fixture():
    rows, labels = [], {}
    for i in range(250):
        key, opaque = f'key-{i:03}', f'np-{i:03}'
        rows.append(dict(opaque_id=opaque, source_key=key, official_key=key,
                         relevant_pids=[250] if i < 85 else []))
        labels[opaque] = dict(truth=key, truth_pos=0, pids=[i], identities=[key])
    pool = pd.DataFrame(dict(smiles=[f'key-{i:03}' for i in range(250)]+['relative'],
                             key=[f'key-{i:03}' for i in range(250)]+['relative']))
    return rows, labels, pool, {250}, {f'key-{i:03}' for i in range(265)}


class AdapterControls(unittest.TestCase):
    def test_commit_guard(self):
        import subprocess
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            here = repo/'research/relative_retrieval_20261210'
            here.mkdir(parents=True)
            for name in ('evaluate_mac_oracle.py','test_oracle_adapter.py','check_oracle_adapter.py'):
                (here/name).write_text('committed\n')
            note = repo/'docs/research/geometric-ranker-20261208/RELATIVE-RETRIEVAL-ORACLE-ADAPTER.md'
            note.parent.mkdir(parents=True); note.write_text('registered\n')
            subprocess.run(['git','init','-q'],cwd=repo,check=True)
            subprocess.run(['git','add','.'],cwd=repo,check=True)
            subprocess.run(['git','-c','user.name=Bee Rosa Davis','-c','user.email=bee_davis@alumni.brown.edu',
                            'commit','-qm','Synthetic commitment fixture'],cwd=repo,check=True)
            with patch.object(E,'HERE',here):
                self.assertEqual(len(E.committed_adapter()),40)
                (here/'evaluate_mac_oracle.py').write_text('uncommitted change\n')
                with self.assertRaises(subprocess.CalledProcessError):
                    E.committed_adapter()

    def test_identity_binding(self):
        args = fixture()
        self.assertEqual(sum(bool(x) for x in E.bind_oracle(*args, lambda x:x)), 85)
        bad = copy.deepcopy(args)
        bad[0][0]['official_key'] = 'wrong'
        with self.assertRaisesRegex(ValueError, 'official identity'):
            E.bind_oracle(*bad, lambda x:x)

    def test_source_order_and_exclusion(self):
        args = fixture()
        args[0][0]['source_key'] = 'foreign'
        with self.assertRaisesRegex(ValueError, 'source population'):
            E.bind_oracle(*args, lambda x:x)
        args = fixture()
        args[0][0]['source_key'], args[0][1]['source_key'] = args[0][1]['source_key'], args[0][0]['source_key']
        with self.assertRaisesRegex(ValueError, 'source population'):
            E.bind_oracle(*args, lambda x:x)

    def test_parent_exclusion(self):
        args = fixture()
        args[0][0]['relevant_pids'] = [0]
        with self.assertRaisesRegex(ValueError, 'parent library'):
            E.bind_oracle(*args, lambda x:x)

    def test_truth_catalog_binding(self):
        args = fixture()
        args[1]['np-000']['pids'] = [1]
        with self.assertRaisesRegex(ValueError, 'catalog identity'):
            E.bind_oracle(*args, lambda x:x)

    def test_census(self):
        args = fixture()
        args[0][0]['relevant_pids'] = []
        with self.assertRaisesRegex(ValueError, '85 feasible'):
            E.bind_oracle(*args, lambda x:x)

    def test_provenance(self):
        meta = dict(E.META, pinned_inputs={'p':'h'}, source_train_sha256='train',
                    exporter_sha256='export', lattice_source_sha256='lattice')
        E.check_metadata(meta, {'p':'h'}, 'train', 'export', 'lattice')
        for field, value in [('tau', .6), ('usable', 234), ('pinned_inputs', {'p':'wrong'}),
                             ('source_train_sha256', 'wrong'), ('exporter_sha256', 'wrong')]:
            bad = dict(meta, **{field:value})
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'provenance'):
                E.check_metadata(bad, {'p':'h'}, 'train', 'export', 'lattice')

    def test_pinned_input_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'oracle.json'; p.write_text('original')
            h = C.sha(p)
            E.check_file(p, h)
            p.write_text('modified')
            with self.assertRaisesRegex(ValueError, 'hash'):
                E.check_file(p, h)

    def test_separate_output(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            E.check_output(p/'frozen', p/'evaluation')
            with self.assertRaisesRegex(ValueError, 'separate'):
                E.check_output(p/'frozen', p/'frozen'/'evaluation')

    def test_frozen_changes_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); (p/'a').write_text('original')
            before = E.tree_hashes(p)
            E.check_unchanged(p, before)
            (p/'a').write_text('modified')
            with self.assertRaisesRegex(ValueError, 'frozen directory changed'):
                E.check_unchanged(p, before)

    def test_registered_statistics(self):
        ranked, relevant = [], []
        for i in range(250):
            pool = list(range(101)) if i != 0 else []
            ranks = {n: pool[:100] for n in E.RANK_NAMES}
            ranks['mass_only'] = list(reversed(pool))[:100]
            ranked.append(dict(pool=pool, ranks=ranks))
            relevant.append({0} if i < 85 else set())
        result, private = E.score_registered(ranked, relevant, set(range(101)))
        self.assertEqual(result['pool_queries_with_relative'], 84)
        self.assertAlmostEqual(result['methods']['predicted']['25']['mean'], 84/250)
        self.assertAlmostEqual(result['methods']['predicted']['25']['hit_rate_oracle_feasible'], 84/85)
        self.assertEqual(result['methods']['mass_only']['25']['mean'], 0)
        self.assertEqual(result['methods']['predicted']['25']['mean_parent_recall_feasible'], 84/85)
        self.assertAlmostEqual(result['methods']['random_exact']['25']['mean'], (84/250)*(25/101))
        self.assertEqual(set(result['methods']['predicted']), {'1','5','25','100'})
        idx = np.random.default_rng(20261210).integers(0,250,(10000,250))
        h = np.array([0]+[1]*84+[0]*165, float)
        expected = np.quantile(h[idx].mean(1), [.0125,.9875]).tolist()
        self.assertEqual(result['predicted_minus_at_25']['mass_only']['ci'], expected)
        self.assertFalse(result['gate_pass'])  # predicted ties all 32 random lists
        self.assertEqual(len(private['hits']['predicted'][25]), 250)
        varied = copy.deepcopy(ranked)
        for row in varied:
            for j in range(16):
                row['ranks']['random_'+str(j)] = row['ranks']['mass_only']
        other, _ = E.score_registered(varied, relevant, set(range(101)))
        self.assertAlmostEqual(other['methods']['random']['25']['mean'], 42/250)
        self.assertEqual(other['predicted_minus_at_25']['random']['ci'],
                         np.quantile((h/2)[idx].mean(1), [.0125,.9875]).tolist())
        self.assertTrue(other['gate_pass'])
        bad = copy.deepcopy(ranked); bad[1]['ranks']['predicted'] = [0]
        with self.assertRaisesRegex(ValueError, 'pool/budget'):
            E.score_registered(bad, relevant, set(range(101)))
        bad = copy.deepcopy(ranked); del bad[1]['ranks']['random_31']
        try:
            E.score_registered(bad, relevant, set(range(101)))
        except Exception as exc:
            self.assertIsInstance(exc, ValueError)
            self.assertRegex(str(exc), 'registered methods')
        else:
            self.fail('Missing registered random ranking was accepted')


if __name__ == '__main__':
    unittest.main()
