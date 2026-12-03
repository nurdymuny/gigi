"""Checks K0-K4 for docs/research/positive-x-loses-gauge-invariantly-proof-prereg-2026-12-02.md (registered first).
Block data from scripts/ricci_su2_exact_edge.py (symbolic rows). Writes sigma.json beside this script.
Needs sympy (for the symbolic rows), numpy and scipy."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "charge-parity-20261202"))
sys.path.insert(0, str(ROOT / "scripts"))
import sectors as SEC  # noqa: E402  (hash-checks the builder)
from sectors import Sector, src, C as CC, F, SPIN, I3  # noqa: E402
_argv, sys.argv = sys.argv, [sys.argv[0]]
import ricci_su2_exact_edge as EE  # noqa: E402
sys.argv = _argv

POINTS = {(3.0, 1.5): [0.05, 0.1, 0.2, 0.5, 1.0], (2.7, 1.3): [0.05, 0.1, 0.2, 0.5, 1.0],
          (8.0, math.sqrt(8)): [0.05, 0.1, 0.2, 0.5, 1.0], (12.0, math.sqrt(12)): [0.05, 0.1, 0.2, 0.5, 1.0],
          (12.0, 0.5): [0.05, 0.1, 0.2, 0.5, 1.0]}
BL = EE.Blocks()
AE = BL.ch.index((1, -1))


def Phi(l, x, y, t):
    return -8 * l * x / math.sqrt(t) - 4 * math.sqrt(t) * x + 4 * y * y - 8 * x / math.sqrt(t)


def sig_lower(l, x, y, t):
    return 2 * math.sqrt(min(l + l * l / t, 3 * l - 1 + (l - 1) ** 2 / t)) - math.sqrt(x * x + 2 * y * y)


class Rows:
    def __init__(self, x, y, t):
        self.x, self.y, self.t = x, y, t
        w, Cm, Op, Om = BL.data(x, y, t)
        self.w, self.C, self.Op, self.Om = w, Cm, Op, Om
        ch = BL.ch
        self.chg = [cf + cl for cf, cl in ch]

    def D(self, l, m, a):
        return (self.w[a] - 2 * m / math.sqrt(self.t)) ** 2 + 4 * (l * (l + 1) - m * m) + self.C[a, a].real

    def r_norm(self, l):
        off = [a for a in range(9) if a != AE and self.chg[a] == 0]          # same weight l, charge l
        down = [a for a in range(9) if self.chg[a] == 1]                     # weight l-1, charge l
        return math.sqrt(sum(abs(self.C[a, AE]) ** 2 for a in off) + 8 * l * sum(abs(self.Op[a, AE]) ** 2 for a in down))

    def A_norm(self, l):
        """max absolute row sum of (A - lambda_e) on the charge-l block: diag linear in l, ladders <= 4 sqrt(l)."""
        lam = self.D(l, l, AE)
        states = [(l - self.chg[a], a) for a in range(9) if self.chg[a] >= 0]   # m = l - (cf+cl), cf+cl in {0,1,2}
        best = 0.0
        for (m, a) in states:
            row = abs(self.D(l, m, a) - lam)
            for (m2, a2) in states:
                if (m2, a2) == (m, a):
                    continue
                if m2 == m:
                    row += abs(self.C[a2, a])
                if m2 == m + 1:
                    row += 2 * math.sqrt(max((l - m) * (l + m + 1), 0)) * abs(self.Om[a2, a])
                if m2 == m - 1:
                    row += 2 * math.sqrt(max((l + m) * (l - m + 1), 0)) * abs(self.Op[a2, a])
            best = max(best, row)
        return best

    def Theta(self, l):
        sl = sig_lower(l, self.x, self.y, self.t)
        if sl <= 0:
            return None
        eps = abs(self.y) / sl
        if eps >= 1:
            return None
        return (2 * eps * self.r_norm(l) + eps * eps * self.A_norm(l)) / (1 - eps * eps)


def l_S(R):
    ls = [k / 2 for k in range(1, 4001)] + list(np.geomspace(2000, 1e6, 400))
    ok = []
    for l in ls:
        th = R.Theta(l)
        ok.append(th is not None and Phi(l, R.x, R.y, R.t) + th < 0)
    # smallest l from which every later grid value is ok
    for i in range(len(ls)):
        if all(ok[i:]):
            return ls[i]
    return None


def HG(x, y, t, j):
    M = [x * I3[0], y * I3[1], y * I3[2]]
    h, g = src.hessian_and_gauge(CC, [t, 1.0, 1.0], F, M, SPIN.spin_rep(j))
    return 0.5 * (h + h.conj().T), g


def tw(x, y, t, j):
    return (x + (j + 2) / math.sqrt(t)) ** 2 + 2 * math.sqrt(t) * x - y * y


def slice_gap(x, y, t, j):
    H, G = HG(x, y, t, j)
    U, s, _ = np.linalg.svd(G, full_matrices=True)
    P = U[:, int(np.sum(s > 1e-10 * s.max())):]
    ev = list(np.sort(np.linalg.eigvalsh(P.conj().T @ H @ P)))
    lam = tw(x, y, t, j)
    for _ in range(2):
        k = int(np.argmin(np.abs(np.array(ev) - lam)))
        if abs(ev[k] - lam) < 1e-8 * max(1.0, abs(lam)):
            ev.pop(k)
    return ev[0] - lam, H, G


def main():
    out = dict(registration="docs/research/positive-x-loses-gauge-invariantly-proof-prereg-2026-12-02.md", points=[])
    secs = {}
    k0 = k1 = k2 = True
    k0_worst = k1_margin = k2_margin = None
    for (t, y), xs in POINTS.items():
        for x in xs:
            R = Rows(x, y, t)
            # K0
            w0 = max(abs((R.D(l, l, AE) - tw(x, y, t, int(2 * l))) - Phi(l, x, y, t)) / max(1, abs(Phi(l, x, y, t))) for l in range(1, 41))
            k0_worst = w0 if k0_worst is None else max(k0_worst, w0)
            k0 &= w0 < 1e-10
            rec = dict(t=t, y=y, x=x, K0_worst=w0)
            k1_pt, k2_pt = [], []
            for j in range(1, 81):
                l = j / 2
                gS, H, G = slice_gap(x, y, t, j)
                if j % 2 == 0:
                    if j not in secs:
                        s = Sector(j); assert s.fit(); secs[j] = s
                    B = secs[j].V[:, secs[j].q2 == j]
                    sv = np.linalg.svd(B.conj().T @ G, compute_uv=False)
                    sig = float(sv[sv > 1e-10 * sv.max()].min())
                    sl = sig_lower(l, x, y, t)
                    k1_pt.append(sig - sl)
                th = R.Theta(l)
                if th is not None:
                    k2_pt.append(Phi(l, x, y, t) + th - gS)
            m1, m2 = min(k1_pt), (min(k2_pt) if k2_pt else None)
            k1 &= m1 >= -1e-9
            if m2 is not None:
                k2 &= m2 >= -1e-9
            k1_margin = m1 if k1_margin is None else min(k1_margin, m1)
            if m2 is not None:
                k2_margin = m2 if k2_margin is None else min(k2_margin, m2)
            ls = l_S(R)
            rec.update(K1_min_margin=m1, K2_min_margin=m2, K2_checked=len(k2_pt), l_S=ls, j_S_theorem=None if ls is None else 2 * ls,
                       Theta10=R.Theta(10), Theta40=R.Theta(40))
            out["points"].append(rec)
            print(f"(t={t}, y={y:.3f}, x={x}) K0 {w0:.1e}  K1 margin {m1:.3e}  K2 margin {m2 if m2 is None else round(m2,4)} ({len(k2_pt)} sectors)"
                  f"  l_S={ls}  Theta(10)={R.Theta(10)} Theta(40)={R.Theta(40)}", flush=True)
    # K4 rates at the two reference points
    k4 = []
    for (t, y, x) in ((3.0, 1.5, 0.5), (2.7, 1.3, 0.5)):
        R = Rows(x, y, t)
        ls = np.arange(10, 41, 1.0)
        expo = float(np.polyfit(np.log(ls), np.log([R.r_norm(l) for l in ls]), 1)[0])
        k4.append(dict(point=[t, y, x], r_exponent=expo, Theta10=R.Theta(10), Theta40=R.Theta(40),
                       ok=bool(expo <= 0.55 and R.Theta(40) < R.Theta(10))))
    out.update(K0=bool(k0), K0_worst=k0_worst, K1=bool(k1), K1_margin=k1_margin, K2=bool(k2), K2_margin=k2_margin, K4=k4)
    # K3: theorem sector vs observed first undercut at the informative points (from xpos.json)
    xp = json.loads((HERE / "xpos.json").read_text())
    k3 = []
    for p in xp["points"]:
        mine = [q for q in out["points"] if abs(q["t"] - p["t"]) < 1e-12 and abs(q["y"] - p["y"]) < 1e-12 and q["x"] == p["x"]]
        if not mine:
            continue
        jt = mine[0]["j_S_theorem"]
        k3.append(dict(t=p["t"], y=p["y"], x=p["x"], j_S_observed=p["j_S"], j_S_theorem=jt,
                       consistent=(jt is not None and (p["j_S"] is None or jt >= p["j_S"]))))
    out["K3"] = k3
    out["K3_all_consistent"] = bool(all(r["consistent"] for r in k3))
    print("K0", out["K0"], out["K0_worst"], "K1", out["K1"], out["K1_margin"], "K2", out["K2"], out["K2_margin"], flush=True)
    print("K3", [(r["t"], round(r["y"], 3), r["x"], r["j_S_observed"], r["j_S_theorem"], r["consistent"]) for r in k3], flush=True)
    print("K4", k4, flush=True)
    (HERE / "sigma.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
