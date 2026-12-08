"""Planted head, mask and leakage controls; no real measurements are opened."""
import unittest
import numpy as np

from rank import (Dataset, candidate_matrix, shared_mask, center_and_scale,
                  fit_rank, predict_saved, choose, validate_partition,
                  validate_common_parity, validate_layout, evaluate_full_candidates,
                  validate_query_arrays)


def planted():
    groups = [dict(key=f'true{i}', candidates=[f'wrong{i}', f'true{i}']) for i in range(24)]
    data = Dataset(groups, [2]*24, np.zeros(48))
    rich = np.zeros((48,38)); joint = np.tile([0.,1.],24)
    return data,rich,joint


class RankTests(unittest.TestCase):
    def test_failed_certificate_disables_every_method_scalar(self):
        record=dict(candidates=3,eligible=True,pair_count=1,certified_all=False,joint_available=False)
        arrays={m:np.array([.1,.2,0.]) for m in ('greedy','voracity','milp','separable','unlinked')}
        arrays['greedy'][1]=arrays['voracity'][1]=0.
        arrays.update(certified=np.array([True,False,False]),attempted=np.array([True,True,False]))
        self.assertFalse(validate_query_arrays(record,arrays,True))
        rich=np.ones((3,38))
        for m in ('greedy','voracity','milp','separable','unlinked'):
            x=candidate_matrix(rich,arrays[m],np.zeros(3,bool),'joint')
            np.testing.assert_array_equal(x[:,38],np.zeros(3))
            np.testing.assert_array_equal(x[:,:38],rich)

    def test_certificate_claim_cannot_disagree_with_candidates(self):
        record=dict(candidates=2,eligible=True,pair_count=1,certified_all=True,joint_available=True)
        arrays={m:np.array([.1,.2]) for m in ('greedy','voracity','milp','separable','unlinked')}
        arrays['greedy'][1]=arrays['voracity'][1]=0.
        arrays.update(certified=np.array([True,False]),attempted=np.array([True,True]))
        with self.assertRaisesRegex(ValueError,'certif'):validate_query_arrays(record,arrays,True)

    def test_ineligible_has_no_claimed_attempts(self):
        record=dict(candidates=2,eligible=False,pair_count=0,certified_all=False,joint_available=False)
        arrays={m:np.zeros(2) for m in ('greedy','voracity','milp','separable','unlinked')}
        arrays['separable'][:]=.4;arrays['unlinked'][:]=.3
        arrays.update(certified=np.zeros(2,bool),attempted=np.zeros(2,bool))
        self.assertFalse(validate_query_arrays(record,arrays,True))
        arrays['attempted'][0]=True
        with self.assertRaisesRegex(ValueError,'ineligible'):validate_query_arrays(record,arrays,True)

    def test_attempts_stop_after_failed_certificate(self):
        record=dict(candidates=3,eligible=True,pair_count=1,certified_all=False,joint_available=False)
        arrays={m:np.array([.1,.2,.3]) for m in ('greedy','voracity','milp','separable','unlinked')}
        arrays['greedy'][1]=arrays['voracity'][1]=0.
        arrays.update(certified=np.array([True,False,True]),attempted=np.array([True,True,True]))
        with self.assertRaisesRegex(ValueError,'after'):validate_query_arrays(record,arrays,True)

    def test_uncertified_candidate_cannot_claim_heuristic_score(self):
        record=dict(candidates=2,eligible=True,pair_count=1,certified_all=False,joint_available=False)
        arrays={m:np.array([.1,0.]) for m in ('greedy','voracity','milp','separable','unlinked')}
        arrays.update(certified=np.array([True,False]),attempted=np.array([True,True]))
        self.assertFalse(validate_query_arrays(record,arrays,True))
        arrays['greedy'][1]=.2
        with self.assertRaisesRegex(ValueError,'heuristic'):validate_query_arrays(record,arrays,True)

    def test_joint_optimized_score_reaches_ranking(self):
        data,rich,joint=planted()
        x=candidate_matrix(rich,joint,np.ones(48,bool),'joint')
        fitted=fit_rank(data,x,data.baseline,list(range(16)),list(range(16,24)),[True]*24,.1)
        for i in range(16,24):self.assertGreater(fitted['scores'][2*i+1],fitted['scores'][2*i]+.1)
        base=fit_rank(data,candidate_matrix(rich,joint,np.ones(48,bool),'common'),data.baseline,
                      list(range(16)),list(range(16,24)),[True]*24,.1)
        np.testing.assert_array_equal(base['scores'][32:],np.zeros(16))

    def test_common_baseline_excludes_new_score(self):
        _,rich,joint=planted();rich[:,0]=np.arange(48.)
        np.testing.assert_array_equal(candidate_matrix(rich,joint*100,np.ones(48,bool),'common'),rich)
        actual=candidate_matrix(rich,joint,np.ones(48,bool),'joint')
        np.testing.assert_array_equal(actual[:,:38],rich)
        np.testing.assert_array_equal(actual[:,38],joint)

    def test_unavailable_joint_masks_only_scalar(self):
        _,rich,joint=planted();rich[:,0]=np.arange(48.)
        mask=np.ones(48,bool);mask[-2:]=False
        actual=candidate_matrix(rich,joint,mask,'joint')
        np.testing.assert_array_equal(actual[-2:,:38],rich[-2:])
        np.testing.assert_array_equal(actual[-2:,38],np.zeros(2))
        self.assertEqual(actual[-3,38],1.)

    def test_common_mask_requires_every_candidate_certified(self):
        actual=shared_mask([True]*4,[1,1,1,1],[True,False,True,True])
        np.testing.assert_array_equal(actual,[True,False,True,True])

    def test_common_mask_requires_old_evidence_and_actual_cross_pair(self):
        actual=shared_mask([True,False,True],[1,2,0],[True]*3)
        np.testing.assert_array_equal(actual,[True,False,False])

    def test_joint_mask_does_not_disable_common_rich_correction(self):
        data,rich,joint=planted();rich[:,0]=joint
        mask=np.ones(48,bool);mask[-2:]=False
        x=candidate_matrix(rich,joint,mask,'joint')
        fitted=fit_rank(data,x,data.baseline,list(range(16)),list(range(16,24)),[True]*24,.1)
        self.assertGreater(fitted['scores'][-1],fitted['scores'][-2]+.1)

    def test_old_unavailable_keeps_exact_b0(self):
        data,rich,joint=planted();rich[:,0]=joint
        x=candidate_matrix(rich,joint,np.ones(48,bool),'joint')
        baseline=np.tile([.11,-.03],24)
        fitted=fit_rank(data,x,baseline,list(range(16)),list(range(16,24)),[True]*23+[False],.1)
        np.testing.assert_array_equal(fitted['scores'][-2:],baseline[-2:])

    def test_training_only_scaling(self):
        data,rich,joint=planted();x=candidate_matrix(rich,joint,np.ones(48,bool),'joint')
        old=center_and_scale(data,x,list(range(16)),[True]*24)[1]
        x[32:]*=1e6
        np.testing.assert_array_equal(old,center_and_scale(data,x,list(range(16)),[True]*24)[1])

    def test_partition_refuses_fresh(self):
        with self.assertRaisesRegex(ValueError,'fresh identity'):
            validate_partition(['a','b'],['sealed'],['a'],['sealed'])

    def test_partition_refuses_overlap(self):
        with self.assertRaisesRegex(ValueError,'overlap'):
            validate_partition(['a','b'],['b'],['a'],[])

    def test_fit_refuses_overlap(self):
        data,rich,joint=planted()
        with self.assertRaisesRegex(ValueError,'overlap'):
            fit_rank(data,candidate_matrix(rich,joint,np.ones(48,bool),'joint'),data.baseline,[0,1],[1],[True]*24,.1)

    def test_common_parity_checks_scores_and_choices(self):
        archived=dict(scores=dict(baseline={'x':.5},milp_rich={'x':1.}),choices=dict(milp_rich=dict(zero=False,penalty=.1,mrr=.8,kappa=.5)))
        good=dict(scores=dict(baseline={'x':.5},common_rich={'x':1.}),choices=dict(common_rich=dict(archived['choices']['milp_rich'])))
        validate_common_parity(good,archived)
        bad=dict(scores=dict(good['scores'],common_rich={'x':.5}),choices=good['choices'])
        with self.assertRaisesRegex(ValueError,'common rich'):validate_common_parity(bad,archived)
        bad=dict(scores=good['scores'],choices=dict(common_rich=dict(zero=True,mrr=.8)))
        with self.assertRaisesRegex(ValueError,'common rich'):validate_common_parity(bad,archived)

    def test_zero_choice_wins_tie(self):
        self.assertTrue(choose([dict(zero=False,mrr=.7,penalty=10),dict(zero=True,mrr=.7)])['zero'])

    def test_nonzero_tie_prefers_stronger_penalty(self):
        self.assertEqual(choose([dict(zero=False,mrr=.7,penalty=.1),dict(zero=False,mrr=.7,penalty=10)])['penalty'],10)

    def test_cannot_drop_candidate(self):
        data,rich,joint=planted()
        malformed=Dataset(data.groups,[2]*23+[1],np.zeros(47))
        with self.assertRaisesRegex(ValueError,'candidate'):validate_layout(malformed,np.zeros((47,39)),[True]*24)

    def test_rank_26_gets_zero(self):
        candidates=[f'c{i}' for i in range(25)]+['truth']
        data=Dataset([dict(key='truth',candidates=candidates)],[26],np.zeros(26))
        self.assertEqual(evaluate_full_candidates(data,np.arange(26.,0.,-1),[0]),{'truth':0.})

    def test_nonfinite_scalar_refused(self):
        _,rich,joint=planted();joint[0]=np.nan
        with self.assertRaisesRegex(ValueError,'finite'):candidate_matrix(rich,joint,np.ones(48,bool),'joint')

    def test_fortran_replay_is_exact(self):
        data,rich,joint=planted()
        x=np.asfortranarray(candidate_matrix(rich,joint,np.ones(48,bool),'joint'))
        x[:,2:7]=np.random.default_rng(627).normal(size=(48,5))
        f=fit_rank(data,x,data.baseline,list(range(16)),list(range(16,24)),[True]*24,.1)
        r=predict_saved(data,x,data.baseline,list(range(16,24)),[True]*24,dict(zero=False,scale=f['scale'],coefficients=f['coefficients']))
        np.testing.assert_array_equal(r[32:],f['scores'][32:])


if __name__=='__main__':unittest.main()
