"""Square 1 (docs/research/by-enough-without-an-observer-prereg-2026-12-02.md, registered before this script).
Gauge-invariant band B_S vs B(1) over all sectors at 27 field points; Berger-path onsets t(alpha) and t*.
Writes square1.json beside this script."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "charge-parity-20261202"))
import sectors as SEC  # noqa: E402
from sectors import Sector, src, C, F, I3  # noqa: E402

ARCH = json.loads((HERE.parent / "su2-floor-family-20261119" / "exact_edge.json").read_text())
TS = [2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0]
ALPHAS = [1, 2, 4, 16, 64, 128]
T_A, T_STAR = 2.7311222782381136, 2.6980269405200263


def tw(x, y, t, j):
    return (x + (j + 2) / math.sqrt(t)) ** 2 + 2 * math.sqrt(t) * x - y * y


class Sec:
    def __init__(self, j):
        s = Sector(j)
        assert s.fit()
        self.j, self.rho, self.Q = j, s.rho, s.Q
        self.blocks = {c2: s.V[:, s.q2 == c2] for c2 in sorted(set(s.q2.tolist())) if abs(c2) != s.T2}

    def HG(self, x, y, t):
        M = [x * I3[0], y * I3[1], y * I3[2]]
        h, g = src.hessian_and_gauge(C, [t, 1.0, 1.0], F, M, self.rho)
        return 0.5 * (h + h.conj().T), g

    def comp_min(self, x, y, t, alpha):
        """lowest non-twist eigenvalue and its charge block, of A(alpha) (alpha=None: of the slice S)."""
        H, G = self.HG(x, y, t)
        best, arg = np.inf, None
        GG = G @ G.conj().T
        for c2, B in self.blocks.items():
            if alpha is None:
                Gb = G.conj().T @ B
                _, sv, Vh = np.linalg.svd(Gb, full_matrices=True)
                rk = int(np.sum(sv > 1e-10 * max(sv.max(), 1e-300))) if sv.size else 0
                N = Vh[rk:].conj().T
                if N.shape[1] == 0:
                    continue
                P = B @ N
                e = np.linalg.eigvalsh(P.conj().T @ H @ P)[0]
            else:
                e = np.linalg.eigvalsh(B.conj().T @ (H + alpha * GG) @ B)[0]
            if e < best:
                best, arg = e, c2
        return best, arg


SECS = [Sec(j) for j in range(13)]


def phi(x, y, t, alpha, with_arg=False):
    best = (np.inf, None)
    for s in SECS:
        e, c2 = s.comp_min(x, y, t, alpha)
        v = e - tw(x, y, t, s.j)
        if v < best[0]:
            best = (v, (s.j, c2 / 2))
    return best if with_arg else best[0]


def band(y, t, alpha):
    xs = np.round(np.arange(-12.0, 2.0 + 1e-9, 0.05), 6)
    vals = np.array([phi(x, y, t, alpha) for x in xs])
    roots = []
    for i in range(len(xs) - 1):
        if np.sign(vals[i]) != np.sign(vals[i + 1]):
            r = brentq(lambda z: phi(z, y, t, alpha), xs[i], xs[i + 1], xtol=1e-12, rtol=4 * np.finfo(float).eps)
            roots.append((r, "enter" if vals[i] < 0 else "leave"))
    intervals, start = [], (xs[0] if vals[0] >= 0 else None)
    for r, kind in roots:
        if kind == "enter":
            start = r
        else:
            intervals.append([start, r]); start = None
    if start is not None:
        intervals.append([start, xs[-1]])
    setters = []
    for a, b in intervals:
        sl = phi(a - 1e-6, y, t, alpha, True)[1] if a is not None and a > xs[0] else None
        su = phi(b + 1e-6, y, t, alpha, True)[1] if b < xs[-1] else None
        setters.append([sl, su])
    return intervals, setters


def schur_c(sec, x, y, t, c2):
    H, G = sec.HG(x, y, t)
    U, sv, _ = np.linalg.svd(G, full_matrices=True)
    r = int(np.sum(sv > 1e-10 * sv.max())); Q = U[:, :r]
    K = Q.conj().T @ G @ G.conj().T @ Q
    B = sec.blocks[c2]
    _, s2, Vh = np.linalg.svd(G.conj().T @ B, full_matrices=True)
    rk = int(np.sum(s2 > 1e-10 * max(s2.max(), 1e-300))) if s2.size else 0
    P = B @ Vh[rk:].conj().T
    w, V = np.linalg.eigh(P.conj().T @ H @ P)
    v = P @ V[:, 0]
    Cv = Q.conj().T @ H @ v
    return -float(np.real(Cv.conj() @ np.linalg.solve(K, Cv)))


def main():
    out = dict(registration="docs/research/by-enough-without-an-observer-prereg-2026-12-02.md")
    # charge still commutes at other fields (supporting control)
    comm = 0.0
    for s in SECS:
        for t in (2.0, 12.0):
            H, G = s.HG(-1.0, 0.5 if t == 2.0 else math.sqrt(t), t)
            comm = max(comm, float(np.linalg.norm(H @ s.Q - s.Q @ H) / np.linalg.norm(H)),
                       float(np.linalg.norm(G @ G.conj().T @ s.Q - s.Q @ G @ G.conj().T) / max(np.linalg.norm(G) ** 2, 1e-300)))
    out["charge_commutator_other_fields"] = comm
    print("charge commutator at other fields", comm, flush=True)
    assert comm < 1e-12
    rows = []
    for t in TS:
        for h in ("0.5", "1.5", "sqrt_t"):
            y = math.sqrt(t) if h == "sqrt_t" else float(h)
            bS, sS = band(y, t, None)
            bA, sA = band(y, t, 1)
            row = dict(t=t, height=h, y=y, slice_band=bS, slice_setters=sS, A1_band=bA, A1_setters=sA)
            rows.append(row)
            print(f"t={t:5.2f} y={h:6s} slice {[[round(a,6) if a is not None else None, round(b,6)] for a,b in bS]} setters {sS}"
                  f" | A(1) {[[round(a,6) if a is not None else None, round(b,6)] for a,b in bA]}", flush=True)
    out["rows"] = rows
    # C1
    c1 = []
    for r in ARCH["edges"]:
        if r["t"] == 3.0:
            mine = [x for x in rows if x["t"] == 3.0 and x["height"] == r["height"]][0]
            uS = mine["slice_band"][-1][1] if mine["slice_band"] else None
            uA = mine["A1_band"][-1][1] if mine["A1_band"] else None
            c1.append(dict(height=r["height"], slice=uS, archive_S=r["edge_S"], A=uA, archive_A=r["edge_A"],
                           ok=bool(uS is not None and abs(uS - r["edge_S"]) < 1e-9 and abs(uA - r["edge_A"]) < 1e-9)))
    out["C1"] = c1
    # R1, R2, R3
    r1, r2, r3 = True, True, True
    for r in rows:
        if len(r["A1_band"]) and len(r["slice_band"]):
            for a, b in r["A1_band"]:
                r1 &= any((sa is None or sa <= (a if a is not None else -1e9) + 1e-9) and sb >= b - 1e-9 for sa, sb in r["slice_band"])
        r2 &= len(r["slice_band"]) <= 1
        if r["slice_setters"] and r["slice_setters"][0][0] is not None:
            r3 &= r["slice_setters"][0][0][0] == 0
    out["R1"], out["R2"], out["R3"] = bool(r1), bool(r2), bool(r3)
    # Berger path
    bx = lambda t: (2 - t) / math.sqrt(t)  # noqa: E731
    fS = lambda t: phi(bx(t), math.sqrt(t), t, None)  # noqa: E731
    tS = brentq(fS, 2.6, 2.9, xtol=1e-13)
    ta = {a: brentq(lambda t: phi(bx(t), math.sqrt(t), t, a), 2.6, 2.95, xtol=1e-13) for a in ALPHAS}
    comp = phi(bx(tS - 1e-6), math.sqrt(tS - 1e-6), tS - 1e-6, None, True)[1]
    sec = SECS[comp[0]]; c2 = int(round(comp[1] * 2))
    c = schur_c(sec, bx(tS), math.sqrt(tS), tS, c2)
    hh = 1e-6
    dS = lambda t: sec.comp_min(bx(t), math.sqrt(t), t, None)[0] - tw(bx(t), math.sqrt(t), t, sec.j)  # noqa: E731
    dDelta = (dS(tS + hh) - dS(tS - hh)) / (2 * hh)
    pred = -c / dDelta
    rich = 2 * 128 * (ta[128] - tS) - 64 * (ta[64] - tS)
    seq = [ta[a] for a in ALPHAS]
    out["Berger"] = dict(t_alpha=ta, t_slice=tS, competitor=comp, c=c, dDelta_dt=dDelta, rate_predicted=pred,
                         rate_richardson=rich, monotone=bool(all(np.diff(seq) < 0) and all(v > tS for v in seq)),
                         C2=bool(abs(ta[1] - T_A) < 1e-9 and abs(tS - T_STAR) < 1e-9),
                         R4=bool(all(np.diff(seq) < 0) and all(v > tS for v in seq) and abs(rich - pred) / abs(pred) <= 0.02))
    print("C1", c1, flush=True)
    print("R1", r1, "R2", r2, "R3", r3, flush=True)
    print("Berger", json.dumps(out["Berger"], default=float), flush=True)
    (HERE / "square1.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
