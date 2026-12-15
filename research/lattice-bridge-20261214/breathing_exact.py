"""Lattice gauntlet A: the 600-cell's breathing curve, exactly (no Hessian is built).

The Gamma-component 1x1 of the link fields is one-dimensional (lattice_content.json), and the vector v_e = log h_e
(the direction of the family U_e = h_e^s) lies in it. So the lattice Hessian's only eigenvalue there is
S''(s) / |v|^2, with S(s) = 1200 (1 - Re U_tri(s)) for one representative triangle (all 1,200 are equivalent under
Gamma), U_tri(s) = h1^s h2^s h3^s, h1 h2 h3 = 1, h_i in the shell N. This writes S''(s)/S''(0) on the grid, the sign
changes, and the s <-> 1-s check, in 40-digit arithmetic with the triangle rebuilt exactly from phi.
usage: python research/lattice-bridge-20261214/breathing_exact.py OUT.json
"""
import json
import sys
from pathlib import Path

from mpmath import mp, mpf, sqrt, acos, cos, sin, diff, findroot

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smooth_round as SR   # noqa: E402

mp.dps = 40
PHI = (1 + sqrt(5)) / 2
EXACT = [mpf(0), mpf(1) / 2, PHI / 2, (PHI - 1) / 2, mpf(1)]


def exact(x):
    best = min(((abs(abs(x) - float(v)), v) for v in EXACT), key=lambda t: t[0])
    assert best[0] < 1e-9
    return best[1] if x >= 0 else -best[1]


def qm(p, q):
    return (p[0] * q[0] - p[1] * q[1] - p[2] * q[2] - p[3] * q[3], p[0] * q[1] + p[1] * q[0] + p[2] * q[3] - p[3] * q[2],
            p[0] * q[2] - p[1] * q[3] + p[2] * q[0] + p[3] * q[1], p[0] * q[3] + p[1] * q[2] - p[2] * q[1] + p[3] * q[0])


def main(out):
    els = SR.binary_icosahedral()
    shell = [q for q in els if abs(q[0] - SR.PHI / 2) < 1e-9]
    inv = lambda q: (q[0], -q[1], -q[2], -q[3])                                          # noqa: E731
    h1, h2 = next((a, b) for a in shell for b in shell if abs(inv(SR.qmul(a, b))[0] - SR.PHI / 2) < 1e-9)
    tri = [tuple(exact(x) for x in h) for h in (h1, h2, inv(SR.qmul(h1, h2)))]
    assert all(abs(h[0] - PHI / 2) < mpf(10) ** -35 for h in tri)
    prod = qm(qm(tri[0], tri[1]), tri[2])
    assert abs(prod[0] - 1) < mpf(10) ** -35 and all(abs(c) < mpf(10) ** -35 for c in prod[1:])
    ang = acos(PHI / 2)
    axes = [[c / sin(ang) for c in h[1:]] for h in tri]
    hp = lambda u, s: (cos(s * ang), *(sin(s * ang) * c for c in u))                     # noqa: E731
    S = lambda s: 1200 * (1 - qm(qm(hp(axes[0], s), hp(axes[1], s)), hp(axes[2], s))[0])   # noqa: E731
    S2 = lambda s: diff(S, s, 2)                                                         # noqa: E731
    s20 = S2(mpf(0))
    grid = ["0", "0.2", "0.35", "0.5", "0.65", "0.8", "1"]
    rows = {g: dict(ratio=float(S2(mpf(g)) / s20), smooth=float((4 - 24 * mpf(g) * (1 - mpf(g))) / 4)) for g in grid}
    lo, hi = findroot(S2, mpf("0.21")), findroot(S2, mpf("0.785"))
    sym = max(abs(S(mpf(g)) - S(1 - mpf(g))) for g in ("0.1", "0.2", "0.3", "0.35", "0.45"))
    res = dict(link_angle_over_pi=float(ang / mp.pi), rows=rows, sign_changes=[float(lo), float(hi)],
               smooth_sign_changes=[float((1 - 1 / sqrt(3)) / 2), float((1 + 1 / sqrt(3)) / 2)],
               max_abs_S_s_minus_S_1_minus_s=float(sym))
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
