"""POST HOC (not registered): the three-level structure at the upper edge.

Written after upper.py showed that the sector-4 twist has an exact conjugate partner (charge -4). Checks:
  H1  the rival couples to one combination b of the twist pair; the avoided gap of (b, rival) scales as 2|w_b| a^2,
      w_b = sqrt(|W_{+4,0}|^2 + |W_{-4,0}|^2);
  H2  the orthogonal combination d: its distance to the avoided pair (first expected to be a crossing; it is not);
  H3  a candidate symmetry that separates d from the rival (a half-turn about axis 1), checked by commutators;
  H4  the twist-pair weight of the sector-4 floor hands over across a window of predicted width
      (16/3) |w_b| a^2 / |d(rival - twist)/dx| for the 0.1..0.9 band of a two-level avoided crossing
      (a first version used the half-width, 8/3; corrected after its ratios came out at 2).
Writes upper_posthoc.json. Nothing here was predicted in advance.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq, minimize_scalar

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import upper as U  # noqa: E402  (hash checks run on import)

Q = U.LF + U.LG + U.KV
B = U.charge_basis(Q)
TP, TM, Z0 = B[4][:, 0], B[-4][:, 0], B[0]


def low(A, b):
    return U.lowest_in(A, b)


xu = brentq(lambda x: low(U.operator(x), Z0)[0] - low(U.operator(x), B[4])[0], -0.6, -0.2, xtol=1e-15)
A0 = U.operator(xu)
lam, _ = low(A0, B[4])
_, r = low(A0, Z0)
e = 0.5
Ap, Am = U.operator(xu, e), U.operator(xu, -e)
A1, A2 = (Ap - Am) / (2 * e), (Ap + Am - 2 * A0) / (2 * e * e)
w0, V0 = np.linalg.eigh(A0)
mask = np.abs(w0 - lam) >= 1e-9
Rinv = (V0[:, mask] / (lam - w0[mask])) @ V0[:, mask].conj().T
Bd = np.column_stack([TP, TM, r])
W = Bd.conj().T @ (A2 + A1 @ Rinv @ A1) @ Bd
c = np.array([W[0, 2], W[1, 2]])
wb = float(np.linalg.norm(c))
bvec = (c[0] * TP + c[1] * TM) / wb
dvec = (-np.conj(c[1]) * TP + np.conj(c[0]) * TM) / wb
assert abs(np.vdot(bvec, dvec)) < 1e-12
coef = lambda v: np.array([np.vdot(TP, v), np.vdot(TM, v), 0])  # noqa: E731
out = dict(edge=xu, W_abs=np.abs(W).tolist(), w_b=wb,
           coupling_b_rival=abs(complex(coef(bvec).conj() @ W[:, 2])),
           coupling_d_rival=abs(complex(coef(dvec).conj() @ W[:, 2])))


def pair_gap(x, a, vecs):
    P = np.column_stack(vecs)
    ev, vec = np.linalg.eigh(U.operator(x, a))
    weight = np.linalg.norm(P.conj().T @ vec, axis=0) ** 2
    top = np.sort(ev[np.argsort(weight)[-2:]])
    return top[1] - top[0]


def min_gap(a, vecs, half=0.01, n=2001):
    xs = np.linspace(xu - half, xu + half, n)
    gs = np.array([pair_gap(x, a, vecs) for x in xs])
    i = int(np.argmin(gs)); dx = xs[1] - xs[0]
    res = minimize_scalar(lambda x: pair_gap(x, a, vecs), bounds=(xs[i] - 2 * dx, xs[i] + 2 * dx),
                          method="bounded", options=dict(xatol=1e-15, maxiter=500))
    return float(res.fun), float(res.x), bool(0 < i < n - 1)


h1 = []
for a in (1e-2, 5e-3, 2.5e-3):
    gb, xb, okb = min_gap(a, [bvec, r])
    gd, xd, okd = min_gap(a, [dvec, r])
    h1.append(dict(a=a, gap_b_rival=gb, gap_b_over_a2=gb / a**2, x_b=xb, interior_b=okb,
                   gap_d_rival=gd, gap_d_over_a2=gd / a**2, x_d=xd, interior_d=okd))
rich = 2 * h1[1]["gap_b_over_a2"] - h1[0]["gap_b_over_a2"]
rich2 = 2 * h1[2]["gap_b_over_a2"] - h1[1]["gap_b_over_a2"]
out["H1"] = dict(rows=h1, predicted=2 * wb, richardson_1e2_5e3=rich, richardson_5e3_2p5e3=rich2,
                 relative_error=abs(rich2 - 2 * wb) / (2 * wb))
out["H2"] = dict(d_gap_over_a2=[row["gap_d_over_a2"] for row in h1],
                 d_gap=[row["gap_d_rival"] for row in h1])

# H3: candidate half-turns about axis 1 (frame and gauge), with every sign of the V_4 factor
I3 = np.eye(3)
Rf = np.diag([-1.0, 1.0, -1.0])
cands = {}
for name, fv in (("exp(+pi rho1/2)", expm(math.pi * U.RHO[1] / 2)), ("exp(-pi rho1/2)", expm(-math.pi * U.RHO[1] / 2)),
                 ("exp(+pi rho1)", expm(math.pi * U.RHO[1])), ("identity", np.eye(U.D_V))):
    F = np.kron(np.kron(Rf, Rf), fv)
    comm0 = U.rel_comm(U.operator(xu), F)
    comma = max(U.rel_comm(U.operator(x, a, U.H1), F) for x in (xu - 0.1, xu, xu + 0.1) for a in (0.1, 0.5))
    entry = dict(commutator_a0=comm0, commutator_h1=comma)
    if comm0 < 1e-12 and comma < 1e-12:
        entry["F_on_b_d_rival"] = [complex(np.vdot(v, F @ v)).real for v in (bvec, dvec, r)]
    cands[name] = entry
out["H3"] = cands

# H4: floor handover window against the two-level prediction
h = 1e-6
slope = ((low(U.operator(xu + h), Z0)[0] - low(U.operator(xu + h), B[4])[0])
         - (low(U.operator(xu - h), Z0)[0] - low(U.operator(xu - h), B[4])[0])) / (2 * h)
TWP = np.column_stack([TP, TM])
rows = []
for a in (0.05, 0.1, 0.2, 0.5):
    pred = (16 / 3) * wb * a * a / abs(slope)
    half = max(10 * pred, 1e-3)
    xs = np.linspace(xu - half, xu + half, 4001)
    wt = np.array([np.linalg.norm(TWP.conj().T @ np.linalg.eigh(U.operator(x, a))[1][:, 0]) ** 2 for x in xs])
    inside = xs[(wt > 0.1) & (wt < 0.9)]
    width = float(inside.max() - inside.min()) if inside.size else None
    rows.append(dict(a=a, predicted_width=pred, measured_width=width,
                     ratio=None if width is None else width / pred,
                     window=None if width is None else [float(inside.min()), float(inside.max())]))
out["H4"] = dict(slope_rival_minus_twist=slope, rows=rows)
(HERE / "upper_posthoc.json").write_text(json.dumps(out, indent=2, default=str) + "\n", encoding="utf-8")
print("w_b", wb, "edge", xu)
print("H1", json.dumps(out["H1"], default=str))
print("H2", out["H2"])
print("H3", json.dumps(cands, default=str))
print("H4 slope", slope)
for row in rows:
    print("H4", row)
