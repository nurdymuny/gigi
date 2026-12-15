"""R2.1c as replaced by amendment 3: at the scored run's constants, find the worst exact-vs-floating soft entry over all
monomials, report it relative to its size, and check the exact radial moment of that pair against an independent
40-digit mpmath quadrature of the Kummer radials (the gate: agreement within the exact moment's radius plus 1e-12).
Uses the run's own cached enclosures (R2_CACHE) and the driver's own setup (directed rounding, the same constants).
usage (repo root): R2_CACHE=research/sc-r2-20261215/cache python3.11 research/sc-r2-20261215/gate_r21c.py G2 FOLD VJ BU BV
"""
import math
import sys

import mpmath as mp
import numpy as np

sys.path.insert(0, "scripts")
from flint import arb

import helike_sc_r1 as r1
import helike_sc_r2_lehmann as R
import helike_sc_r2_moments as rm

g2, fold, vj, bu, bv = float(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
log = lambda s: print(s, flush=True)
import dryrun_helike_sc_lehmann_homotopy as dr
import estimate_helike_sc_gbase as gb
import vscf_helike_sc_lehmann as vs
fa, fb = (float(x) for x in fold.split(","))
M = r1.Model(g2)
w2s = R.down(min(M.w2[:3], key=lambda x: float(x.mid())) - arb(fold.split(",")[0]))
w2t = R.down(min(M.w2[3:], key=lambda x: float(x.mid())) - arb(fold.split(",")[1]))
vs.FOLD = (fa, fb)
gb.curvature = lambda m, L, rng, n=0: (float(vj), float(vj), float(bu))
_Block = dr.Block


class FaceBlock(_Block):
    def __init__(self, w2r, L, beta, shift, ecut, K=dr.K_RAD):
        w2r = w2s if L == dr.LU else w2t
        super().__init__(w2r, L, float(bu) if L == dr.LU else float(bv), shift, ecut, K)


dr.Block = FaceBlock
V = vs.VSCF(g2, dict(gb.CONTROLS)[g2], lambda s: None)
Pu = np.flatnonzero(V.Eu < 10.0)
idx = [V.ui[p] for p in Pu]
Umats, Eu, info = R.exact_block_mats(V.ublock, idx, w2s, dr.LU, bu, vj, log=lambda s: None)
fbk = V.ublock
rfun = np.array([fbk.funcs[i][0] for i in idx])
worst = (0.0, None, None)
for a in Umats:
    if a not in V.U:
        continue
    d = np.abs(Umats[a][0] - V.U[a][np.ix_(Pu, Pu)])
    p, q = np.unravel_index(np.argmax(d), d.shape)
    if d[p, q] > worst[0]:
        worst = (float(d[p, q]), a, (p, q))
dmax, a, (p, q) = worst
ex = Umats[a][0][p, q]
rel = max(float((np.abs(Umats[b][0] - V.U[b][np.ix_(Pu, Pu)]) / np.maximum(np.abs(Umats[b][0]), 1e-300))
                [np.abs(Umats[b][0]) >= 1e-3 * np.abs(Umats[b][0]).max()].max()) for b in Umats if b in V.U)
log(f"g2 = {g2}: worst soft entry over all monomials: alpha {a}, entry ({p},{q}), exact {ex:.10g}, |exact - floating| "
    f"{dmax:.3g} (relative {dmax / abs(ex):.2e}); largest relative difference over entries >= 1e-3 x max: {rel:.2e}")
ra, rb = rfun[p], rfun[q]
la, Ea_fl = fbk.rad[ra][0], fbk.rad[ra][1]
lb, Eb_fl = fbk.rad[rb][0], fbk.rad[rb][1]
k = sum(a)
# the exact moment of that pair, from the run's own enclosures
import json, os, hashlib
used = sorted({fbk.funcs[i][0] for i in idx})
ecut = max(fbk.rad[r][1] for r in used) + 0.5
key = hashlib.sha256(repr((w2s, dr.LU, bu, vj, ecut, R.ctx.prec)).encode()).hexdigest()[:16]
spec = [(l, arb(e)) for l, e in json.loads(open(os.path.join(os.environ["R2_CACHE"], f"r2_radial_spectrum_{key}.json")).read())]
enc = {}
for l, E in sorted(spec, key=lambda t: (t[0], float(t[1].mid()))):
    enc.setdefault(l, []).append(E)
Ea = min(enc[la], key=lambda x: abs(float(x.mid()) - Ea_fl))
Eb = min(enc[lb], key=lambda x: abs(float(x.mid()) - Eb_fl))
XB = rm.ExactBlock(arb(w2s), dr.LU, arb(bu), arb(vj), [(la, Ea), (lb, Eb)])
mk = XB.radial(0, 1, k)
log(f"  pair (l={la}, E~{Ea_fl:.6f}) and (l={lb}, E~{Eb_fl:.6f}), k = {k}: exact Kummer moment {mk.str(20, radius=True)}")
mp.mp.dps = 40
w = mp.sqrt(mp.mpf(repr(w2s)))
L = mp.mpf(dr.LU)
c = mp.mpf(vj)


def Rfun(l, E):
    b = l + mp.mpf(3) / 2
    aa = b / 2 - (mp.mpf(E) - c) / (2 * w)
    return lambda r: r ** l * mp.exp(-w * r * r / 2) * mp.hyp1f1(aa, b, w * r * r)


fA, fB = Rfun(la, Ea.mid().str(30, radius=False)), Rfun(lb, Eb.mid().str(30, radius=False))
nodes = [0, 1, 2, 3, 4, L]
nA = mp.sqrt(mp.quad(lambda r: r * r * fA(r) ** 2, nodes))
nB = mp.sqrt(mp.quad(lambda r: r * r * fB(r) ** 2, nodes))
mq = mp.quad(lambda r: r ** (2 + k) * fA(r) * fB(r), nodes) / (nA * nB)
diff = abs(float(mp.mpf(mk.mid().str(30, radius=False)) - mq))
ok = diff <= float(mk.rad()) + 1e-12 * max(1.0, abs(float(mq)))
log(f"  mpmath quadrature (40 digits, at the enclosure midpoints): {mp.nstr(mq, 20)}; |exact - quadrature| {diff:.2e} "
    f"(radius {float(mk.rad()):.1e}) -> R2.1c {'PASS' if ok else 'FAIL'}")
