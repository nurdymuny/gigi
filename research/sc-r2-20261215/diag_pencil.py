"""Run R2's verified_lehmann on the step-1 interval matrices (exactly as main() assembles them) and trace the NaN."""
import sys, math
import numpy as np
sys.path.insert(0, "scripts")
exec(open(sys.argv[1]).read().split("fb = V.ublock")[0])
Pv = np.arange(len(V.vi))
Vmats, Ev = R.exact_block_mats(V.vblock, [V.vi[p] for p in Pv], w2t, dr.LV, bv, 0, log=log)
D = R.exact_D(M, w2s, w2t); D2 = D * D
gD, gD2 = R.groups_mr(D, Vmats), R.groups_mr(D2, Vmats)
Esum = [[eu + ev for ev in Ev] for eu in Eu]
Em = np.array([[float(x.mid()) for x in row] for row in Esum]); Er = np.array([[float(x.rad()) + abs(float(x.mid())) * 2 * R.EPS for x in row] for row in Esum])
base = sorted((x for row in Esum for x in row), key=lambda x: float(x.mid()))
s, N = 0.385, 23
rho = float(base[N].lower())
C = V.trial(s, N)[:, Pu][:, :, Pv]
C = C / np.sqrt(np.einsum("nij,nij->n", C, C))[:, None, None]
Z = np.zeros_like(C)
DCm, DCr = R.apply_mr(gD, Umats, C); D2Cm, D2Cr = R.apply_mr(gD2, Umats, C)
ECm, ECr = Em[None] * C, Er[None] * np.abs(C)
A0 = R.gram_mr(C, Z, C, Z)
CEC = R.gram_mr(C, Z, ECm, ECr); CDC = R.gram_mr(C, Z, DCm, DCr)
A1 = (CEC[0] + s * CDC[0], CEC[1] + s * CDC[1] + 4 * R.EPS * np.abs(CEC[0] + s * CDC[0]))
EE = R.gram_mr(ECm, ECr, ECm, ECr); ED = R.gram_mr(ECm, ECr, DCm, DCr); CD2C = R.gram_mr(C, Z, D2Cm, D2Cr)
A2m = EE[0] + s * (ED[0] + ED[0].T) + s * s * CD2C[0]
A2r = EE[1] + s * (ED[1] + ED[1].T) + s * s * CD2C[1] + 8 * R.EPS * np.abs(A2m)
for nm, (m_, r_) in (("A0", A0), ("A1", A1), ("A2", (A2m, A2r))):
    log(f"{nm}: finite mid {np.isfinite(m_).all()}, finite rad {np.isfinite(r_).all()}, max rad {np.nanmax(r_):.2e}, symmetric to {np.abs(m_ - m_.T).max():.1e}")
from flint import arb, arb_mat
a0, a1, a2 = R.arbmat(*A0), R.arbmat(*A1), R.arbmat(A2m, A2r)
rb = arb(rho)
K = a1 - a0 * rb; B = a2 - a1 * (2 * rb) + a0 * (rb * rb)
Km = np.array([[float(K[i, j].mid()) for j in range(N)] for i in range(N)]); Bm = np.array([[float(B[i, j].mid()) for j in range(N)] for i in range(N)])
log(f"Km finite {np.isfinite(Km).all()}, Bm finite {np.isfinite(Bm).all()}, B eig min {np.linalg.eigvalsh((Bm + Bm.T) / 2).min():.3e}")
from scipy.linalg import eigh
lam, X = eigh((Km + Km.T) / 2, (Bm + Bm.T) / 2)
log(f"lam finite {np.isfinite(lam).all()}, range [{lam.min():.4f}, {lam.max():.4f}]; X finite {np.isfinite(X).all()}, |X| max {np.abs(X).max():.2e}")
Xa = arb_mat([[arb(float(X[i, j])) for j in range(N)] for i in range(N)])
XtB = Xa.transpose() * B * Xa
bad = [(i, j, str(XtB[i, j])) for i in range(N) for j in range(N) if not math.isfinite(float(XtB[i, j].mid())) or not math.isfinite(float(XtB[i, j].rad()))]
log(f"X^T B X: non-finite entries {len(bad)} {bad[:3]}; diag sample {[str(XtB[i, i])[:40] for i in range(3)]}")
try:
    lo, dg = R.verified_lehmann(A0, A1, (A2m, A2r), rho)
    log(f"verified_lehmann: l5 {lo[4]}, l11 {lo[10]}, {dg}")
except Exception as e:
    log(f"verified_lehmann raised {type(e).__name__}: {e}")
