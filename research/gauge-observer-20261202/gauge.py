"""Registered test: the gauge is an observer (docs/research/the-gauge-is-an-observer-prereg-2026-12-02.md).
A(alpha) = H + alpha G G*, the slice S = H compressed to ker G*. GA0-GA4. Writes gauge.json beside this script."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "charge-parity-20261202"))
import sectors as SEC  # noqa: E402  (hash-checks the builder)
from sectors import Sector, twist_formula, src, C, F, SPIN, I3, TV, Y  # noqa: E402

ALPHAS = [0.5, 1, 2, 4, 16, 64, 128]
XS = [-4.0, -3.0, -1.0, 0.0]
EDGE_A1 = {0: -4.6115842483, 4: -0.3715817251504504}


class GSector(Sector):
    def HG(self, x):
        M = [x * I3[0], Y * I3[1], Y * I3[2]]
        h, g = src.hessian_and_gauge(C, [TV, 1.0, 1.0], F, M, self.rho)
        return 0.5 * (h + h.conj().T), g

    def blocks(self):
        out = {}
        for c2 in sorted(set(self.q2.tolist())):
            if abs(c2) != self.T2:
                out[c2] = self.V[:, self.q2 == c2]
        return out

    def parts(self, x):
        H, G = self.HG(x)
        U, s, _ = np.linalg.svd(G, full_matrices=True)
        r = int(np.sum(s > 1e-10 * s.max()))
        Q, P = U[:, :r], U[:, r:]
        return H, G, Q, P

    def floor_nontwist(self, x, alpha=None):
        """min over non-twist charge blocks of the lowest eigenvalue of A(alpha) (alpha=None: of the slice S)."""
        H, G = self.HG(x)
        best, arg = np.inf, None
        for c2, B in self.blocks().items():
            if alpha is None:
                Gb = G.conj().T @ B
                _, s, Vh = np.linalg.svd(Gb, full_matrices=True)
                rk = int(np.sum(s > 1e-10 * max(s.max(), 1e-300))) if s.size else 0
                N = Vh[rk:].conj().T
                if N.shape[1] == 0:
                    continue
                Pc = B @ N
                e = np.linalg.eigvalsh(Pc.conj().T @ H @ Pc)[0]
            else:
                A = H + alpha * G @ G.conj().T
                e = np.linalg.eigvalsh(B.conj().T @ A @ B)[0]
            if e < best:
                best, arg = e, c2
        return best, arg


def edge(sec, alpha, start, stop, step):
    f = lambda x: sec.floor_nontwist(x, alpha)[0] - twist_formula(x, sec.j)  # noqa: E731
    xs = np.arange(start, stop, step)
    prev = f(xs[0])
    for a, b in zip(xs[:-1], xs[1:]):
        cur = f(b)
        if np.sign(cur) != np.sign(prev):
            return brentq(f, a, b, xtol=1e-14, rtol=4 * np.finfo(float).eps)
        prev = cur
    return None


def schur_c(sec, x, comp_charge):
    """First-order Schur coefficient c = -v* C K^-1 C* v for the competitor's slice vector, built inside its own
    charge block (degenerate +-charge pairs would otherwise mix)."""
    H, G, Q, P = sec.parts(x)
    K = Q.conj().T @ G @ G.conj().T @ Q
    B = sec.blocks()[comp_charge]
    _, s, Vh = np.linalg.svd(G.conj().T @ B, full_matrices=True)
    rk = int(np.sum(s > 1e-10 * max(s.max(), 1e-300))) if s.size else 0
    Pc = B @ Vh[rk:].conj().T
    w, V = np.linalg.eigh(Pc.conj().T @ H @ Pc)
    v = Pc @ V[:, 0]
    Cv = Q.conj().T @ H @ v
    c = -float(np.real(Cv.conj() @ np.linalg.solve(K, Cv)))
    return c, float(w[0])


def main():
    out = dict(registration="docs/research/the-gauge-is-an-observer-prereg-2026-12-02.md", alphas=ALPHAS, sectors={})
    secs = {}
    ga0, ga1 = True, True
    for j in range(13):
        s = GSector(j)
        assert s.fit(), f"charge fit failed in sector {j}"
        secs[j] = s
        H, G, Q, P = s.parts(-3.0)
        qr = np.linalg.eigvalsh(Q.conj().T @ s.Q @ Q)
        maxq = float(np.abs(qr).max())
        proj = float(np.linalg.norm(Q.conj().T @ s.TWP))
        ok0 = abs(maxq - (s.l + 1)) < 1e-9 and proj < 1e-12
        dev = 0.0
        for x in XS:
            H, G, Q, P = s.parts(x)
            ref = twist_formula(x, j)
            tw_S = np.linalg.eigvalsh(s.TWP.conj().T @ H @ s.TWP)
            dev = max(dev, float(np.abs(tw_S - ref).max() / abs(ref)))
            for a in ALPHAS:
                A = H + a * G @ G.conj().T
                tw = np.linalg.eigvalsh(s.TWP.conj().T @ A @ s.TWP)
                resid = np.linalg.norm(A @ s.TWP - s.TWP @ (s.TWP.conj().T @ A @ s.TWP)) / np.linalg.norm(A)
                dev = max(dev, float(np.abs(tw - ref).max() / abs(ref)), float(resid))
        ok1 = dev < 1e-10
        ga0 &= ok0; ga1 &= ok1
        out["sectors"][j] = dict(max_gauge_charge=maxq, l_plus_1=s.l + 1, twist_projection=proj, GA0=bool(ok0),
                                 twist_max_relative_deviation=dev, GA1=bool(ok1))
        print(f"j={j:2d} GA0 {ok0} (max |q| {maxq:.3f}, proj {proj:.1e})  GA1 {ok1} (dev {dev:.1e})", flush=True)
    out["GA0"], out["GA1"] = bool(ga0), bool(ga1)

    res = {}
    for j, (lo, hi, st, name) in {0: (-3.0, -6.0, -0.02, "lower"), 4: (-2.0, 0.5, 0.01, "upper")}.items():
        s = secs[j]
        xS = edge(s, None, lo, hi, st)
        _, comp = s.floor_nontwist(xS + (0.001 if name == "upper" else -0.001), None)
        c, lamS = schur_c(s, xS, comp)
        h = 1e-6
        dS = ((s.floor_nontwist(xS + h)[0] - twist_formula(xS + h, j)) - (s.floor_nontwist(xS - h)[0] - twist_formula(xS - h, j))) / (2 * h)
        lam = {}
        H, G = s.HG(xS)
        B = s.blocks()[comp]
        for a in ALPHAS:
            lam[a] = float(np.linalg.eigvalsh(B.conj().T @ (H + a * G @ G.conj().T) @ B)[0])
        f = {a: a * (lam[a] - lamS) for a in ALPHAS}
        rich_c = 2 * f[128] - f[64]
        below = all(lam[a] < lamS for a in ALPHAS)
        ga2 = bool(c < 0 and below and abs(rich_c - c) / abs(c) <= 0.01)
        edges = {a: edge(s, a, lo, hi, st) for a in ALPHAS}
        gaps = {a: edges[a] - xS for a in ALPHAS}
        inward = all((g > 0) if name == "lower" else (g < 0) for g in gaps.values())
        seq = [edges[a] for a in ALPHAS]
        mono = all(np.diff(seq) < 0) if name == "lower" else all(np.diff(seq) > 0)
        pred_coef = -c / abs(dS)
        rich_gap = 2 * 128 * abs(gaps[128]) - 64 * abs(gaps[64])
        a1_ok = abs(edges[1] - EDGE_A1[j]) < 1e-10 * max(1.0, abs(EDGE_A1[j])) or abs(edges[1] - EDGE_A1[j]) < 1e-9
        ga3 = bool(inward and mono and abs(rich_gap - pred_coef) / pred_coef <= 0.02 and a1_ok)
        res[name] = dict(sector=j, competitor_charge=comp / 2, slice_edge=xS, lambda_slice=lamS, c=c, dDelta_S=dS,
                         lambda_alpha=lam, alpha_times_shift=f, richardson_c=rich_c, all_below=below, GA2=ga2,
                         edges=edges, gaps=gaps, inward=inward, monotone=mono, gap_coefficient_predicted=pred_coef,
                         gap_coefficient_richardson=rich_gap, edge_alpha1=edges[1], published=EDGE_A1[j],
                         alpha1_matches=bool(a1_ok), GA3=ga3, observer_width=abs(edges[1] - xS))
        print(name, json.dumps({k: v for k, v in res[name].items() if k not in ("lambda_alpha", "alpha_times_shift", "edges", "gaps")}, default=float), flush=True)
        print("  edges", {a: round(v, 9) for a, v in edges.items()}, flush=True)
    out["edges"] = res
    # GA4: gauge-type floors at small alpha
    floors = {}
    for j, s in secs.items():
        for x in XS:
            H, G, Q, P = s.parts(x)
            A = H + 0.5 * G @ G.conj().T
            w, V = np.linalg.eigh(A)
            wt = float(np.linalg.norm(Q.conj().T @ V[:, 0]) ** 2)
            if wt > 0.5 and w[0] < twist_formula(x, j):
                floors.setdefault(j, []).append(dict(x=x, eigen=float(w[0]), gauge_weight=wt))
    out["GA4_gauge_type_floor_alpha_0p5"] = floors
    print("GA4 gauge-type floors at alpha=0.5:", floors if floors else "none", flush=True)
    (HERE / "gauge.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
