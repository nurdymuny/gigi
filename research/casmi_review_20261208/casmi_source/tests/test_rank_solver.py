import unittest
from unittest.mock import patch
from types import SimpleNamespace
import numpy as np
from casmi.rank_certified import RankProblem,solve_support
from casmi.rank_voracity import RankProblem as Original


class SolverContracts(unittest.TestCase):
    def fixture(self):
        rng=np.random.default_rng(11);x=rng.normal(size=(32,3));offset=rng.normal(size=32)
        return RankProblem(x,offset,np.arange(0,32,2),np.arange(0,32,2),.1)

    def test_same_objective_and_derivatives(self):
        p=self.fixture();old=Original(p.x,p.offset,p.starts,p.truth,p.penalty);theta=np.array([.3,-.2,.1])
        a,g,h=p.evaluate(theta);b,bg,bh=old.evaluate(theta)
        self.assertAlmostEqual(a,b,places=12);np.testing.assert_allclose(g,bg,atol=1e-12);np.testing.assert_allclose(h,bh,atol=1e-12)
        for j in range(3):
            step=np.eye(3)[j]*1e-5
            self.assertAlmostEqual(g[j],(p.evaluate(theta+step)[0]-p.evaluate(theta-step)[0])/2e-5,places=8)
            np.testing.assert_allclose(h[:,j],(p.evaluate(theta+step)[1]-p.evaluate(theta-step)[1])/2e-5,atol=1e-8)

    def test_false_optimizer_success_is_refused_without_newton(self):
        p=self.fixture();fake=SimpleNamespace(x=np.zeros(3),success=True,message='pretend success',nit=0)
        with patch('casmi.rank_certified.minimize',return_value=fake):
            with self.assertRaisesRegex(ValueError,'stationarity'):
                solve_support(p,(0,1,2),newton_steps=0)

    def test_failed_optimizer_is_repaired_by_newton(self):
        p=self.fixture();fake=SimpleNamespace(x=np.zeros(3),success=False,message='forced failure',nit=0)
        with patch('casmi.rank_certified.minimize',return_value=fake):
            try:fit,certificate=solve_support(p,(0,1,2))
            except ValueError as error:self.fail('Newton recovery refused: '+str(error))
        self.assertGreater(certificate['newton_steps'],0)
        self.assertLessEqual(certificate['gap_bound'],1e-10)
        self.assertLess(fit.loss,p.evaluate(np.zeros(3))[0]-.01)

    def test_warning_status_with_stationary_solution_is_accepted(self):
        p=self.fixture();good,_=solve_support(p,(0,1,2))
        fake=SimpleNamespace(x=good.coefficients,success=False,message='line search warning',nit=3)
        with patch('casmi.rank_certified.minimize',return_value=fake):
            try:fit,c=solve_support(p,(0,1,2),newton_steps=0)
            except ValueError as error:self.fail('Stationary warned fit refused: '+str(error))
        self.assertLessEqual(c['gap_bound'],1e-10);self.assertAlmostEqual(good.loss,fit.loss,places=12)

    def test_query_shifts_preserve_loss_gradient_and_curvature(self):
        p=self.fixture();shift=np.repeat(np.arange(16)*1e5,2)
        shifted=RankProblem(p.x+shift[:,None],p.offset+shift,p.starts,p.truth,p.penalty)
        theta=np.array([.3,-.2,.1])
        for a,b in zip(p.evaluate(theta),shifted.evaluate(theta)):
            np.testing.assert_allclose(a,b,atol=1e-9,rtol=0)

    def test_exact_representable_common_shifts_are_removed(self):
        x=np.arange(24,dtype=float).reshape(8,3)/4
        x+=np.repeat(np.arange(4)*1e10,2)[:,None]
        starts=np.arange(0,8,2);offset=np.tile([.5,-.25],4)
        p=RankProblem(x,offset,starts,starts,.1)
        reference=RankProblem(x-np.repeat(x[starts],2,axis=0),offset,starts,starts,.1)
        for a,b in zip(p.evaluate(np.array([.3,-.2,.1])),reference.evaluate(np.array([.3,-.2,.1]))):
            np.testing.assert_allclose(a,b,rtol=0,atol=1e-12)


# Exercise the same planted ranking contracts with the stable solver and adapter.
import test_rank_voracity as prior
import casmi.rank_development_pipeline as stable_pipeline
class StableRankingContracts(prior.RankContracts):
    def setUp(self):
        names=['RankProblem','search_catalog','retain_catalog_fit']
        original={name:getattr(prior,name) for name in names}
        self.addCleanup(lambda:[setattr(prior,name,value) for name,value in original.items()])
        prior.RankProblem=RankProblem
        prior.search_catalog=stable_pipeline.search_catalog
        prior.retain_catalog_fit=stable_pipeline.retain_catalog_fit


if __name__=='__main__':unittest.main()
