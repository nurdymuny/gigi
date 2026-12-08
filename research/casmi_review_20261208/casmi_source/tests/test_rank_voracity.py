import unittest
import numpy as np
from scipy import sparse
from casmi.rank_voracity import RankProblem, rank_search, accept_move, retain_greedy, group_gain, Fit
from casmi.rank_bank import build_bank
from casmi.strong_baseline import crossfit_baseline, validate_provenance
from casmi.bit_fit import Dataset
from casmi.rank_pipeline import search_catalog,predict_catalog,retain_catalog_fit


def pairs(d, offset=None):
    d=np.asarray(d,float);x=np.empty((2*len(d),d.shape[1]));x[::2]=d/2;x[1::2]=-d/2
    return RankProblem(x,np.zeros(len(x)) if offset is None else offset,np.arange(0,len(x),2),np.arange(0,len(x),2),.001)


class RankContracts(unittest.TestCase):
    def test_derivatives_and_confusion_geometry(self):
        p=pairs([[1,2],[-1,3],[2,-1]]);t=np.array([.3,-.2]);v,g,h=p.evaluate(t)
        eps=1e-5
        for j in range(2):
            step=np.eye(2)[j]*eps
            self.assertAlmostEqual(g[j],(p.evaluate(t+step)[0]-p.evaluate(t-step)[0])/(2*eps),places=8)
            np.testing.assert_allclose(h[:,j],(p.evaluate(t+step)[1]-p.evaluate(t-step)[1])/(2*eps),atol=1e-8)
        self.assertGreater(abs(h[0,1]),.01)
        self.assertGreater(np.linalg.norm(h-p.evaluate(np.array([5.,5.]))[2]),.1)

    def test_ranking_objective_does_not_reward_shrinking_correct_margin(self):
        # Old squared-margin objective prefers atom 0: (10-1)^2 dominates (-1-1)^2.
        x=np.array([[-1.,0.],[0.,0.],[0.,1.],[0.,0.]])
        p=RankProblem(x,np.array([10.,0.,-1.,0.]),np.array([0,2]),np.array([0,2]),.001)
        result=rank_search(p,1,'forward')
        self.assertEqual(result.fit.support,(1,))
        self.assertGreater(p.scores(result.fit)[2],p.scores(result.fit)[3])

    def test_actual_loss_acceptance_refuses_bad_quadratic_proposal(self):
        p=pairs([[1.]])
        incumbent=p.fit(())
        bad=Fit((0,),np.array([-100.]),-999.)
        answer=accept_move(p,incumbent,bad)
        self.assertEqual(answer.support,())
        self.assertGreater(p.fit((0,)).coefficients[0],0)
        self.assertEqual(accept_move(p,incumbent,p.fit((0,))).support,(0,))

    def test_complementary_group_beats_single_swap_local_minimum(self):
        rng=np.random.default_rng(820)
        u=rng.normal(size=80)
        d=np.column_stack((u+.1,-u+.1,.8+rng.normal(size=80),.8+rng.normal(size=80)))
        p=pairs(d);p.penalty=1e-5
        greedy=rank_search(p,2,'forward_swap')
        answer=rank_search(p,2,'groups_only',groups=[(0,1)])
        self.assertEqual(answer.fit.support,(0,1))
        self.assertGreater(greedy.fit.loss-answer.fit.loss,.01)
        self.assertGreater(answer.work['group_trials'],0)
        backward_result=rank_search(p,2,'v2')
        self.assertEqual(backward_result.fit.support,(0,1))
        self.assertGreater(backward_result.work['backward_steps'],0)

    def test_curvature_prioritizes_complementary_group(self):
        rng=np.random.default_rng(820);u=rng.normal(size=80)
        p=pairs(np.column_stack((u+.1,-u+.1,.8+rng.normal(size=80),.8+rng.normal(size=80))))
        p.penalty=1e-5
        self.assertGreater(group_gain(p,p.fit(()),(0,1)),group_gain(p,p.fit(()),(2,3)))

    def test_forward_retention_rejects_a_worse_valid_fit(self):
        p=pairs([[2.,1.],[2.,-1.],[2.,0.]])
        greedy=p.fit((0,));bad=p.fit((1,))
        self.assertLess(greedy.loss,bad.loss)
        self.assertEqual(retain_greedy(p,greedy,bad).support,(0,))

    def test_catalog_retains_global_greedy_not_only_local_windows(self):
        rng=np.random.default_rng(91);p=pairs(np.column_stack((np.ones(32),rng.normal(size=(32,3)))))
        x=sparse.csr_matrix(p.x);bank=build_bank(x,p.offset,p.starts,p.truth,range(32))
        prepared=RankProblem(bank.materialize(x,range(4)),p.offset,p.starts,p.truth,.001)
        good=prepared.fit((0,));bad=prepared.fit((1,))
        self.assertLess(good.loss,bad.loss)
        kept=retain_catalog_fit(x,p.offset,p.starts,p.truth,bank,.001,good,bad)
        self.assertEqual(kept.support,(0,))

    def test_swaps_repair_a_planted_greedy_choice(self):
        rng=np.random.default_rng(19);p=pairs(rng.normal(size=(24,6))+rng.normal(size=6)*.4)
        greedy=rank_search(p,2,'forward');polished=rank_search(p,2,'forward_swap')
        self.assertEqual(greedy.fit.support,(0,2));self.assertEqual(polished.fit.support,(2,5))
        self.assertGreater(greedy.fit.loss-polished.fit.loss,.02)

    def test_work_exhaustion_reports_partial_coverage(self):
        rng=np.random.default_rng(8);p=pairs(rng.normal(size=(32,8)))
        p.offset=np.tile([.7,-.2],32)
        bank=build_bank(sparse.csr_matrix(p.x),p.offset,p.starts,p.truth,range(32))
        result=search_catalog(sparse.csr_matrix(p.x),p.offset,p.starts,p.truth,bank,block_width=4,max_blocks=1,max_fits=1000)
        self.assertFalse(result.complete);self.assertLess(len(result.visited_coordinates),8)
        self.assertEqual(result.blocks_visited,1)
        self.assertLessEqual(result.fit.loss,p.fit(()).loss+1e-12)
        np.testing.assert_array_equal(predict_catalog(bank,sparse.csr_matrix(p.x),p.offset,Fit((),np.zeros(0),0)),p.offset)
        limited=pairs([[1.,0.],[1.,0.]]);limited.max_fits=2
        self.assertFalse(rank_search(limited,1,'v2').complete)
        self.assertLessEqual(limited.work['fits'],2)

    def test_greedy_safeguard_and_null(self):
        p=pairs([[0.,1.],[0.,-1.]]);answer=rank_search(p,1,'v2')
        self.assertEqual(answer.fit.support,())
        p=pairs([[1.,0.],[1.,0.]])
        greedy=rank_search(p,1,'forward');answer=rank_search(p,1,'v2')
        self.assertLessEqual(answer.fit.loss,greedy.fit.loss+1e-12)
        self.assertEqual(answer.fit.support,(0,))

    def test_full_catalog_folds_before_bounded_blocks(self):
        rng=np.random.default_rng(5);common=rng.normal(size=40);contrast=rng.normal(size=40)
        d=np.column_stack((common+.01*contrast,rng.normal(size=(40,6)),common-.01*contrast))
        p=pairs(d);bank=build_bank(sparse.csr_matrix(p.x),p.offset,p.starts,p.truth,range(40),max_pairs=4)
        paired=[g for g in bank.pairs if set(g['columns'])=={0,7}]
        self.assertEqual(len(paired),1)
        blocks=bank.blocks(4)
        self.assertEqual(sorted(j for block in blocks for j in block),list(range(8)))
        self.assertTrue(any(0 in block and 7 in block for block in blocks))
        z=bank.materialize(sparse.csr_matrix(p.x),range(8))
        np.testing.assert_allclose(bank.inverse(z),p.x,atol=1e-12)
        target=p.x[:,0]/bank.scale[0]-p.x[:,7]/bank.scale[7]
        self.assertLess(np.linalg.norm(z[:,7]*np.sqrt(2)-target),1e-10)

    def test_bank_ignores_heldout_rows_and_keeps_feature_identity(self):
        rng=np.random.default_rng(8);d=rng.normal(size=(40,4));d[:,3]=d[:,0]+.001*d[:,1]
        p=pairs(d);ids=list(range(30));bank=build_bank(sparse.csr_matrix(p.x),p.offset,p.starts,p.truth,ids)
        changed=p.x.copy();changed[60:]*=1e6
        other=build_bank(sparse.csr_matrix(changed),p.offset,p.starts,p.truth,ids)
        self.assertEqual(bank.pairs,other.pairs);np.testing.assert_array_equal(bank.scale,other.scale)
        with self.assertRaisesRegex(ValueError,'feature'):
            bank.materialize(sparse.csr_matrix(p.x),[0],feature_ids=list(reversed(range(4))))

    def test_pre_screen_contrast_repairs_ranking_across_blocks(self):
        rng=np.random.default_rng(42);u=rng.normal(size=64)
        p=pairs(np.column_stack((u+.1,rng.normal(size=(64,6)),-u+.1)))
        x=sparse.csr_matrix(p.x);bank=build_bank(x,p.offset,p.starts,p.truth,range(64))
        raw=rank_search(p,1,'forward')
        folded=search_catalog(x,p.offset,p.starts,p.truth,bank,budget=1,method='v2',penalty=.001,block_width=4)
        self.assertTrue(folded.complete)
        self.assertEqual(folded.fit.support,(7,))
        scores=predict_catalog(bank,x,p.offset,folded.fit)
        self.assertTrue(np.all(scores[::2]>scores[1::2]))
        self.assertGreater(raw.fit.loss-folded.fit.loss,.2)

    def test_crossfit_baseline_and_zero_correction(self):
        rng=np.random.default_rng(7);groups=[dict(key=str(i),candidates=[str(i),'no']) for i in range(24)]
        data=Dataset(groups,[2]*24,np.tile([.1,0.],24));x=sparse.csr_matrix(rng.normal(size=(48,8)))
        baseline=crossfit_baseline(data,x,list(range(18)),list(range(18,24)),folds=3,penalties=(.1,))
        validate_provenance(baseline.provenance,set(range(18)),set(range(18,24)))
        self.assertTrue(np.isfinite(baseline.training_scores[data.rows(range(18))]).all())
        self.assertTrue(np.isnan(baseline.training_scores[data.rows(range(18,24))]).all())
        held=baseline.external_scores[data.rows(range(18,24))]
        p=RankProblem(np.zeros((12,1)),held,np.arange(0,12,2),np.arange(0,12,2),.1)
        np.testing.assert_array_equal(p.scores(p.fit(())),held)
        leaked=[dict(fit_ids=list(range(18)),predicted_ids=list(range(18)),kind='oof')]
        with self.assertRaisesRegex(ValueError,'overlap'):
            validate_provenance(leaked,set(range(18)),set())
        predicted=baseline.provenance[0]['predicted_ids']
        for i in predicted:data.groups[i]['candidates'].reverse()
        changed=crossfit_baseline(data,x,list(range(18)),list(range(18,24)),folds=3,penalties=(.1,))
        np.testing.assert_array_equal(baseline.training_scores[data.rows(predicted)],changed.training_scores[data.rows(predicted)])


if __name__=='__main__':unittest.main()
