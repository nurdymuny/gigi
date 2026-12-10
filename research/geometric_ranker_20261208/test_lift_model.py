"""Analytic controls for a mathematical sensitivity calculator, not model fitting."""
import itertools
import math
import unittest
from unittest.mock import patch
import numpy as np
from scipy.special import ndtr, roots_hermitenorm
import lift_model as L


class LiftChecks(unittest.TestCase):
    def test_conditional_sum_matches_exhaustive_bernoulli_states(self):
        p=.23
        direct=sum(p**sum(bits)*(1-p)**(4-sum(bits))/(1+sum(bits))
                   for bits in itertools.product((0,1),repeat=4) if sum(bits)<3)
        self.assertAlmostEqual(L.conditional_rr(4,p,3),direct,places=13)

    def test_full_rank_closed_form_and_endpoints(self):
        n,p=9,.2
        self.assertAlmostEqual(L.conditional_rr(n,p,10),(1-(1-p)**(n+1))/((n+1)*p),places=13)
        self.assertEqual(L.conditional_rr(n,0,10),1.)
        self.assertEqual(L.conditional_rr(n,1,10),.1)
        self.assertEqual(L.conditional_rr(n,1,9),0.)

    def test_exchangeable_null_is_uniform_rank_not_independent_pairs(self):
        expected=.9*sum(1/r for r in range(1,26))/100
        self.assertAlmostEqual(L.expected_mrr(separation=0),expected,places=10)
        # Removing common true-score conditioning gives a different, wrong null.
        with patch.object(L,'ndtr',return_value=.5):
            with self.assertRaises(AssertionError):
                self.assertAlmostEqual(L.expected_mrr(separation=0),expected,places=10)

    def test_coverage_is_an_exact_multiplier_and_caps_score(self):
        full=L.expected_mrr(coverage=1)
        self.assertAlmostEqual(L.expected_mrr(coverage=.6),.6*full,places=12)
        self.assertEqual(L.expected_mrr(coverage=0),0.)
        self.assertLessEqual(L.expected_mrr(coverage=.6),.6)

    def test_identical_channels_add_no_information(self):
        for k in (1,3,10):
            self.assertEqual(L.effective_noise(k,1),1.)
        self.assertAlmostEqual(L.effective_noise(3,0),1/math.sqrt(3))

    def test_lower_noise_helps_only_under_positive_mean_separation(self):
        self.assertGreater(L.expected_mrr(noise_scale=.8),L.expected_mrr(noise_scale=1.))
        self.assertLess(L.expected_mrr(separation=-1,noise_scale=.8),L.expected_mrr(separation=-1,noise_scale=1.))

    def test_same_pairwise_accuracy_different_candidate_count(self):
        self.assertGreater(L.expected_mrr(n_candidates=25),L.expected_mrr(n_candidates=100))
        self.assertGreater(L.expected_mrr(n_candidates=100),L.expected_mrr(n_candidates=500))

    def test_independent_quadrature_crosscheck(self):
        x,w=roots_hermitenorm(512)
        p=ndtr(x-2.)
        gh=.9/np.sqrt(2*np.pi)*sum(wi*L.conditional_rr(99,float(pi)) for wi,pi in zip(w,p))
        self.assertAlmostEqual(gh,L.expected_mrr(),places=9)


if __name__=='__main__':
    unittest.main()
