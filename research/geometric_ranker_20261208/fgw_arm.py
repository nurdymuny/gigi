"""Fused Gromov-Wasserstein arm: structured objects for spectra and candidates, and their FGW distance.

Mathematics: docs/research/geometric-ranker-20261208/mathematics.pdf (Sections 2-4, with the q = 2 amendment).
Objects (V, mu, phi, C): finite nodes, probability weights, a feature (ion m/z or the void) and a structure metric.
  Feature metric d_Omega(x, y) = min(|x - y| / TAU, 2 LAM); d(x, void) = LAM; d(void, void) = 0      (Lemma 1)
  Spectrum structure: shortest paths on peaks (and precursor nodes) with edge cost 1 + min_l |dm - l| / TAU_S over
    the fixed loss library, capped at CAP; void at CAP from all.                                  (Lemma 2)
  Candidate structure: nodes (mass class A, H shift k, adduct a). C = Hausdorff_cut(A, B) + |k - k'| within an
    adduct, CAP across adducts, capped at CAP; void at CAP. Hausdorff over fragments with the cut metric
    |cuts(f) xor cuts(g)| + [f != g] is a metric on distinct classes, and the L1 sum with |k - k'| keeps it one.
Distance (q = 2, the computable case): FGW^2 = min_pi (1 - alpha) <d_Omega^2, pi> + alpha sum |C_q - C_c|^2 pi pi,
  solved by POT's conditional gradient from the product coupling (alpha > 0) or exactly by network simplex (alpha = 0).
  Score = sqrt(FGW^2). Vayer et al. (Algorithms 13 (2020) 212, Thm 1): for q = 2 the triangle inequality holds with
  factor 2, so score(q, c) <= 2 score(q, c') + 2 FGW(c, c')."""
import numpy as np
import ot
from scipy.sparse.csgraph import shortest_path

TAU = 0.01        # Da, feature scale (as in the Riemannian arm)
TAU_S = 0.01      # Da, loss-match scale on the spectrum side
LAM = 1.5         # void cost, in units of TAU; a peak matched within 1.5 tau is cheaper than leaving it unexplained
CAP = 6.0         # structure cap (cleavage steps)
RHO = 0.1         # precursor / root weight
NU = 0.3          # void weight on each side
H_SHIFTS = (-2, -1, 0, 1, 2)


class SObject:
    """A structured object: features x (nan = void), weights w (sum 1), structure metric C."""
    __slots__ = ("x", "w", "C")

    def __init__(self, x, w, C):
        self.x, self.w, self.C = np.asarray(x, float), np.asarray(w, float), np.asarray(C, float)


def feature_cost(xq, xc):
    """d_Omega(a, b)^2 for all pairs (nan = void)."""
    a = xq[:, None]; b = xc[None, :]
    d = np.minimum(np.abs(a - b) / TAU, 2 * LAM)
    va, vb = np.isnan(a), np.isnan(b)
    d = np.where(va & vb, 0.0, np.where(va | vb, LAM, d))
    return d * d


def spectrum_object(spectra, precursors_by_adduct, losses):
    """spectra: list of dict(mz, sqrt_i); precursors_by_adduct: {adduct: precursor m/z}; losses: library masses."""
    usable = [s for s in spectra if len(s["mz"]) and s["sqrt_i"].sum() > 0]
    if not usable:
        return None
    xs, ws = [], []
    for s in usable:
        xs.append(np.asarray(s["mz"], float)); ws.append((1 - RHO - NU) * s["sqrt_i"] / s["sqrt_i"].sum() / len(usable))
    ad = sorted(precursors_by_adduct)
    x = np.concatenate(xs + [np.array([precursors_by_adduct[a] for a in ad])])
    w = np.concatenate(ws + [np.full(len(ad), RHO / len(ad))])
    L = np.asarray(sorted(losses), float)
    dm = np.abs(x[:, None] - x[None, :])
    # min over the library of |dm - l|, vectorised through a sorted search
    ix = np.clip(np.searchsorted(L, dm), 1, len(L) - 1)
    mis = np.minimum(np.abs(dm - L[ix - 1]), np.abs(dm - L[ix]))
    edge = 1.0 + mis / TAU_S
    edge[edge > CAP] = 0.0                      # absent edge (shortest_path treats 0 off-diagonal as no edge)
    np.fill_diagonal(edge, 0.0)
    sp = shortest_path(edge, method="D", directed=False)
    C = np.minimum(sp, CAP)
    n = len(x)
    Cf = np.full((n + 1, n + 1), CAP); Cf[:n, :n] = C; Cf[n, n] = 0.0
    return SObject(np.append(x, np.nan), np.append(w, NU), Cf)


def _cut_matrix(cuts):
    """Fragment cut metric |a xor b| + [a != b as fragments] for cut tuples of length <= 2 (padded with -1)."""
    P = np.full((len(cuts), 2), -1, np.int64)
    for i, c in enumerate(cuts):
        P[i, :len(c)] = c
    size = (P >= 0).sum(1)
    inter = np.zeros((len(cuts), len(cuts)), np.int64)
    for a in range(2):
        for b in range(2):
            inter += (P[:, None, a] == P[None, :, b]) & (P[:, None, a] >= 0)
    D = size[:, None] + size[None, :] - 2 * inter + 1
    np.fill_diagonal(D, 0)
    return D.astype(float)


