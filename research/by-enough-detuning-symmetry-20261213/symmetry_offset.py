"""Exact certificate for cancellation of the two model twist diagonals."""

from pathlib import Path
import sys

import sympy as sp

BASE = Path(__file__).resolve().parent.parent / "by-enough-detuning-slab-20261213"
sys.path.append(str(BASE))
from detuning_slab import require  # noqa: E402


def zero(matrix):
    return matrix.applyfunc(sp.expand).is_zero_matrix is True


def prove_offset(bs, s, charges, nfield, frames):
    n = len(charges)
    require(zero(s.H*s-sp.eye(n)) and zero(s*s-sp.eye(n)), "half-turn is not a unitary involution")
    twist = [i for q in (-4, 4) for i, value in enumerate(charges) if value == q]
    bath = [i for i, value in enumerate(charges) if abs(value) == 2]
    require([charges[i] for i in twist] == [-4, 4] and all(i < nfield for i in twist)
            and {charges[i] for i in bath} == {-2, 2}, "signed twist or complement dimensions changed")
    require(zero(s*sp.diag(*charges)+sp.diag(*charges)*s), "half-turn does not reverse charge")
    eye, rows = sp.eye(n), list(range(n))
    t, j = eye.extract(rows, twist), eye.extract(rows, bath)
    st, sj = t.H*s*t, j.H*s*j
    require(zero(s*t-t*st) and zero(s*j-j*sj)
            and zero(st.H*st-sp.eye(2)) and zero(sj.H*sj-sp.eye(len(bath))),
            "half-turn does not restrict unitarily")

    b0, b1, b2 = bs
    a, w, c = j.H*b0*j, j.H*b1*t, t.H*b2*t
    require(zero(b0*t) and zero(b1*t-j*w), "twist support outside its model channels")
    require(zero(c-c[0, 0]*sp.eye(2)), "direct twist form is not scalar")
    for i, row in enumerate(bath):
        q = charges[row]
        require(all(sp.expand(a[i, k]) == 0 for k, col in enumerate(bath) if charges[col] != q),
                "baseline complement does not preserve signed charge")
        for k, col in enumerate(twist):
            same_charge_sign = 2*q == charges[col]
            require(same_charge_sign or sp.expand(w[i, k]) == 0, "signed virtual support failed")
    require(zero(a*sj-sj*a) and zero(w*st-sj*w), "virtual equivariance failed")

    twist_frames, bath_frames = [], []
    dims = {}
    for sign in (-1, 1):
        u, cls, nf = frames[0, sign]
        ti = [i for i, q in enumerate(cls) if q == 4]
        rb = [i for i, q in enumerate(cls) if q % 4 == 2]
        require(len(ti) == 1 and ti[0] < nf and len(rb) > 0, "folded model channels changed")
        z, v = u[:, ti[0]], u.extract(rows, rb)
        require(zero(t*t.H*z-z) and zero(s*z-sign*z), "folded twist parity or support changed")
        require(zero(j*j.H*v-v) and zero(s*v-sign*v), "folded complement parity or support changed")
        twist_frames.append(z)
        bath_frames.append(v)
        dims["minus" if sign == -1 else "plus"] = len(rb)
    for v, basis in ((sp.Matrix.hstack(*twist_frames), t), (sp.Matrix.hstack(*bath_frames), j)):
        require(v.shape == basis.shape and zero(v.H*v-sp.eye(v.cols)) and zero(v*v.H-basis*basis.H),
                "folded channels are not complete orthonormal bases")

    # On invertibility of A, its inverse preserves the signed channels and
    # intertwines the half-turn. W* A^-1 W is therefore diagonal and scalar.
    return dict(twist_charges=[-4, 4], signed_bath_dimensions={
        str(q): sum(charges[i] == q for i in bath) for q in (-2, 2)},
                bath_halfturn_dimensions=dims, direct_form_scalar=True,
                virtual_support_and_equivariance=True, complete_folded_channels=True,
                model_offset_when_invertible="0")
