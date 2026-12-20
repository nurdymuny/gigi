import math
import unittest
from degrade import ANCHORS_CM,OFFSETS
from exact_reference import reference,in_box,validate_measurement


def packet(z=(0,0),p=(0,0),age=0,clock=0,odom=None):
    r=[round(math.hypot(z[0]-a[0],z[1]-a[1])) for a in ANCHORS_CM]
    return dict(p_cm=list(p),ranges_cm=r,anchor_bound_cm=0,age_report_us=age,clock_bound_us=clock,frame_trusted=True,translation_only=True,
                frame_offset_cm=[0,0],frame_bound_cm=0,odom=odom)


class DegradedFixtures(unittest.TestCase):
    def test_temporal_transport_and_fallback(self):
        q=packet(p=(240,0),age=600000)
        v=reference(q);self.assertEqual(v['speed'],v['fused']);self.assertEqual(v['fused']['verdict'],'inconclusive')
        q['odom']=dict(displacement_cm=[240,0],matched=True,independent=True)
        v=reference(q);self.assertEqual(v['fused']['verdict'],'certified_within');self.assertTrue(in_box(v['fused']['rectangle_cm'],[2400,0]))
        q['odom']['matched']=False;v=reference(q);self.assertEqual(v['speed'],v['fused'])
        q['odom'].update(matched=True,displacement_cm=[1400,0]);self.assertEqual(reference(q)['fused']['reason'],'empty_motion_intersection')

    def test_anchor_triangle_allowance(self):
        z=[3500,500];q=packet(z=z,p=z)
        q['ranges_cm']=[round(math.hypot(z[0]-a[0]-b[0],z[1]-a[1]-b[1])) for a,b in zip(ANCHORS_CM,OFFSETS)]
        q['anchor_bound_cm']=20
        self.assertTrue(in_box(reference(q)['acquisition_ref_cm'],[35000,5000]))
        self.assertEqual(reference(q)['fused']['verdict'],'certified_within')

    def test_translation_audit_and_rotation_refusal(self):
        q=packet(z=(1500,0),p=(1500,0));self.assertEqual(reference(q)['fused']['verdict'],'certified_within')
        q['frame_offset_cm']=[1503,3];q['frame_bound_cm']=4
        v=reference(q);self.assertTrue(in_box(v['fused']['rectangle_cm'],[0,0]));self.assertEqual(v['fused']['verdict'],'certified_outside')
        q['frame_trusted']=False;self.assertEqual(reference(q)['fused']['reason'],'frame_untrusted')
        q['frame_trusted']=True;q['translation_only']=False;self.assertEqual(reference(q)['fused']['reason'],'nontranslation_frame')

    def test_clock_uncertainty_and_range_missing(self):
        q=packet(age=560000,clock=50000);self.assertEqual(reference(q)['age_upper_us'],610000);self.assertEqual(reference(q)['speed_reach_cm'],367)
        q['clock_bound_us']=500000;self.assertEqual(reference(q)['fused']['reason'],'clock_unavailable_or_stale')
        q=packet();q['ranges_cm'][2]=None;self.assertEqual(reference(q)['fused']['reason'],'missing_anchor')

    def test_boundaries_and_contradiction(self):
        self.assertEqual(reference(packet(p=(200,0)))['fused']['verdict'],'inconclusive')
        q=packet();q['ranges_cm'][1]+=2000;self.assertEqual(reference(q)['fused']['reason'],'empty_range_intersection')

if __name__=='__main__':unittest.main()
