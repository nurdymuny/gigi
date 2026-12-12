"""Planted AN1 amendment tests; no real spectra, identities, labels or assets."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import pandas as pd
from rdkit import Chem
import an1_core as C


def fixture(two_parents=False):
    ch = C.Channel.__new__(C.Channel)
    ch.lib = np.arange(2 if two_parents else 1)
    ch.lib_mass = np.full(len(ch.lib), 100. - C.MASS['O'])
    ch.fp = np.array([[128], [64]] if two_parents else [[128]], dtype=np.uint8)
    ch.nbits = 2 if two_parents else 1
    ch.pool = pd.DataFrame({'smiles': ['C', 'CC'][:len(ch.lib)]})
    adducts = {'pos': (1, 1, 1., 1), 'double': (2, 2, 2., 1)}
    ch.helpers = SimpleNamespace(
        chem=SimpleNamespace(ADDUCTS=adducts, standardize_smiles=lambda s: s,
                             mol_props=lambda s: ('fixture', 100.)),
        canonicalize=lambda s: s)
    class Reaction:
        def RunReactants(self, reactants):
            if two_parents:
                return [(reactants[0],)]
            return [(Chem.MolFromSmiles('C' * n),) for n in range(1, 52)]
    ch.rx = {'hydroxylation': [Reaction()]}
    return ch


def group(mode='positive'):
    return SimpleNamespace(start=0, singles=2, merges=1, rows=[
        {'precursor_mz': 101., 'adduct': 'pos', 'ionization_mode': mode}])


class CorrectedTests(unittest.TestCase):
    def test_merged_parent_order(self):
        ch = fixture(True)
        z = np.array([[10., 0.], [10., 0.], [0., 10.]])
        with patch.dict(C.OPS, {'hydroxylation': C.OPS['hydroxylation']}, clear=True):
            products, _ = ch.generate_for_group(group(), z, [])
        self.assertEqual([p['parent'] for p in products], [1, 0])

    def test_polarity_rejected_and_counted(self):
        ch = fixture()
        z = np.ones((3, 1))
        with patch.dict(C.OPS, {'hydroxylation': C.OPS['hydroxylation']}, clear=True):
            products, skipped = ch.generate_for_group(group('negative'), z, [])
        self.assertEqual(products, [])
        self.assertEqual(skipped, {'polarity_mismatch': 1})

    def test_unknown_and_charge_multiplicity(self):
        rows = [dict(precursor_mz=101., adduct='pos', ionization_mode='?'),
                dict(precursor_mz=101., adduct='unknown', ionization_mode='positive'),
                dict(precursor_mz=101., adduct='double', ionization_mode='positive')]
        masses, skipped = C.neutral_masses(rows, fixture().helpers.chem.ADDUCTS)
        np.testing.assert_array_equal(masses, [100.])
        self.assertEqual(skipped, {'unknown_polarity': 1, 'unknown_adduct': 1})

    def test_independent_arm_cap(self):
        ch = fixture()
        with patch.dict(C.OPS, {'hydroxylation': C.OPS['hydroxylation']}, clear=True):
            left, right = C.generate_arms(ch, group(), np.ones((3, 1)), [], ['C'])
        self.assertEqual(len(left[0]), 50)
        self.assertEqual(len(right[0]), 50)
        self.assertEqual(right[0][-1]['identity'], 'C' * 51)
        self.assertNotIn('C', [p['identity'] for p in right[0]])

    def test_no_mass_no_products(self):
        ch = fixture()
        products, skipped = ch.generate_for_group(group('?'), np.ones((3, 1)), [])
        self.assertEqual(products, [])
        self.assertEqual(skipped, {'unknown_polarity': 1})

    def test_invalid_views_refused(self):
        with self.assertRaises(ValueError):
            C.merged_logits(group(), np.ones((2, 1)))


if __name__ == '__main__':
    unittest.main()
