"""Which side is right in the degree-8 soft mismatch? For alpha = (0,0,8): the worst entry's size (relative, not just
absolute), and the radial moment of that pair computed three ways: the exact Kummer series with its error bound (the R2
code), the floating Galerkin functions on 220 Gauss nodes, and an independent mpmath quadrature (40 digits) of the
Kummer-function radials with the enclosed energies."""
import sys
import numpy as np
import mpmath as mp
exec(open(sys.argv[1]).read().split("fb = V.ublock")[0])
fb = V.ublock
rfun = np.array([fb.funcs[i][0] for i in idx])
for a in ((0, 0, 8), (8, 0, 0), (0, 1, 7)):
    Ex, Exr = Umats[a]; Fl = V.U[a][np.ix_(Pu, Pu)]
    d = np.abs(Ex - Fl); p, q = np.unravel_index(np.argmax(d), d.shape)
    rel = d / np.maximum(np.abs(Ex), 1e-300)
    big = np.abs(Ex) > 1e-3 * np.abs(Ex).max()
    log(f"alpha {a}: max |exact| {np.abs(Ex).max():.4g}; worst entry ({p},{q}): exact {Ex[p, q]:.10g} +/- {Exr[p, q]:.1e}, "
        f"floating {Fl[p, q]:.10g}, |diff| {d[p, q]:.3g} (relative {rel[p, q]:.2e}); max relative diff over entries "
        f">= 1e-3 x max: {rel[big].max():.2e}")
# the radial pair behind the worst (0,0,8) entry
Ex = Umats[(0, 0, 8)][0]; Fl = V.U[(0, 0, 8)][np.ix_(Pu, Pu)]
p, q = np.unravel_index(np.argmax(np.abs(Ex - Fl)), Ex.shape)
ra, rb = rfun[p], rfun[q]
la, Ea_fl = fb.rad[ra][0], fb.rad[ra][1]; lb, Eb_fl = fb.rad[rb][0], fb.rad[rb][1]
log(f"radial pair: (l={la}, E~{Ea_fl:.6f}) and (l={lb}, E~{Eb_fl:.6f})")
# exact code's radial moment for this pair (normalized), from its own ExactBlock
import helike_sc_r2_moments as rm
from flint import arb
spec = None
import json, glob, os
for f in glob.glob(os.path.join(os.environ["R2_CACHE"], "r2_radial_spectrum_*.json")):
    sp = [(l, arb(e)) for l, e in json.loads(open(f).read())]
    if len(sp) >= 30:
        spec = sp
enc = {}
for l, E in sorted(spec, key=lambda t: (t[0], float(t[1].mid()))):
    enc.setdefault(l, []).append(E)
def match(l, Efl):
    return min(enc[l], key=lambda x: abs(float(x.mid()) - Efl))
Ea, Eb = match(la, Ea_fl), match(lb, Eb_fl)
XB = rm.ExactBlock(arb(w2s), dr.LU, arb(bu), arb(vj), [(la, Ea), (lb, Eb)])
k8 = XB.radial(0, 1, 8)
log(f"exact Kummer moment k=8: {k8.str(20, radius=True)}")
# floating moment
R = np.array([fb.rad[ra][2], fb.rad[rb][2]])
fl8 = float((R[0] * fb.wq * fb.rq ** 10 * R[1]).sum())
sg = np.sign(R[0][np.argmax(np.abs(R[0]) > 1e-8 * np.abs(R[0]).max())]) * np.sign(R[1][np.argmax(np.abs(R[1]) > 1e-8 * np.abs(R[1]).max())])
log(f"floating Galerkin moment k=8 (sign-aligned): {sg * fl8:.15g}")
# independent mpmath quadrature
mp.mp.dps = 40
w = mp.sqrt(mp.mpf(w2s)); L = mp.mpf(dr.LU); c = mp.mpf(vj)
def Rfun(l, E):
    b = l + mp.mpf(3) / 2; aa = b / 2 - (mp.mpf(E) - c) / (2 * w)
    return lambda r: r ** l * mp.exp(-w * r * r / 2) * mp.hyp1f1(aa, b, w * r * r)
fa, fbb = Rfun(la, Ea.mid().str(30, radius=False)), Rfun(lb, Eb.mid().str(30, radius=False))
na = mp.sqrt(mp.quad(lambda r: r * r * fa(r) ** 2, [0, 1, 2, 3, 4, L]))
nb = mp.sqrt(mp.quad(lambda r: r * r * fbb(r) ** 2, [0, 1, 2, 3, 4, L]))
m8 = mp.quad(lambda r: r ** 10 * fa(r) * fbb(r), [0, 1, 2, 3, 4, L]) / (na * nb)
log(f"mpmath quadrature k=8 (40 digits, enclosure midpoints): {mp.nstr(m8, 20)}")
log(f"exact - mpmath: {float(mp.mpf(k8.mid().str(30, radius=False)) - m8):.3e}; floating - mpmath: {float(sg * fl8 - m8):.3e}")
