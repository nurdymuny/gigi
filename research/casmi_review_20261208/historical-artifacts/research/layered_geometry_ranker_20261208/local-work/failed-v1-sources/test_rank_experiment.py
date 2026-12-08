"""Integration gates for frozen roles, exact fallback, and complete evaluation."""
import unittest
from types import SimpleNamespace
import numpy as np
import rank_experiment as run


class ExperimentContract(unittest.TestCase):
    def data(self):
        return SimpleNamespace(groups=[dict(key='a',candidates=['a','b']),dict(key='z',candidates=['c','d']),dict(key='e',candidates=[])],
                               starts=np.array([0,2,4,4]),lengths=np.array([2,2,0]))

    def test_zero_wins_exact_validation_tie(self):
        self.assertEqual(run.choose_epoch({0:.5,1:.5,2:.49,4:.5}),0)
        self.assertEqual(run.choose_epoch({0:.5,1:.6,2:.6,4:.58}),1)

    def test_nonfinite_or_unregistered_epoch_refused(self):
        for values in ({0:.5,1:float('nan')},{1:.5},{0:.4,3:.5}):
            with self.assertRaises(ValueError):run.choose_epoch(values)

    def test_nested_roles_are_exact(self):
        good={'inner':dict(training_ids=[0,1],external_ids=[2]),'outer':dict(training_ids=[0,1,2],external_ids=[3])}
        run.check_roles(good,4)
        broken={'inner':dict(training_ids=[0,3],external_ids=[2]),'outer':good['outer']}
        with self.assertRaises(ValueError):run.check_roles(broken,4)
        broken={'inner':dict(training_ids=[0,1],external_ids=[1,2]),'outer':good['outer']}
        with self.assertRaises(ValueError):run.check_roles(broken,4)

    def test_zero_uses_exact_reference_scores(self):
        reference=np.array([1.,2.,np.nan,np.nan]);candidate=reference.copy();candidate[:2]+=.00001
        actual=run.exact_fallback(0,candidate,reference,np.array([0,1]))
        np.testing.assert_array_equal(actual[:2],reference[:2])
        np.testing.assert_array_equal(run.exact_fallback(1,candidate,reference,np.array([0,1]))[:2],candidate[:2])

    def test_score_and_true_rank_motion_are_distinct(self):
        data=self.data();base=np.array([3.,2.,1.,0.]);shift=np.array([3.1,2.2,0.,1.])
        report=run.movement(data,base,shift)
        self.assertEqual(report['changed_score_queries'],2)
        self.assertEqual(report['changed_full_orders'],1)
        self.assertEqual(report['changed_true_ranks'],0)
        shift[:2]=[2.,3.]
        report=run.movement(data,base,shift)
        self.assertEqual(report['changed_true_ranks'],1)
        self.assertEqual(report['worse_rr'],1)

    def test_missing_answer_and_empty_query_remain_in_denominator(self):
        result=run.metrics(self.data(),np.array([3.,2.,1.,0.]),[0,1,2])
        self.assertEqual(result['mrr'],1/3)
        self.assertEqual(result['rr'],[1.,0.,0.])

    def test_external_partition_must_cover_each_query_once(self):
        run.check_partition([[0,2],[1]],3)
        for partition in ([[0,1],[1,2]],[[0],[1]],[[0,1],[3]]):
            with self.assertRaises(ValueError):run.check_partition(partition,3)

    def test_binding_refuses_a_changed_input(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'x';path.write_text('original')
            binding={str(path):run.sha(path)};run.check_bindings(binding)
            path.write_text('changed')
            with self.assertRaises(ValueError):run.check_bindings(binding)

    def test_joint_tensor_and_receipt_replacement_cannot_escape_census(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory);(folder/'queries').mkdir()
            path=folder/'queries/0000.npz';path.write_bytes(b'original tensor')
            record=dict(index=0,tensor_sha256=run.sha(path));run.write(path.with_suffix('.json'),record)
            loader=run.census_loader(folder,[record],lambda qi,directory: 'verified')
            self.assertEqual(loader(0),'verified')
            path.write_bytes(b'replaced tensor')
            run.write(path.with_suffix('.json'),dict(index=0,tensor_sha256=run.sha(path)))
            with self.assertRaises(ValueError):loader(0)

    def test_resume_cannot_change_roles_or_selected_epoch(self):
        roles=dict(training_ids=[0,1],external_ids=[2])
        good=dict(freeze_sha256='hash',training_ids=[0,1],validation_ids=[2],
                  validation_mrr={'0':.5,'1':.6,'2':.59,'4':.58},selected_epoch=1)
        run.check_inner_resume(good,roles,'hash')
        for changed in (dict(selected_epoch=3),dict(selected_epoch=2),dict(training_ids=[0,2]),dict(validation_ids=[1])):
            with self.assertRaises(ValueError):run.check_inner_resume(dict(good,**changed),roles,'hash')

    def test_method_and_fold_cannot_be_relabelled_on_resume(self):
        good=dict(fold=2,method='greedy')
        run.check_run_identity(good,2,'greedy')
        with self.assertRaises(ValueError):run.check_run_identity(good,2,'voracity')
        with self.assertRaises(ValueError):run.check_run_identity(good,1,'greedy')


if __name__=='__main__':unittest.main()
