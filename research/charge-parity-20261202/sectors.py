"""Registered test: every sector at the top edge.

Registration: docs/research/every-sector-at-the-top-prereg-2026-12-02.md (committed before this script).
Controls S0 and S1; gates G1 and G2 for each sector, by the rules R1 and R2 fixed from a = 0 data; report G3.
Writes sectors.json; exits 1 on a failed control.
usage: python research/charge-parity-20261202/sectors.py
"""
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCES = {
    "scripts/ricci_su3_test2_family.py": "2303f38ca3822cdc3c17a27164f614e36174de9e83f24f591c42e8eae1451305",
    "scripts/ricci_su2_spin_sector.py": "9c4ba749f4ff96e045022315e744086d257399b1287383a91f756472f999bf50",
}
for rel, want in SOURCES.items():
    assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == want, rel
sys.path.insert(0, str(ROOT / "scripts"))
import ricci_su3_test2_family as src  # noqa: E402

TV, Y, JMAX = 3.0, 1.5, 12
X_ARCHIVE = -0.3715817251504504
SPIN, C, F = src.su2_data()
I3 = np.eye(3)
J1 = np.array([[0, 0, 0], [0, 0, -1], [0, 1, 0]], float)
W0 = np.kron(I3[1] + 1j * I3[2], I3[1] + 1j * I3[2])
H1, H2 = W0.real / np.linalg.norm(W0.real), W0.imag / np.linalg.norm(W0.imag)
XS = np.round(np.arange(-2.0, 1.5 + 1e-9, 0.01), 10)


def twist_formula(x, j):
    return (x + (j + 2) / math.sqrt(TV)) ** 2 + 2 * math.sqrt(TV) * x - Y * Y


class Sector:
    def __init__(self, j):
        self.j, self.l, self.rho = j, j / 2, SPIN.spin_rep(j)
        dv = self.rho[0].shape[0]
        IV = np.eye(dv)
        self.LF = np.kron(np.kron(1j * J1, I3), IV)
        self.LG = np.kron(np.kron(I3, 1j * J1), IV)
        self.KV = np.kron(np.kron(I3, I3), 0.5j * self.rho[0])

    def A(self, x, a=0.0, h=H1):
        M = [x * I3[0], Y * I3[1], Y * I3[2]]
        M = [M[i] + a * h[3 * i:3 * i + 3] for i in range(3)]
        hh, g = src.hessian_and_gauge(C, [TV, 1.0, 1.0], F, M, self.rho)
        A = hh + g @ g.conj().T
        return 0.5 * (A + A.conj().T)

    def fit(self):
        tests = [self.A(x) for x in (-1.0, X_ARCHIVE, 0.0)]
        rel = lambda A, Q: np.linalg.norm(A @ Q - Q @ A) / np.linalg.norm(A)  # noqa: E731
        good = []
        for sg, sv in itertools.product((1, -1), repeat=2):
            Q = self.LF + sg * self.LG + sv * self.KV
            if max(rel(A, Q) for A in tests) < 1e-13:
                good.append((1, sg, sv))
        self.patterns = good
        if len(good) == 1 or (self.j == 0 and len(good) == 2):      # K = 0 in sector 0: its sign is immaterial
            _, sg, sv = good[0]
            self.Q = self.LF + sg * self.LG + sv * self.KV
        else:
            self.Q = None
            return False
        q, V = np.linalg.eigh(self.Q)
        q2 = np.round(2 * q).astype(int)
        assert np.abs(2 * q - q2).max() < 1e-10
        self.q2, self.V = q2, V
        T2 = int(round(2 * (self.l + 2)))
        if self.err_twist(T2) > self.err_twist(-T2) and self.j > 0:
            self.Q, self.q2 = -self.Q, -q2
        self.T2 = T2
        self.TWP = V[:, np.abs(self.q2) == T2]
        self.REST = V[:, np.abs(self.q2) != T2]
        return True

    def err_twist(self, T2):
        b = self.V[:, self.q2 == T2]
        if b.shape[1] == 0:
            return np.inf
        return max(abs(np.linalg.eigvalsh(b.conj().T @ self.A(x) @ b)[0] - twist_formula(x, self.j))
                   for x in (-1.0, X_ARCHIVE, 0.0))

    def phi(self, x, with_charge=False):
        A = self.A(x)
        tw = np.linalg.eigvalsh(self.TWP.conj().T @ A @ self.TWP)[0]
        best, bq = np.inf, None
        for c2 in sorted(set(self.q2.tolist())):
            if abs(c2) == self.T2:
                continue
            b = self.V[:, self.q2 == c2]
            e = np.linalg.eigvalsh(b.conj().T @ A @ b)[0]
            if e < best:
                best, bq = e, c2
        return (best - tw, bq / 2) if with_charge else best - tw

    def weight(self, x, a):
        _, v = np.linalg.eigh(self.A(x, a))
        return float(np.linalg.norm(self.TWP.conj().T @ v[:, 0]) ** 2)

    def edge_a(self, a, level=0.5):
        prev = XS[0]
        if self.weight(prev, a) <= level:
            return None
        for x in XS[1:]:
            if self.weight(x, a) < level:
                return brentq(lambda z: self.weight(z, a) - level, prev, x, xtol=1e-15, rtol=4 * np.finfo(float).eps,
                              maxiter=500)
            prev = x
        return None


