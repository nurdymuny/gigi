"""Independent exact reference: fractions and centered normal equations."""
from fractions import Fraction as F
import math

from generate import ANCHORS_CM


def refused(reason,center=None,ls=False):
    return dict(verdict='refused',reason=reason,rectangle_cm=None,min_sq_cm=None,max_sq_cm=None,
                ls_center_fraction=center,ls_call=ls,non_actuation=True)


def reference(request):
    p,r,ind,age=(request[k] for k in ('p_cm','ranges_cm','independent','age_us'))
    if not ind: return refused('independence_not_declared')
    if age is None or not 0<=age<=50000: return refused('range_clock_unavailable_or_stale')
    if p is None: return refused('position_unavailable')
    if any(abs(v)>100000 for v in p): return refused('position_outside_numeric_domain')
    if any(v is None for v in r): return refused('missing_anchor')
    if any(not 0<=v<=100000 for v in r): return refused('range_outside_numeric_domain')
    # All anchor pairs parallel to one coordinate axis, derived from the
    # general subtraction equation instead of naming four fixed pairs.
    constraints=[[],[]]
    for i,a in enumerate(ANCHORS_CM):
        for j,b in enumerate(ANCHORS_CM):
            for k in range(2):
                if a[1-k]==b[1-k] and a[k]<b[k]:
                    c=sum(v*v for v in b)-sum(v*v for v in a)
                    m=2*(b[k]-a[k])
                    constraints[k].append((F(max(r[i]-10,0)**2-(r[j]+10)**2+c,m),
                                           F((r[i]+10)**2-max(r[j]-10,0)**2+c,m)))
    # Derive the ordinary squared-range LS solution by centering the four
    # equations y_i = a_i dot z + c, eliminating the nuisance intercept c.
    # The rectangular anchor design has diagonal centered normal matrix.
    y=[F(sum(v*v for v in a)-v0*v0,2) for a,v0 in zip(ANCHORS_CM,r)]
    means=[sum(F(a[k],4) for a in ANCHORS_CM) for k in range(2)]
    X=[[F(a[k])-means[k] for k in range(2)] for a in ANCHORS_CM]
    assert sum(v[0]*v[1] for v in X)==0
    center=[sum(v[k]*w for v,w in zip(X,y))/sum(v[k]**2 for v in X) for k in range(2)]
    ls=sum((v-w)**2 for v,w in zip(p,center))<=200**2
    cf=[n for q in center for n in (q.numerator,q.denominator)]
    box=[]
    for c in constraints:
        lo=max(x[0] for x in c);hi=min(x[1] for x in c)
        if lo>hi: return refused('empty_interval_intersection',cf,ls)
        box.extend((math.floor(lo),math.ceil(hi)))
    # Enumerate rectangle corners for the maximum and project the candidate
    # onto the rectangle for the minimum, independently of Rust's formulas.
    corners=[(x,y) for x in box[:2] for y in box[2:]]
    closest=[min(max(p[k],box[2*k]),box[2*k+1]) for k in range(2)]
    ds=lambda z:sum((a-b)**2 for a,b in zip(p,z))
    low,high=ds(closest),max(ds(corner) for corner in corners)
    verdict='certified_within' if high<=199**2 else 'certified_outside' if low>201**2 else 'inconclusive'
    return dict(verdict=verdict,reason='bounded_range_rectangle',rectangle_cm=box,min_sq_cm=low,max_sq_cm=high,
                ls_center_fraction=cf,ls_call=ls,non_actuation=True)


def compare(native,exact):
    for k,v in exact.items():
        if k=='ls_center_fraction' and v is not None:
            u=native[k]
            assert u is not None and all(F(u[i],u[i+1])==F(v[i],v[i+1]) for i in (0,2)),(k,u,v)
        else: assert native[k]==v,(k,native[k],v)


def within_ranges(model_mm,ranges):
    if model_mm is None or any(r is None for r in ranges): return None
    for a,r in zip(ANCHORS_CM,ranges):
        ds=sum((x-10*y)**2 for x,y in zip(model_mm,a))
        if not (10*max(0,r-10))**2<=ds<=(10*(r+10))**2: return False
    return True


def check_generated_measurement(req,truth):
    ranges=req['ranges_cm']; source=truth['source_mm']; noise=truth['noise_cm']
    if source is not None and all(r is not None for r in ranges):
        # Independent exact check of nearest-cm generator with ties upward.
        # No sqrt or rounding code is shared with generate.py.
        for a,r,n in zip(ANCHORS_CM,ranges,noise):
            k=r-n
            ds=sum((x-10*y)**2 for x,y in zip(source,a))
            assert max(0,10*k-5)**2<=ds<(10*k+5)**2
        assert within_ranges(source,ranges) is True
