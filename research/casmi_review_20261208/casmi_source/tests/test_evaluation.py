import unittest
from casmi.evaluation import molecule_scores,assign_split,assert_disjoint,assert_no_spectrum_overlap,candidate_recall,paired_interval

class EvaluationTests(unittest.TestCase):
    def test_rank_and_cutoff(self):
        s=molecule_scores({'a':'truth','b':'truth','c':'truth','d':'truth'}, {'a':['truth'],'b':['wrong','truth'],'c':['wrong']*25+['truth'],'d':['wrong']*24+['truth']})
        self.assertEqual(s,{'a':1.,'b':.5,'c':0.,'d':1/25})
    def test_duplicate_guesses_do_not_improve_rank(self):
        self.assertEqual(molecule_scores({'a':'truth'},{'a':['wrong','wrong','truth']})['a'],1/3)
    def test_missing_or_extra_molecules_refused(self):
        with self.assertRaisesRegex(ValueError,'molecule'):molecule_scores({'a':'truth'}, {})
        with self.assertRaisesRegex(ValueError,'molecule'):molecule_scores({'a':'truth'}, {'a':[],'b':[]})
        with self.assertRaisesRegex(ValueError,'empty'):molecule_scores({}, {})
    def test_grouped_splits_stable_and_nonempty(self):
        groups=[f'molecule-{i}' for i in range(500)]
        splits={g:assign_split(g) for g in groups}
        self.assertEqual(set(splits.values()),{'train','validation','test'})
        self.assertEqual(splits,{g:assign_split(g) for g in reversed(groups)})
        self.assertEqual([assign_split('same') for _ in range(9)],[assign_split('same')]*9)
    def test_molecule_leakage_refused(self):
        assert_disjoint({'train':['a'],'validation':['b'],'test':['c']})
        with self.assertRaisesRegex(ValueError,'overlap'):assert_disjoint({'train':['a'],'test':['a']})
    def test_spectrum_leakage_refused(self):
        assert_no_spectrum_overlap({'ref-hash'},{'query-hash'})
        with self.assertRaisesRegex(ValueError,'spectrum'):assert_no_spectrum_overlap({'shared'},{'shared'})
    def test_candidate_generation_failures_stay_in_denominator(self):
        self.assertEqual(candidate_recall({'a':'x','b':'y'},{'a':['x'],'b':['other']}),.5)
        self.assertEqual(molecule_scores({'a':'x','b':'y'},{'a':['x'],'b':['other']}),{'a':1.,'b':0.})
    def test_paired_bootstrap_is_by_molecule(self):
        first={'a':1.,'b':.5,'c':.5};second={'a':.5,'b':0.,'c':0.}
        r=paired_interval(first,second)
        self.assertEqual(r['difference'],.5);self.assertEqual(r['interval'],[.5,.5]);self.assertEqual(r['molecules'],3)
        with self.assertRaisesRegex(ValueError,'molecule'):paired_interval(first,{'a':0.})

if __name__=='__main__':unittest.main()
