"""Diagnose the 28 Nov R2 soft-block mismatch (0.325): are the exact and floating monomial matrices equal up to one sign
per radial function (a sign-convention fault in exact_block_mats), or do they differ in substance?"""
import math, sys, time
import numpy as np
sys.path.insert(0, "scripts")
import helike_sc_r2_lehmann as R
from flint import arb
import helike_sc_r1 as r1

g2, fold, vj, bu, bv, cut = 0.002, (0.36, 0.17), "-0.000939", "0.046285", "0.003756", 10.0
log = lambda s: print(s, flush=True)
import dryrun_helike_sc_lehmann_homotopy as dr, estimate_helike_sc_gbase as gb, vscf_helike_sc_lehmann as vs
M = r1.Model(g2)
w2s = float(arb((min(M.w2[:3], key=lambda x: float(x.mid())) - arb(str(fold[0]))).lower()))
w2t = float(arb((min(M.w2[3:], key=lambda x: float(x.mid())) - arb(str(fold[1]))).lower()))
vs.FOLD = fold
gb.curvature = lambda m, L, rng, n=0: (float(vj), float(vj), float(bu))
_Block = dr.Block
class FaceBlock(_Block):
    def __init__(self, w2r, L, beta, shift, ecut, K=dr.K_RAD):
        w2r = w2s if L == dr.LU else w2t
        super().__init__(w2r, L, float(bu) if L == dr.LU else float(bv), shift, ecut, K)
dr.Block = FaceBlock
E0 = dict(gb.CONTROLS)[g2]
V = vs.VSCF(g2, E0, log)
Pu = np.flatnonzero(V.Eu < cut)
idx = [V.ui[p] for p in Pu]
Umats, Eu = R.exact_block_mats(V.ublock, idx, w2s, dr.LU, bu, vj, log=log)
fb = V.ublock
rfun = np.array([fb.funcs[i][0] for i in idx])          # radial function of each basis function
worst = []
for k in sorted(V.U):
    if k not in Umats:
        continue
    Ex = Umats[k][0]; Fl = V.U[k][np.ix_(Pu, Pu)]
    worst.append((float(np.abs(Ex - Fl).max()), k))
worst.sort(reverse=True)
log(f"largest |exact - floating| by monomial: {[(round(w, 4), k) for w, k in worst[:6]]}")
# fit one sign per radial function: s_a s_b Ex_ab ~ Fl_ab over all monomials
R_ = sorted(set(rfun.tolist()))
pos = {r: i for i, r in enumerate(R_)}
s = np.ones(len(R_))
for it in range(5):
    for r in R_:
        votes = 0.0
        for w, k in worst:
            Ex = Umats[k][0]; Fl = V.U[k][np.ix_(Pu, Pu)]
            rows = np.flatnonzero(rfun == r)
            for i in rows:
                sb = s[[pos[x] for x in rfun]]
                votes += float(np.sum(Fl[i] * Ex[i] * sb))
        s[pos[r]] = 1.0 if votes >= 0 else -1.0
flip = [r for r in R_ if s[pos[r]] < 0]
sv = s[[pos[x] for x in rfun]]
after = max(float(np.abs(np.outer(sv, sv) * Umats[k][0] - V.U[k][np.ix_(Pu, Pu)]).max()) for w, k in worst)
log(f"radial functions whose sign the fit flips: {len(flip)} of {len(R_)}: {[(fb.rad[r][0], round(fb.rad[r][1], 4)) for r in flip]}")
log(f"max |exact - floating| after the sign fit: {after:.2e} (before {worst[0][0]:.2e})")
