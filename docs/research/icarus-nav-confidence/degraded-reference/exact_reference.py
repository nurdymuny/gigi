"""Independent fraction reference and exact measurement validity checks."""
from fractions import Fraction as F
import math
from degrade import ANCHORS_CM


def refused_box(reason):return dict(verdict='refused',reason=reason,rectangle_cm=None,min_sq_cm=None,max_sq_cm=None)


def rejected(reason):return dict(acquisition_ref_cm=None,age_upper_us=None,speed_reach_cm=None,odom_mode='unavailable',uncompensated=refused_box(reason),speed=refused_box(reason),fused=refused_box(reason),ls_center_fraction=None,ls_call=False,non_actuation=True)


def rect_witness(p,b):
    nearest=[min(max(p[k],b[2*k]),b[2*k+1]) for k in range(2)]
    d=lambda z:sum((x-y)**2 for x,y in zip(p,z))
    low=d(nearest);high=max(d((x,y)) for x in b[:2] for y in b[2:])
    v='certified_within' if high<=199**2 else 'certified_outside' if low>201**2 else 'inconclusive'
    return dict(verdict=v,reason='bounded_box',rectangle_cm=b,min_sq_cm=low,max_sq_cm=high)


def reference(q):
    if not q['frame_trusted']:return rejected('frame_untrusted')
    if not q['translation_only']:return rejected('nontranslation_frame')
    age,c=q['age_report_us'],q['clock_bound_us']
    if age is None or not 0<=age<=1_000_000 or not 0<=c<=1_000_000 or age+c>1_000_000:return rejected('clock_unavailable_or_stale')
    tau=age+c;p,r=q['p_cm'],q['ranges_cm']
    if p is None:return rejected('position_unavailable')
    if any(x is None for x in r):return rejected('missing_anchor')
    off,b,delta=q['frame_offset_cm'],q['frame_bound_cm'],q['anchor_bound_cm']
    if any(abs(v)>100000 for v in p+off) or any(not 0<=v<=100000 for v in r) or not 0<=b<=100 or not 0<=delta<=100:return rejected('numeric_domain')
    od=q['odom'];usable=od is not None and od['matched'] and od['independent']
    motion=od['displacement_cm'] if usable else [0,0]
    if any(abs(v)>100000 for v in motion):return rejected('numeric_domain')
    mode='synchronous' if tau==0 else 'paired' if usable else 'speed_fallback'
    reach=0 if tau==0 else math.ceil(F(600*tau,1000000)+F(1,10))
    # Independently solve centered squared range normal equations.
    m=[sum(F(a[k],4) for a in ANCHORS_CM) for k in range(2)]
    X=[[a[k]-m[k] for k in range(2)] for a in ANCHORS_CM]
    y=[F(sum(v*v for v in a)-z*z,2) for a,z in zip(ANCHORS_CM,r)]
    assert sum(a[0]*a[1] for a in X)==0
    ls=[sum(a[k]*v for a,v in zip(X,y))/sum(a[k]**2 for a in X)-off[k]+motion[k] for k in range(2)]
    ls_call=sum((v-w)**2 for v,w in zip(p,ls))<=200**2
    cf=[z for x in ls for z in (x.numerator,x.denominator)]
    result=dict(age_upper_us=tau,speed_reach_cm=reach,odom_mode=mode,ls_center_fraction=cf,ls_call=ls_call,non_actuation=True)
    # Derive all axis-parallel pairs and exact fractional endpoints.
    eps=10+delta;bounds=[]
    for k in range(2):
        intervals=[]
        for i,a in enumerate(ANCHORS_CM):
            for j,aa in enumerate(ANCHORS_CM):
                if a[1-k]!=aa[1-k] or a[k]>=aa[k]:continue
                const=sum(x*x for x in aa)-sum(x*x for x in a);den=2*(aa[k]-a[k])
                intervals.append((F(max(0,r[i]-eps)**2-(r[j]+eps)**2+const,den),F((r[i]+eps)**2-max(0,r[j]-eps)**2+const,den)))
        lo=max(a for a,_ in intervals);hi=min(b for _,b in intervals)
        if lo>hi:return dict(rejected('empty_range_intersection'),**result)
        bounds.extend((math.floor(lo),math.ceil(hi)))
    # Coordinatewise interval addition/translation; intersect the two
    # independent present-time enclosures, without using SIM coordinates.
    acq=[bounds[i]-off[i//2]+(-b if i%2==0 else b) for i in range(4)]
    speed=[v+(-reach if i%2==0 else reach) for i,v in enumerate(acq)]
    if tau==0 or not usable:fused=speed
    else:
        predicted=[v+motion[i//2]+(-6 if i%2==0 else 6) for i,v in enumerate(acq)]
        fused=[(max if i%2==0 else min)(x,y) for i,(x,y) in enumerate(zip(speed,predicted))]
        if fused[0]>fused[1] or fused[2]>fused[3]:fused=None
    return dict(result,acquisition_ref_cm=bounds,uncompensated=rect_witness(p,acq),speed=rect_witness(p,speed),
                fused=refused_box('empty_motion_intersection') if fused is None else rect_witness(p,fused))


def compare(native,exact):
    for k,v in exact.items():
        if k=='ls_center_fraction' and v is not None:
            u=native[k];assert u is not None and [F(u[i],u[i+1]) for i in (0,2)]==[F(v[i],v[i+1]) for i in (0,2)]
        else:assert native[k]==v,(k,native[k],v)


def in_box(b,z):
    if b is None or z is None:return None
    return 10*b[0]<=z[0]<=10*b[1] and 10*b[2]<=z[1]<=10*b[3]


def validate_measurement(q,t):
    """Check model assumptions from separate truth; never called by reference."""
    source=t['source_ref_mm'];r=q['ranges_cm'];old=t['acq_mm'];current=t['current_mm']
    available=source is not None and all(x is not None for x in r)
    anchor_ok=all(sum(v*v for v in b)<=q['anchor_bound_cm']**2 for b in t['actual_anchor_offsets_cm'])
    frame_ok=(not t['yaw'] and all(abs(x-y)<=q['frame_bound_cm'] for x,y in zip(t['frame_true_cm'],q['frame_offset_cm'])))
    clock_ok=t['true_age_us'] is not None and q['age_report_us'] is not None and abs(t['true_age_us']-q['age_report_us'])<=q['clock_bound_us']
    speed_ok=clock_ok and all(abs(x-y)<=6*t['true_age_us']/1e6+1e-10 for x,y in zip(t['true_xy_m'],t['acq_xy_m']))
    odom_ok=None
    if q['odom'] is not None and current is not None and old is not None:
        odom_ok=all(abs(x-y-10*z)<=60 for x,y,z in zip(current,old,q['odom']['displacement_cm']))
    if available:
        physical=True;nominal=True
        for a,b,v,n in zip(ANCHORS_CM,t['actual_anchor_offsets_cm'],r,t['range_noise_cm']):
            ds=sum((x-10*(y+z))**2 for x,y,z in zip(source,a,b))
            rounded=v-n;assert max(0,10*rounded-5)**2<=ds<(10*rounded+5)**2
            physical &= (10*max(0,v-10))**2<=ds<=(10*(v+10))**2
            ds_nom=sum((x-10*y)**2 for x,y in zip(source,a));eps=10+q['anchor_bound_cm']
            nominal &= (10*max(0,v-eps))**2<=ds_nom<=(10*(v+eps))**2
        assert physical
    else:physical=nominal=None
    return dict(available=available,anchor_bound_valid=anchor_ok,frame_bound_valid=frame_ok,clock_bound_valid=clock_ok,
                endpoint_speed_valid=speed_ok,odom_bound_valid=odom_ok,physical_range_valid=physical,nominal_range_valid=nominal)
