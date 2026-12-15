"""Step 1 of the 28 Nov R2 run (g2 = 0.002, s = 0.385, N = 23), recomputed in floating point twice: with the exact
moment matrices and with the floating ones (same trial coefficients, same energies). Reports NaN/inf, whether
B = A2 - 2 rho A1 + rho^2 A0 is positive definite, and the Lehmann lower bounds l_5, l_11 from each."""
import sys, time
import numpy as np
import scipy.linalg as sla
sys.path.insert(0, "scripts")
exec(open(sys.argv[1]).read().split("fb = V.ublock")[0])          # reuse the setup of diag_soft_signs.py (VSCF, exact soft block)
Pv = np.arange(len(V.vi))
Vmats, Ev = R.exact_block_mats(V.vblock, [V.vi[p] for p in Pv], w2t, dr.LV, bv, 0, log=log)
D = R.exact_D(M, w2s, w2t); D2 = D * D
Esum = np.array([[float(eu.mid()) + float(ev.mid()) for ev in Ev] for eu in Eu])
base = sorted(Esum.ravel())
s, N = 0.385, 23
rho = base[N]
C = V.trial(s, N)[:, Pu][:, :, Pv]
C = C / np.sqrt(np.einsum("nij,nij->n", C, C))[:, None, None]
def assemble(Um, Vm):
    Z = np.zeros_like(C)
    gD, gD2 = R.groups_mr(D, Vm), R.groups_mr(D2, Vm)
    DC = R.apply_mr(gD, Um, C)[0]; D2C = R.apply_mr(gD2, Um, C)[0]
    EC = Esum[None] * C
    g = lambda A, B: np.einsum("nij,mij->nm", A, B)
    A0 = g(C, C); A1 = g(C, EC) + s * g(C, DC)
    A2 = g(EC, EC) + s * (g(EC, DC) + g(EC, DC).T) + s * s * g(C, D2C)
    return A0, A1, A2
def lehmann(A0, A1, A2):
    K = A1 - rho * A0; B = A2 - 2 * rho * A1 + rho * rho * A0
    K = (K + K.T) / 2; B = (B + B.T) / 2
    bad = int(np.sum(~np.isfinite(K)) + np.sum(~np.isfinite(B)))
    eb = np.linalg.eigvalsh(B) if bad == 0 else [np.nan]
    if bad or min(eb) <= 0:
        return dict(nonfinite=bad, B_min_eig=float(min(eb)))
    tau = np.sort(sla.eigh(K, B, eigvals_only=True))
    lo = [rho + 1 / t if t < 0 else -np.inf for t in tau]       # l_{N+1-i} from the i-th most negative tau
    lo = lo[::-1]
    return dict(nonfinite=0, B_min_eig=float(min(eb)), l5=float(lo[4]), l11=float(lo[10]), n_neg=int(np.sum(tau < 0)))
Um_ex = {k: (v[0], v[1]) for k, v in Umats.items()}; Vm_ex = {k: (v[0], v[1]) for k, v in Vmats.items()}
Um_fl = {k: (V.U[k][np.ix_(Pu, Pu)], np.zeros((len(Pu), len(Pu)))) for k in Umats}
Vm_fl = {k: (V.V[k][np.ix_(Pv, Pv)], np.zeros((len(Pv), len(Pv)))) for k in Vmats}
for name, Um, Vm in (("exact moments", Um_ex, Vm_ex), ("floating moments", Um_fl, Vm_fl)):
    A0, A1, A2 = assemble(Um, Vm)
    log(f"{name}: rho {rho:.6f}; {lehmann(A0, A1, A2)}")
