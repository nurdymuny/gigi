"""Registered test: does positive x lose gauge-invariantly?
(docs/research/does-positive-x-lose-gauge-invariantly-prereg-2026-12-02.md, registered before this script.)
Writes xpos.json beside this script."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "charge-parity-20261202"))
import sectors as SEC  # noqa: E402
from sectors import Sector, src, C, F, SPIN, I3  # noqa: E402

JMAX = 80
SCORED = {(3.0, 1.5): [0.1, 0.2, 0.5, 1.0], (2.7, 1.3): [0.05, 0.1, 0.2, 0.5, 1.0], (8.0, math.sqrt(8)): [0.5, 1.0],
          (12.0, math.sqrt(12)): [1.0], (12.0, 0.5): [0.05, 0.1, 0.2, 0.5, 1.0]}
REPORTED = {(3.0, 1.5): [0.05], (8.0, math.sqrt(8)): [0.05, 0.1, 0.2], (12.0, math.sqrt(12)): [0.05, 0.1, 0.2, 0.5]}
RHO = {}


def rho(j):
    if j not in RHO:
        RHO[j] = SPIN.spin_rep(j)
    return RHO[j]


def tw(x, y, t, j):
    return (x + (j + 2) / math.sqrt(t)) ** 2 + 2 * math.sqrt(t) * x - y * y


def HG(x, y, t, j):
    M = [x * I3[0], y * I3[1], y * I3[2]]
    h, g = src.hessian_and_gauge(C, [t, 1.0, 1.0], F, M, rho(j))
    return 0.5 * (h + h.conj().T), g


def drop_twist(ev, lam):
    ev = list(np.sort(ev))
    for _ in range(2):
        k = int(np.argmin(np.abs(np.array(ev) - lam)))
        if abs(ev[k] - lam) < 1e-8 * max(1.0, abs(lam)):
            ev.pop(k)
    return ev[0]


def gaps(x, y, t, j):
    H, G = HG(x, y, t, j)
    lam = tw(x, y, t, j)
    gA = drop_twist(np.linalg.eigvalsh(H + G @ G.conj().T), lam) - lam
    U, s, _ = np.linalg.svd(G, full_matrices=True)
    r = int(np.sum(s > 1e-10 * s.max()))
    P = U[:, r:]
    gS = drop_twist(np.linalg.eigvalsh(P.conj().T @ H @ P), lam) - lam
    return gA, gS


def first_undercut(x, y, t, full=False):
    jA = jS = None; rows = []; il_ok = True
    for j in range(JMAX + 1):
        gA, gS = gaps(x, y, t, j)
        rows.append((j, gA, gS))
        il_ok &= gS >= gA - 1e-10 * max(1.0, abs(gA))
        if jA is None and gA < 0:
            jA = j
        if jS is None and gS < 0:
            jS = j
        if not full and jA is not None and jS is not None:
            break
    return jA, jS, rows, il_ok


def sigma_l(x, y, t, j):
    s = Sector(j); assert s.fit()
    H, G = HG(x, y, t, j)
    l2 = j                                   # charge l = j/2  ->  doubled charge j
    B = s.V[:, s.q2 == l2]
    sv = np.linalg.svd(B.conj().T @ G, compute_uv=False)
    nz = sv[sv > 1e-10 * sv.max()]
    return float(nz.min())


def main():
    out = dict(registration="docs/research/does-positive-x-lose-gauge-invariantly-prereg-2026-12-02.md", jmax=JMAX, points=[])
    p0 = p1 = p2 = True
    for (t, y), xs in list(SCORED.items()) + [(k, v) for k, v in REPORTED.items()]:
        scored = (t, y) in SCORED and xs is SCORED[(t, y)]
        for x in xs:
            full = scored and (t, y) in ((3.0, 1.5), (2.7, 1.3)) and x == 0.5
            jA, jS, rows, il = first_undercut(x, y, t, full)
            lA = math.sqrt(t) * (4 * y * y - 4 * math.sqrt(t) * x - 8 * x / math.sqrt(t)) / (8 * x)
            jbound = max(0, math.ceil(2 * lA) + 1)
            rec = dict(t=t, y=y, x=x, scored=scored, j_A=jA, j_S=jS, paper_bound=jbound, interlacing=bool(il))
            if scored:
                p0 &= il and jA is not None and jA <= jbound
                p1 &= jS is not None and jA is not None and jS >= jA
                p2 &= jS is not None and jA is not None and jS - jA <= 20
            if full:
                ls = np.array([j / 2 for j, _, _ in rows]); gS = np.array([g for _, _, g in rows])
                m = (ls >= 20) & (ls <= 40)
                X = np.column_stack([np.ones(m.sum()), ls[m], 1 / ls[m]])
                coef = np.linalg.lstsq(X, gS[m], rcond=None)[0]
                target = -8 * x / math.sqrt(t)
                sig = [(l, sigma_l(x, y, t, int(2 * l))) for l in (10, 15, 20, 25, 30, 35, 40)]
                expo = float(np.polyfit(np.log([a for a, _ in sig]), np.log([b for _, b in sig]), 1)[0])
                rec.update(slope=float(coef[1]), slope_target=target, P3=bool(coef[1] <= 0.9 * target),
                           sigma=sig, sigma_exponent=expo, P4=bool(expo >= 0.9),
                           gaps=[(j, gA, gS) for j, gA, gS in rows])
            out["points"].append(rec)
            print(f"(t={t}, y={y:.3f}, x={x}) scored={scored} j_A={jA} j_S={jS} bound={jbound} interlacing={il}"
                  + (f" slope={rec['slope']:.4f} target={rec['slope_target']:.4f} sigma_exp={rec['sigma_exponent']:.3f}" if full else ""), flush=True)
    full_pts = [p for p in out["points"] if "P3" in p]
    out.update(P0=bool(p0), P1=bool(p1), P2=bool(p2), P3=bool(all(p["P3"] for p in full_pts)), P4=bool(all(p["P4"] for p in full_pts)))
    print({k: out[k] for k in ("P0", "P1", "P2", "P3", "P4")}, flush=True)
    (HERE / "xpos.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
