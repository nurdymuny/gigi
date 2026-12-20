import math
import unittest

from generate import synthetic_ranges, ANCHORS_CM, generate
from reference import reference, within_ranges, check_generated_measurement


class ExactRangeFixtures(unittest.TestCase):
    def request(self,point_mm,candidate_cm,noise=(0,0,0,0),independent=True,age=0):
        return dict(p_cm=list(candidate_cm),ranges_cm=synthetic_ranges(point_mm,noise),independent=independent,age_us=age)

    def test_measurement_rounding_and_containment(self):
        # Nonintegral centimeter coordinates, asymmetric locations and both
        # extremes of the frozen noise allowance. No flight data in fixtures.
        for point in ((-12345,9876),(100003,-111),(0,0),(500000,30000)):
            for noise in ((8,-8,8,-8),(-8,8,-8,8),(0,0,0,0)):
                q=self.request(point,[round(t/10) for t in point],noise)
                check_generated_measurement(q,dict(source_mm=point,noise_cm=noise))
                self.assertTrue(within_ranges(point,q['ranges_cm']))
                result=reference(q);b=result['rectangle_cm']
                self.assertIsNotNone(b)
                self.assertTrue(10*b[0]<=point[0]<=10*b[1] and 10*b[2]<=point[1]<=10*b[3])

    def test_safe_unsafe_and_boundary(self):
        self.assertEqual(reference(self.request((0,0),(0,0)))['verdict'],'certified_within')
        self.assertEqual(reference(self.request((0,0),(1500,0)))['verdict'],'certified_outside')
        self.assertEqual(reference(self.request((0,0),(200,0)))['verdict'],'inconclusive')

    def test_shared_reference_negative_control(self):
        real=(0,0);phantom=(15000,0);p=(1500,0)
        declared=self.request(phantom,p,independent=False)
        hidden=self.request(phantom,p)
        self.assertEqual(declared['ranges_cm'],hidden['ranges_cm'])
        self.assertEqual(reference(declared)['verdict'],'refused')
        self.assertEqual(reference(hidden)['verdict'],'certified_within')
        self.assertFalse(within_ranges(real,hidden['ranges_cm']))

    def test_missing_stale_and_empty(self):
        q=self.request((0,0),(0,0));q['ranges_cm'][3]=None
        self.assertEqual(reference(q)['reason'],'missing_anchor')
        q=self.request((0,0),(0,0),age=50001)
        self.assertEqual(reference(q)['reason'],'range_clock_unavailable_or_stale')
        q=self.request((0,0),(0,0));q['ranges_cm'][1]+=2000
        self.assertEqual(reference(q)['reason'],'empty_interval_intersection')

    def test_alignment_and_declaration(self):
        # Minimal, planted channel data with a simultaneous record and a
        # future POS record; the sensor at t=0.2 must use the earlier POS.
        home=dict(Lat=-35.363261,Lng=149.165230)
        raw=dict(case='gps_bias',start_s=0,channels={
            'SIM':[dict(TimeUS=i*200000,**home) for i in range(125)],
            'POS':[dict(TimeUS=190000,**home),dict(TimeUS=210000,Lat=-35.362,Lng=149.165230)],
            'GPS':[dict(TimeUS=i*200000,Status=3,**home) for i in range(125)],
            'XKF4':[dict(TimeUS=i*200000,SP=.1) for i in range(125)]})
        declared,_=generate(raw,'declared_shared');hidden,_=generate(raw,'hidden_shared')
        self.assertEqual(declared[1]['request']['p_cm'],[0,0])
        self.assertTrue(math.isclose(declared[1]['age'],.01))
        for a,b in zip(declared,hidden):
            self.assertEqual(a['request']['ranges_cm'],b['request']['ranges_cm'])
            self.assertEqual(a['request']['independent'],a['elapsed']<5)
            self.assertTrue(b['request']['independent'])

if __name__=='__main__': unittest.main()
