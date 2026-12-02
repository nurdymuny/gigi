"""The compensated half-turn at the By Enough tie.

Builds the published j = 0 operator A = H + G G^T at t = 3, y = 1.5 and x in {-3, -5, the archived crossing}
with the unmodified builder in scripts/ (hash-checked), then asks:

  S1  which rotations of the (1,2) plane commute with A: coframe and gauge together, against each other, or one alone;
  S2  the charge |q| of each of the lowest clusters, read from the co-rotation generator J;
  S3  whether the half-turn R = R(pi) (x) R(pi) acts as (-1)^q on those clusters;
  S4  whether R splits the merged four-dimensional cluster at the tie, and whether its +1 half is the analytic
      Helike plane, the real and imaginary parts of (e1 + i e2) (x) (e1 + i e2) in 0-based axes 1, 2.

The analytic plane is an oracle for the check, not an input to the split. Writes halfturn.json; exits 1 on a failed gate.
usage: python research/charge-parity-20261202/halfturn.py
"""
import hashlib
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

T, Y, GAP = 3.0, 1.5, 1e-6
I3 = np.eye(3)
J1 = np.array([[0, 0, 0], [0, 0, -1], [0, 1, 0]], float)


def cubic(x):
    """The lower-crossing cubic of the edge paper."""
    return 30 * x**3 + 55 * math.sqrt(3) * x * x / 2 - 775 * x / 2 + 657 * math.sqrt(3) / 8


def operator(x):
    spin, brackets, gauge = src.su2_data()
    h, g = src.hessian_and_gauge(brackets, [T, 1, 1], gauge, [x * I3[0], Y * I3[1], Y * I3[2]], spin.spin_rep(0))
    a = h + g @ g.conj().T
    assert not np.any(a.imag) and np.array_equal(a.real, a.real.T)
    return a.real


def rot(p):
    c, s = math.cos(p), math.sin(p)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def helike_plane():
    w = np.kron(I3[1] + 1j * I3[2], I3[1] + 1j * I3[2])
    return np.linalg.qr(np.stack([w.real, w.imag], 1))[0]


def max_sine(u, v):
    """Largest principal sine between equal-dimensional orthonormal bases, both directions."""
    f = np.linalg.svd(u - v @ (v.T @ u), compute_uv=False).max()
    r = np.linalg.svd(v - u @ (u.T @ v), compute_uv=False).max()
    return float(max(f, r))


def main():
    crossing = brentq(cubic, -5, -4, xtol=1e-15)
    generators = {
        "co_rotation": np.kron(J1, I3) + np.kron(I3, J1),
        "counter_rotation": np.kron(J1, I3) - np.kron(I3, J1),
        "coframe_only": np.kron(J1, I3),
        "gauge_only": np.kron(I3, J1),
    }
    J = generators["co_rotation"]
    R = np.kron(rot(math.pi), rot(math.pi))
    P = helike_plane()
    out, ok = dict(points={}, gates={}), True
    for name, x in (("before", -3.0), ("after", -5.0), ("tie", crossing)):
        a = operator(x)
        scale = np.abs(a).max()
        comm = {k: float(np.linalg.norm(a @ G - G @ a) / scale) for k, G in generators.items()}
        w, V = np.linalg.eigh(a)
        cut = GAP * np.abs(w).max()
        starts = [0, *(i + 1 for i in range(8) if w[i + 1] - w[i] > cut), 9]
        clusters = []
        for s0, s1 in zip(starts, starts[1:]):
            if s0 >= 4:
                break
            B = V[:, s0:s1]
            charges = sorted({round(abs(z.imag), 9) for z in np.linalg.eigvals(B.T @ J @ B)})
            half = sorted(np.linalg.eigvalsh(B.T @ R @ B).round(12).tolist())
            item = dict(ranks=[s0, s1], eigenvalue=float(w[s0]), charges=charges, half_turn=half)
            if s1 - s0 == 4:
                hw, hv = np.linalg.eigh(B.T @ R @ B)
                plus, minus = B @ hv[:, hw > 0], B @ hv[:, hw < 0]
                item.update(plus_dim=int(plus.shape[1]), minus_dim=int(minus.shape[1]),
                            plus_max_sine_vs_helike=max_sine(plus, P),
                            helike_in_minus=float(np.linalg.norm(P.T @ minus)),
                            eig_on_plus=np.linalg.eigvalsh(plus.T @ a @ plus).tolist(),
                            eig_on_minus=np.linalg.eigvalsh(minus.T @ a @ minus).tolist())
            elif s1 - s0 == 2 and charges == [2.0]:
                item["max_sine_vs_helike"] = max_sine(B, P)
            clusters.append(item)
        out["points"][name] = dict(x=x, commutator_relative=comm, clusters=clusters)
    pts = out["points"]
    gates = out["gates"]
    gates["S1_only_co_rotation_commutes"] = all(
        p["commutator_relative"]["co_rotation"] < 1e-13 and
        min(v for k, v in p["commutator_relative"].items() if k != "co_rotation") > 1e-2 for p in pts.values())
    gates["S2_charges_before_after"] = (
        [c["charges"] for c in pts["before"]["clusters"]] == [[2.0], [1.0]] and
        [c["charges"] for c in pts["after"]["clusters"]] == [[1.0], [2.0]])
    gates["S3_half_turn_is_parity"] = all(
        c["half_turn"] == [(-1.0) ** int(c["charges"][0])] * 2
        for p in ("before", "after") for c in pts[p]["clusters"])
    tie = pts["tie"]["clusters"]
    gates["S4_tie_split"] = (len(tie) == 1 and tie[0]["ranks"] == [0, 4] and tie[0]["plus_dim"] == 2 and
                             tie[0]["minus_dim"] == 2 and tie[0]["plus_max_sine_vs_helike"] < 1e-10 and
                             tie[0]["helike_in_minus"] < 1e-10)
    ok = all(gates.values())
    out.update(status="PASS" if ok else "FAIL", t=T, y=Y, gap=GAP, sources=SOURCES,
               note="computed before registration; this receipt reproduces the first exploratory run")
    (HERE / "halfturn.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    for k, v in gates.items():
        print(f"{k}: {'PASS' if v else 'FAIL'}")
    print("tie split:", {k: tie[0][k] for k in ("plus_max_sine_vs_helike", "helike_in_minus")})
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
