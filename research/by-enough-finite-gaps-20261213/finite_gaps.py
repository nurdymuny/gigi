"""Verified reductions for a fixed split, using the earlier ball helpers."""

from fractions import Fraction
from pathlib import Path
import sys

from flint import acb, acb_mat, arb
import numpy as np
import sympy as sp

PRIOR = Path(__file__).resolve().parent.parent / "by-enough-transverse-certificate-20261212"
sys.path.append(str(PRIOR))
from coupling import exact_dyadic, require, verified_solve  # noqa: E402


def adj(a):
    return a.conjugate().transpose()


def identity(n):
    return acb_mat(n, n, [int(i == j) for i in range(n) for j in range(n)])


def row_bound(m):
    return max(sum((abs(m[i, j]).abs_upper() for j in range(m.ncols())), arb(0)).upper()
               for i in range(m.nrows()))


def joint_bases(s, charges, nfield):
    n = len(charges)
    require(s.shape == (n, n), "half-turn dimension mismatch")
    slots = {}
    for i in range(n):
        nz = [(k, s[k, i]) for k in range(n) if s[k, i] != 0]
        require(len(nz) == 1, "half-turn is not a signed permutation")
        j, phase = nz[0]
        require(phase in (-1, 1) and charges[j] == -charges[i] and
                (j < nfield) == (i < nfield), "half-turn support does not preserve the split")
        slots[i] = (j, phase)
    require(all(slots[j] == (i, phase) for i, (j, phase) in slots.items()), "half-turn is not involutory")

    groups = {(p, sign): [] for p in (0, 1) for sign in (-1, 1)}
    for i, (j, phase) in slots.items():
        if j < i:
            continue
        qp = charges[i] % 2
        c = abs(charges[i])
        if i == j:
            v = sp.zeros(n, 1)
            v[i] = 1
            groups[qp, int(phase)].append((v, c, i < nfield))
        else:
            for sign in (-1, 1):
                v = sp.zeros(n, 1)
                v[i], v[j] = 1/sp.sqrt(2), sign*phase/sp.sqrt(2)
                groups[qp, sign].append((v, c, i < nfield))
    frames = {}
    for (p, sign), vecs in groups.items():
        require(bool(vecs), "empty sign block")
        vecs.sort(key=lambda ent: not ent[2])
        u = sp.Matrix.hstack(*(ent[0] for ent in vecs))
        require(((s*u-sign*u).applyfunc(sp.expand)).is_zero_matrix,
                "incorrect half-turn eigenframe")
        frames[p, sign] = (u, [ent[1] for ent in vecs], sum(ent[2] for ent in vecs))
    whole = sp.Matrix.hstack(*(u for u, _, _ in frames.values()))
    require(whole.shape == (n, n) and
            (whole.H*whole-sp.eye(n)).applyfunc(sp.expand).is_zero_matrix,
            "joint frames are not an orthonormal cover")
    return frames


def structured_remainder(a, l, c, u, v, k, delta_l):
    xu, au = verified_solve(a, u)
    xc, ac = verified_solve(a, c)
    change = adj(c)*xc
    n, delta = l-change, delta_l-change
    t = adj(c)*xu
    nv, bv = verified_solve(n, v)
    nt, bt = verified_solve(n, t)
    cross = adj(v)*nt
    rem = -adj(u)*xu + adj(v)*k*delta*nv + cross + adj(cross) - adj(t)*nt
    return rem, max(au, ac, bv, bt)


def certified_inertia(a):
    n = a.nrows()
    require(a.ncols() == n and n > 0, "nonempty square inertia input required")
    z = a.mid()
    point = np.array([[complex(float(z[i, j].real), float(z[i, j].imag)) for j in range(n)]
                      for i in range(n)])
    _, q = np.linalg.eigh((point+point.conj().T)/2)
    q = acb_mat(n, n, [acb(float(v.real), float(v.imag)) for v in q.flat])
    invertible = row_bound(identity(n)-adj(q)*q)
    require(invertible < arb("1/2"), "inertia congruence not proved invertible")
    b = adj(q)*a*q
    positive, negative, margins = 0, 0, []
    for i in range(n):
        radius = sum((abs(b[i, j]).abs_upper() for j in range(n) if j != i), arb(0)).upper()
        diag = b[i, i].real
        if diag.lower() > radius:
            positive += 1
            margins.append((diag.lower()-radius).lower())
        elif diag.upper() < -radius:
            negative += 1
            margins.append((-diag.upper()-radius).lower())
        else:
            raise ValueError("inertia sign not proved by the congruence")
    return dict(negative=negative, positive=positive, margin=min(margins), congruence=invertible)


def isolate_three(plus, minus, rho_plus, rho_minus, n_complement, gauge, mlo, mhi):
    require(n_complement == gauge, "a lower mode outside the proposed cluster was not excluded")
    require(len(plus) == 2 and rho_plus >= 0 and rho_minus >= 0, "invalid three-mode input")
    pad = Fraction(1, 10**15)

    def bracket(v, rho):
        return exact_dyadic(v.lower())-rho-pad, exact_dyadic(v.upper())+rho+pad

    levels = [bracket(plus[0], rho_plus), bracket(minus, rho_minus), bracket(plus[1], rho_plus)]
    require(mlo < levels[0][0] and levels[-1][1] < mhi and
            all(a[1] < b[0] for a, b in zip(levels[:-1], levels[1:], strict=True)),
            "three Weyl windows are not ordered and inside the spectral box")
    gaps = [(b[0]-a[1], b[1]-a[0]) for a, b in zip(levels[:-1], levels[1:], strict=True)]
    return dict(levels=levels, gaps=gaps)
