import math
import unittest

from score import Series, causal_observations, independent_class, independent_w2, score, summarize, distance


def pos(t):
    # A straight path at exactly 4 m/s in the tangent-plane convention.
    return dict(TimeUS=round(t*1e6),Lat=-35.363261+math.degrees(4*t/6371000),Lng=149.165230)


class ReplayTests(unittest.TestCase):
    def setUp(self):
        p=[pos(i/10) for i in range(250)]
        g=[dict(r,Status=3) for r in p]
        e=[dict(TimeUS=r['TimeUS'],SP=.1) for r in p]
        self.obs={'POS':Series(p),'GPS':Series(g),'XKF4':Series(e)}
        self.truth=Series(p)

    def test_causal_stale_and_rate(self):
        full=causal_observations(self.obs,0,'native')
        low=causal_observations(self.obs,0,'1hz')
        self.assertAlmostEqual(full[14]['age'],0)
        self.assertAlmostEqual(full[14]['frequency'],10)
        self.assertAlmostEqual(low[14]['age'],.8)
        self.assertAlmostEqual(low[14]['frequency'],1)
        self.assertAlmostEqual(distance(low[14]['p'],self.truth.nearest(2.8)),3.2,places=6)
        self.assertFalse(low[14]['gps_age'])
        self.assertEqual(independent_class(.1,.1,1,False),'confident')
        self.assertEqual(independent_class(.1,.1,1,True),'observe')

    def test_missing_gps_is_not_zero_residual(self):
        self.obs['GPS']=Series([dict(pos(0),Status=1)])
        data=causal_observations(self.obs,0,'native')
        self.assertIsNone(data[20]['d'])
        self.assertFalse(data[20]['conventional'])

    def test_shift_independent(self):
        self.assertAlmostEqual(independent_w2([0,2],[1]),1)
        self.assertAlmostEqual(independent_w2([0,2],[0,2,0,2]),0)

    def test_score_truth_is_independent(self):
        data=causal_observations(self.obs,0,'native')
        decisions=[dict(ablated='confident',aware='confident',limited=False,w2=0,rms_shift=0) for r in data]
        a=score(data,decisions,self.truth)
        b=score(data,decisions,Series([dict(r,Lat=r['Lat']+.001) for r in self.truth.rows]))
        self.assertEqual(summarize(a)['rules']['aware']['hazardous_calls']['2'],0)
        self.assertEqual(summarize(b)['rules']['aware']['hazardous_calls']['2'],115)
        self.assertEqual(summarize(a)['rules']['aware']['calls'],summarize(b)['rules']['aware']['calls'])

if __name__=='__main__': unittest.main()