def rule(j, qc):
    T2, Q2 = int(round(2 * (j / 2 + 2))), int(round(2 * abs(qc)))
    n_minus2, n_plus2 = abs(Q2 - T2), Q2 + T2           # doubled differences
    evens = [d // 2 for d in (n_minus2, n_plus2) if d % 2 == 0 and (d // 2) % 2 == 0]
    if not evens:
        return dict(kind="sharp", k=None)
    return dict(kind="soft", k=min(evens) // 2)


def main():
    out = dict(registration="docs/research/every-sector-at-the-top-prereg-2026-12-02.md", sources=SOURCES, sectors={})
    s0_ok = True
    secs = {}
    for j in range(JMAX + 1):
        s = Sector(j)
        ok = s.fit()
        rec = dict(sign_patterns=s.patterns)
        if not ok:
            rec["S0"] = False; s0_ok = False
            out["sectors"][j] = rec
            continue
        e_plus, e_minus = s.err_twist(s.T2), s.err_twist(-s.T2)
        qv, qV = np.linalg.eigh(s.Q)
        R = (qV * np.exp(1j * math.pi * qv)) @ qV.conj().T
        comm = max(np.linalg.norm(s.A(x, a) @ R - R @ s.A(x, a)) / np.linalg.norm(s.A(x, a))
                   for x in (-1.0, 0.0) for a in (0.1, 0.5))
        rec.update(twist_charge=s.T2 / 2, twist_err_plus=e_plus, twist_err_minus=e_minus, half_turn_commutator=comm)
        rec["S0"] = bool(e_plus < 1e-10 and e_minus < 1e-10 and comm < 1e-13)
        s0_ok &= rec["S0"]
        vals = [s.phi(x) for x in XS]
        root = None
        if vals[0] > 0:
            for i in range(1, len(XS)):
                if vals[i] < 0:
                    root = brentq(s.phi, XS[i - 1], XS[i], xtol=1e-15, rtol=4 * np.finfo(float).eps)
                    break
        rec["phi_at_minus2"] = vals[0]
        rec["edge_a0"] = root
        if root is not None:
            _, qc = s.phi(root + 1e-7, True)
            rec["competitor_charge"] = abs(qc)
            rec["rule"] = rule(j, qc)
            rec["first_order_predicted"] = abs(abs(qc) - 1) < 1e-12
        secs[j] = s
        out["sectors"][j] = rec
        print(f"j={j:2d} S0={rec['S0']} edge={root} competitor={rec.get('competitor_charge')} rule={rec.get('rule')}",
              flush=True)

    edges = {j: r["edge_a0"] for j, r in out["sectors"].items() if r.get("edge_a0") is not None}
    jmin = min(edges, key=edges.get)
    s1 = jmin == 4 and abs(edges[4] - X_ARCHIVE) < 1e-10
    out["S1"] = dict(top_sector=jmin, top_edge=edges[jmin], difference=edges[jmin] - X_ARCHIVE, passed=bool(s1))
    print("S1", out["S1"], flush=True)

    for j, s in secs.items():
        rec = out["sectors"][j]
        if rec.get("edge_a0") is None:
            continue
        x0 = rec["edge_a0"]
        # G1: window widths at a = 0.1, 0.2
        widths = {}
        for a in (0.1, 0.2):
            hi, lo = s.edge_a(a, 0.9), s.edge_a(a, 0.1)
            widths[a] = None if hi is None or lo is None else lo - hi
        rec["widths"] = widths
        rl = rec["rule"]
        if None in widths.values():
            g1 = "unresolved (no window found)"
        elif rl["kind"] == "sharp":
            g1 = "pass" if max(widths.values()) < 1e-9 else "FAIL"
        elif widths[0.2] < 1e-9:
            g1 = "unresolved (too high an order to see)"
        else:
            expo = math.log2(widths[0.2] / widths[0.1]) if widths[0.1] > 0 else float("inf")
            rec["width_exponent"] = expo
            g1 = "pass" if widths[0.1] > 1e-9 and abs(expo - rl["k"]) < 0.3 else "FAIL"
        rec["G1"] = g1
        # G2: order of the edge shift
        e1, e5 = s.edge_a(1e-3), s.edge_a(5e-4)
        rec["edge_1em3"], rec["edge_5em4"] = e1, e5
        if e1 is None or e5 is None or abs(e1 - x0) < 1e-12:
            rec["G2"] = "unresolved"
        else:
            g1v, g5v = (e1 - x0) / 1e-3, (e5 - x0) / 5e-4
            r = g5v / g1v
            rec.update(g_1em3=g1v, g_5em4=g5v, ratio=r)
            if rec["first_order_predicted"]:
                rec["G2"] = "pass" if abs(r - 1) < 0.01 and abs(g1v) > 1e-3 else "FAIL"
            else:
                rec["G2"] = "pass" if abs(r - 0.5) < 0.02 else "FAIL"
        print(f"j={j:2d} G1={g1} widths={widths} G2={rec['G2']} ratio={rec.get('ratio')}", flush=True)

    g3 = []
    for a in (0.01, 0.05, 0.1, 0.2, 0.5):
        ea = {j: s.edge_a(a) for j, s in secs.items() if out["sectors"][j].get("edge_a0") is not None}
        ea = {j: v for j, v in ea.items() if v is not None}
        jm = min(ea, key=ea.get)
        second = sorted(ea.items(), key=lambda kv: kv[1])[1]
        g3.append(dict(a=a, top_sector=jm, top_edge=ea[jm], runner_up=second[0], runner_up_edge=second[1],
                       all=ea))
        print("G3", a, jm, ea[jm], "runner-up", second, flush=True)
    out["G3"] = g3
    out["status"] = "CONTROLS PASS" if (s0_ok and s1) else "CONTROL FAILED"
    (HERE / "sectors.json").write_text(json.dumps(out, indent=2, default=float) + "\n", encoding="utf-8")
    print(out["status"])
    sys.exit(0 if (s0_ok and s1) else 1)


if __name__ == "__main__":
    main()