def class_hausdorff(fragments):
    """Mass classes (rounded mass) and the Hausdorff distance between their fragment sets under the cut metric."""
    rounded = np.array([f.rounded for f in fragments])
    classes, inv = np.unique(rounded, return_inverse=True)
    D = _cut_matrix([f.cuts for f in fragments])
    k = len(classes)
    # directed distances: for each fragment, the nearest fragment in each class
    nearest = np.full((len(fragments), k), np.inf)
    for c in range(k):
        nearest[:, c] = D[:, inv == c].min(1)
    H1 = np.full((k, k), 0.0)
    for c in range(k):
        H1[c] = nearest[inv == c].max(0)       # sup over a in class c of dist(a, class d)
    H = np.maximum(H1, H1.T)
    np.fill_diagonal(H, 0.0)
    return classes, H


def candidate_object(classes, H, root_class, adduct_deltas, h_mass):
    """Nodes (class, H shift) per adduct; root (uncut) class gets extra weight RHO; void last."""
    k = len(classes); s = len(H_SHIFTS); A = len(adduct_deltas)
    shifts = np.array(H_SHIFTS, float)
    block = (H[:, None, :, None] + np.abs(shifts[None, :, None, None] - shifts[None, None, None, :])).reshape(k * s, k * s)
    block = np.minimum(block, CAP)
    n = k * s * A
    C = np.full((n + 1, n + 1), CAP)
    x = np.empty(n); w = np.empty(n)
    base_w = np.full(k * s, (1 - RHO - NU) / (k * s))
    base_w[root_class * s + H_SHIFTS.index(0)] += RHO
    for a, d in enumerate(adduct_deltas):
        sl = slice(a * k * s, (a + 1) * k * s)
        C[sl, sl] = block
        x[sl] = (classes[:, None] + d + shifts[None, :] * h_mass).ravel()
        w[sl] = base_w / A
    C[n, n] = 0.0
    return SObject(np.append(x, np.nan), np.append(w, NU), C)


def round_to_marginals(T, a, b):
    """Altschuler, Weed and Rigollet (2017), Algorithm 2: a feasible coupling with marginals exactly (a, b)."""
    T = np.asarray(T, float).copy()
    r = np.minimum(a / np.maximum(T.sum(1), 1e-300), 1.0); T *= r[:, None]
    s = np.minimum(b / np.maximum(T.sum(0), 1e-300), 1.0); T *= s[None, :]
    ea, eb = a - T.sum(1), b - T.sum(0)
    if ea.sum() > 0:
        T += np.outer(ea, eb) / ea.sum()
    return T


def _fw(M, q, c, alpha, G0, max_iter, tol):
    T, log = ot.gromov.fused_gromov_wasserstein(M, q.C, c.C, q.w, c.w, loss_fun="square_loss", alpha=alpha, G0=G0,
                                                max_iter=max_iter, tol_rel=tol, tol_abs=tol, log=True)
    return float(log["fgw_dist"]), T


def fgw(q: SObject, c: SObject, alpha, max_iter=500, tol=1e-10, return_plan=False):
    """Score sqrt(FGW^2) (q = 2). alpha = 0 is the exact transport problem.
    alpha > 0: conditional gradient from three deterministic starts, keeping the lowest objective (every value is the
    objective at a feasible coupling, so the minimum is the tightest upper bound on FGW^2 found):
      (i) the product coupling, (ii) the exact optimal transport plan of the feature cost alone,
      (iii) the entropic FGW plan (epsilon = 0.05 x the median feature cost, 200 iterations), rounded to the exact
      marginals (Altschuler, Weed and Rigollet 2017)."""
    M = feature_cost(q.x, c.x)
    if alpha == 0:
        T = ot.emd(q.w, c.w, M)
        val = float((M * T).sum())
        return (float(np.sqrt(max(val, 0.0))), T) if return_plan else float(np.sqrt(max(val, 0.0)))
    starts = [np.outer(q.w, c.w), ot.emd(q.w, c.w, M)]
    try:
        eps = 0.05 * float(np.median(M)) + 1e-6
        Te = ot.gromov.entropic_fused_gromov_wasserstein(M, q.C, c.C, q.w, c.w, loss_fun="square_loss", alpha=alpha,
                                                         epsilon=eps, max_iter=200)
        if np.all(np.isfinite(Te)) and Te.sum() > 0:
            Te = round_to_marginals(Te, q.w, c.w)
            if np.allclose(Te.sum(1), q.w, atol=1e-12) and np.allclose(Te.sum(0), c.w, atol=1e-12):
                starts.append(Te)
    except Exception:  # noqa: BLE001  (entropic start is optional; the other two always exist)
        pass
    best, bestT = np.inf, None
    for G0 in starts:
        v, T = _fw(M, q, c, alpha, G0, max_iter, tol)
        if v < best:
            best, bestT = v, T
    s = float(np.sqrt(max(best, 0.0)))
    return (s, bestT) if return_plan else s


def objective(q: SObject, c: SObject, alpha, T):
    """The FGW^2 objective at a coupling T (for the exactness gate)."""
    M = feature_cost(q.x, c.x)
    lin = float((M * T).sum())
    L = (q.C[:, :, None, None] - c.C[None, None, :, :]) ** 2           # small instances only
    quad = float(np.einsum("ijkl,ik,jl->", L, T, T))
    return (1 - alpha) * lin + alpha * quad
