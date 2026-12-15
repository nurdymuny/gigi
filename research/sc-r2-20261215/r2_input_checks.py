"""R2 input checks for one control (read-only; nothing here changes the run):
 1. the frozen rho_C from the Temple receipt, converted to the Lehmann convention (minus V_bg, in Arb);
 2. the Lemma R windows at that rho_C;
 3. the base frequencies: the double passed to the exact blocks lies at or below the interval lower end;
 4. completeness of the enumerated base list below the first step's rho (the radial caches hold every level below
    their cut, for every l: the Pruefer count of R1.4).
usage: r2_input_checks.py <diag_soft_signs-style setup> <g2> <N1> <rho_used>"""
import sys, json, glob, os
import numpy as np
setup, G2, N1, RHO_USED = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
src = open(setup).read().split("fb = V.ublock")[0]
src = src.replace('g2, fold, vj, bu, bv, cut = 0.002, (0.36, 0.17), "-0.000939", "0.046285", "0.003756", 10.0',
                  os.environ["R2_SETUP"])
exec(src)
from flint import arb
print(f"=== g2 = {g2}, fold {fold}, vj {vj}, beta {bu}/{bv}, soft cut {cut}")
# 1. frozen rho_C
T = json.load(open("research/temple-20261125/cone_temple_c31aab8e.json"))
ctrl = [c for c in T["results"]["controls"] if abs(c["g2"] - g2) < 1e-12]
for c in ctrl:
    print(f"  Temple receipt Mq {c['Mq']}: rho_C in {c['decision']['rho_c']}, verdict {c['decision']['verdict']}")
hi = max(c["decision"]["rho_c"][1] for c in ctrl)
rhoC = arb(repr(hi))                                         # the larger threshold covers both Mq (S_C is monotone in rho)
tau = rhoC - M.V0
import helike_sc_outside as O
tau_rec = O.tau_C(M)
print(f"  frozen rho_C = {hi!r} (upper end, larger of the Mq values); V_bg = {M.V0.str(20, radius=True)}")
print(f"  frozen tau = rho_C - V_bg = {tau.str(20, radius=True)}; recomputed tau (R1.9.2) = {tau_rec.str(12, radius=True)}; "
      f"frozen - recomputed = {float((tau - tau_rec).mid()):+.3e}")
# 2. Lemma R windows
for c in ctrl:
    st = {s["name"]: s for s in c["states"]}
    mu = {m[0]: m[1] for m in c["decision"]["mu"]}
    def up(n):
        s = st[n]; return s["center"] + s["s"][1] + mu[n][1] + s["r_upper"]
    print(f"  Mq {c['Mq']}: window upper ends (centre + s + mu + r): helike+ {up('helike_plus'):.6f}, helike- {up('helike_minus'):.6f}, "
          f"competitor {up('competitor'):.6f}, ground {up('ground'):.6f}; all below frozen rho_C {hi:.6f}: "
          f"{all(up(n) < hi for n in ('helike_plus', 'helike_minus', 'competitor', 'ground'))}; lemma3 {c['decision']['lemma3']}")
# 3. base frequencies
w2min_s = min(M.w2[:3], key=lambda x: float(x.mid())) - arb(str(fold[0]))
w2min_t = min(M.w2[3:], key=lambda x: float(x.mid())) - arb(str(fold[1]))
print(f"  w2s used {w2s!r} <= lower end of w2_min - a: {bool(arb(w2s) <= w2min_s)}; w2t used {w2t!r} <= w2_min - b: {bool(arb(w2t) <= w2min_t)}")
# 4. completeness below the first step's rho
Pv = np.arange(len(V.vi))
Vmats, Ev = R.exact_block_mats(V.vblock, [V.vi[p] for p in Pv], w2t, dr.LV, bv, 0, log=lambda s: None)
def block_info(fblock, idx, w2, L, beta, c):
    used = sorted({fblock.funcs[i][0] for i in idx})
    ecut = max(fblock.rad[r][1] for r in used) + 0.5
    import hashlib
    key = hashlib.sha256(repr((w2, L, beta, c, ecut, R.ctx.prec)).encode()).hexdigest()[:16]
    spec = [(l, arb(e)) for l, e in json.loads(open(os.path.join(os.environ["R2_CACHE"], f"r2_radial_spectrum_{key}.json")).read())]
    enc = {}
    for l, E in sorted(spec, key=lambda t: (t[0], float(t[1].mid()))):
        enc.setdefault(l, []).append(E)
    order = {}
    for r, (l, E, _) in enumerate(fblock.rad):
        order.setdefault(l, []).append(r)
    matched = {(fblock.rad[r][0], order[fblock.rad[r][0]].index(r)) for r in used}
    unmatched = [(l, k, E) for l in enc for k, E in enumerate(enc[l]) if (l, k) not in matched]
    X = min([float(E.lower()) for _, _, E in unmatched] + [ecut])
    emin = min(float(E.lower()) for _, E in spec)
    return dict(ecut=ecut, n_spec=len(spec), n_used=len(used), unmatched=[(l, k, float(E.mid())) for l, k, E in unmatched][:6], X=X, emin=emin)
iu = block_info(V.ublock, idx, w2s, dr.LU, bu, vj)
iv = block_info(V.vblock, [V.vi[p] for p in Pv], w2t, dr.LV, bv, 0)
print(f"  soft: {iu['n_spec']} enclosed radial levels below ecut {iu['ecut']:.4f} (all l), {iu['n_used']} used; first unused level >= {iu['X']:.6f} "
      f"{iu['unmatched']}; lowest level {iu['emin']:.6f}")
print(f"  stiff: {iv['n_spec']} enclosed radial levels below ecut {iv['ecut']:.4f}, {iv['n_used']} used; first unused level >= {iv['X']:.6f} "
      f"{iv['unmatched']}; lowest level {iv['emin']:.6f}")
B = min(iu["X"] + iv["emin"], iu["emin"] + iv["X"])
lows = sorted(float(eu.lower()) + float(ev.lower()) for eu in Eu for ev in Ev)     # sum of lower ends: a lower end of the sum
print(f"  the enumerated product list is complete below B = {B:.6f}; its (N+1) = {N1 + 1}-th smallest lower end is {lows[N1]:.9f}")
print(f"  rho used at step 1 = {RHO_USED!r}: rho <= min(B, that lower end): {RHO_USED <= min(B, lows[N1])}")
