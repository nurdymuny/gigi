"""Lattice gauntlet A, smooth side. Derives the registered predictions; builds no lattice and no lattice spectrum.

Round sphere t = 1, family A = s*theta: M_0 = x tau_0, M_1 = y tau_1, M_2 = y tau_2 with x = y = 2s (By Enough,
Sec. 2.2). For each Peter-Weyl sector j <= J and each s:
  1. builds H (the operator of Q against the L2 mass) and the gauge map G exactly as
     scripts/ricci_su2_sector_gauge_check.py does, with only the background generalised from the Levi-Civita field
     to the family member (x, y) (checked against scripts/ricci_su2_spin_sector.background at two metrics);
  2. finds right-diagonal su(2) generators T_a = (frame) + (colour) + (right-regular) that commute with H and
     intertwine G; the signs are found by test, not assumed;
  3. labels every eigenvalue of H and of the slice (H on ker G*) by the right spin r, with L2 multiplicity
     (j+1)(2r+1);
  4. checks the twist: r = j/2 + 2 occurs once, is gauge-blind, and has eigenvalue (j+2s+2)^2 + 4s(1-s);
  5. builds the 120 elements of 2I, its 9 conjugacy classes and 9 irreducible characters, and the branching
     Res V_n, which give the predicted lattice content Res V_j (x) Res V_{2r} of each smooth cluster.
usage: python research/lattice-bridge-20261214/smooth_round.py OUT.json
"""
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import ricci_su2_spin_sector as S   # noqa: E402  (Bee's builder conventions)

PHI = (1 + 5 ** 0.5) / 2


# ----------------------------------------------------------------------------------------------- smooth operator
def background_family(t, x, y):
    sq = np.sqrt(np.array([t, 1.0, 1.0]))
    c = np.zeros((3, 3, 3))
    for (i, j, k), v in S.BR.items():
        c[i, j, k] = v * sq[k] / (sq[i] * sq[j])
    m = [np.array([x, 0.0, 0.0]), np.array([0.0, y, 0.0]), np.array([0.0, 0.0, y])]
    f = {(i, j): np.cross(m[i], m[j]) - sum(c[i, j, k] * m[k] for k in range(3)) for (i, j) in S.PAIRS}
    return sq, c, m, f


def hessian_and_gauge(bg, j):
    """Unchanged construction of scripts/ricci_su2_sector_gauge_check.hessian_and_gauge, background passed in."""
    s, c, m, f = bg
    rho = S.spin_rep(j); d = j + 1; I3, Id = np.eye(3), np.eye(d); N = 9 * d
    idx = lambda i: slice(i * 3 * d, (i + 1) * 3 * d)                             # noqa: E731
    deriv = lambda i: np.kron(I3, rho[i] / s[i])                                  # noqa: E731
    ad = lambda v: np.kron(S.cross_mat(v), Id)                                    # noqa: E731
    blocks = []
    for (i, jj) in S.PAIRS:
        D = np.zeros((3 * d, N), complex)
        D[:, idx(jj)] += deriv(i) + ad(m[i]); D[:, idx(i)] -= deriv(jj) + ad(m[jj])
        for k in range(3):
            D[:, idx(k)] -= c[i, jj, k] * np.eye(3 * d)
        blocks.append(D)
    Dall = np.vstack(blocks); H = Dall.conj().T @ Dall
    for (i, jj) in S.PAIRS:
        blk = np.kron(-S.cross_mat(f[(i, jj)]), Id)
        H[idx(i), idx(jj)] += blk; H[idx(jj), idx(i)] += blk.T
    G = np.vstack([deriv(i) + ad(m[i]) for i in range(3)])
    return H, G


def right_generators(j, signs):
    """Field space ordering is frame (3) x colour (3) x V_j (d), as in the builder."""
    d = j + 1; I3, Id = np.eye(3), np.eye(d)
    rho = S.spin_rep(j)
    J = [0.5j * r for r in rho]                                  # Hermitian spin-j/2 generators
    L = [1j * S.cross_mat(np.eye(3)[a]) for a in range(3)]      # Hermitian spin-1 generators
    sf, sc, sr = signs
    T = [sf * np.kron(np.kron(L[a], I3), Id) + sc * np.kron(np.kron(I3, L[a]), Id) + sr * np.kron(np.kron(I3, I3), J[a])
         for a in range(3)]
    Tg = [sc * np.kron(L[a], Id) + sr * np.kron(I3, J[a]) for a in range(3)]   # on gauge parameters colour x V_j
    return T, Tg


def find_signs(s_val=0.37, j=3):
    bg = background_family(1.0, 2 * s_val, 2 * s_val)
    H, G = hessian_and_gauge(bg, j)
    good = []
    for signs in itertools.product((1, -1), repeat=3):
        if signs[2] != 1:
            continue
        T, Tg = right_generators(j, signs)
        comm = max(np.linalg.norm(H @ Ta - Ta @ H) for Ta in T) / np.linalg.norm(H)
        inter = max(np.linalg.norm(Ta @ G - G @ Tga) for Ta, Tga in zip(T, Tg)) / np.linalg.norm(G)
        alg = np.linalg.norm(T[0] @ T[1] - T[1] @ T[0] - 1j * T[2])
        if comm < 1e-12 and inter < 1e-12 and alg < 1e-10:
            good.append(signs)
    assert len(good) == 1, good
    return good[0]


def labelled_spectrum(j, s_val, signs, tol=1e-9):
    bg = background_family(1.0, 2 * s_val, 2 * s_val)
    H, G = hessian_and_gauge(bg, j)
    T, Tg = right_generators(j, signs)
    cas = sum(Ta @ Ta for Ta in T)
    cw, cv = np.linalg.eigh(cas)
    rows = []
    for rr in sorted({round(float(v), 6) for v in cw}):
        r = (-1 + math.sqrt(1 + 4 * rr)) / 2
        Q = cv[:, np.abs(cw - rr) < 1e-6]
        Hr = Q.conj().T @ H @ Q
        Gr = Q.conj().T @ G
        U, sv, _ = np.linalg.svd(Gr, full_matrices=True)
        rank = int((sv > 1e-10 * max(1.0, sv[0] if len(sv) else 1.0)).sum())
        P = U[:, rank:]
        h_ev = np.linalg.eigvalsh(Hr)
        s_ev = np.linalg.eigvalsh(P.conj().T @ Hr @ P) if P.shape[1] else np.array([])
        n = int(round(2 * r + 1))
        assert Q.shape[1] % n == 0 and rank % n == 0
        def distinct(ev):
            ev = np.sort(ev)
            groups = [ev[k:k + n] for k in range(0, len(ev), n)]
            assert all(g.max() - g.min() < tol * max(1.0, abs(g).max()) for g in groups), "multiplicity not 2r+1"
            return [float(g.mean()) for g in groups]
        rows.append(dict(r=r, block_mult=Q.shape[1] // n, gauge_mult=rank // n, H=distinct(h_ev),
                         slice=distinct(s_ev) if len(s_ev) else [], L2_mult=(j + 1) * n))
    return rows


# ----------------------------------------------------------------------------------------------------- 2I tables
def qmul(a, b):
    a0, a1, a2, a3 = a; b0, b1, b2, b3 = b
    return (a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3, a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2,
            a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1, a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0)


def binary_icosahedral():
    els = set()
    def add(q):
        els.add(tuple(round(v, 12) + 0.0 for v in q))
    for i in range(4):
        for sgn in (1, -1):
            q = [0.0] * 4; q[i] = float(sgn); add(q)
    for signs in itertools.product((0.5, -0.5), repeat=4):
        add(signs)
    base = (0.0, 0.5, 0.5 / PHI, PHI / 2)
    even = [p for p in itertools.permutations(range(4))
            if sum(1 for a in range(4) for b in range(a + 1, 4) if p[a] > p[b]) % 2 == 0]
    for p in even:
        for signs in itertools.product((1, -1), repeat=3):
            v = [base[p[k]] for k in range(4)]
            nz = [k for k in range(4) if v[k] != 0.0]
            for k, sg in zip(nz, signs):
                v[k] *= sg
            add(v)
    els = sorted(els)
    assert len(els) == 120
    keyset = {e for e in els}
    for a in els[:20]:
        for b in els[:20]:
            assert tuple(round(v, 12) + 0.0 for v in qmul(a, b)) in keyset
    return els


CLASS_ANGLES = [0.0, math.pi, math.pi / 2, math.pi / 3, 2 * math.pi / 3, math.pi / 5, 4 * math.pi / 5,
                2 * math.pi / 5, 3 * math.pi / 5]


def class_of(q):
    alpha = math.acos(max(-1.0, min(1.0, q[0])))
    k = int(np.argmin([abs(alpha - a) for a in CLASS_ANGLES]))
    assert abs(alpha - CLASS_ANGLES[k]) < 1e-9
    return k


def chi_V(n, alpha):
    if abs(math.sin(alpha)) < 1e-12:
        return float(n + 1) if math.cos(alpha) > 0 else float((-1) ** n * (n + 1))
    return math.sin((n + 1) * alpha) / math.sin(alpha)


def two_i_tables(els, nmax):
    sizes = np.zeros(9, int)
    for q in els:
        sizes[class_of(q)] += 1
    assert list(sizes) == [1, 1, 30, 20, 20, 12, 12, 12, 12]
    V = np.array([[chi_V(n, a) for a in CLASS_ANGLES] for n in range(nmax + 1)])
    gal = [0, 1, 2, 3, 4, 8, 7, 6, 5]          # sqrt5 -> -sqrt5: pi/5 <-> 3pi/5, 2pi/5 <-> 4pi/5
    ip = lambda a, b: float(np.sum(sizes * a * b) / 120.0)                         # noqa: E731
    irr = {"1": V[0], "2": V[1], "3": V[2], "4s": V[3], "5": V[4], "6": V[5], "2'": V[1][gal], "3'": V[2][gal]}
    irr["4"] = V[6] - irr["3'"]
    names = list(irr)
    gram = np.array([[ip(irr[a], irr[b]) for b in names] for a in names])
    assert np.allclose(gram, np.eye(9), atol=1e-9), gram
    assert abs(sum(irr[k][0] ** 2 for k in names) - 120) < 1e-9
    branching = {}
    for n in range(nmax + 1):
        mult = {k: ip(V[n], irr[k]) for k in names}
        assert all(abs(v - round(v)) < 1e-9 for v in mult.values())
        branching[n] = {k: int(round(v)) for k, v in mult.items() if round(v)}
    return dict(sizes=sizes.tolist(), angles=CLASS_ANGLES, irreps={k: irr[k].tolist() for k in names},
                branching=branching)


def content_name(br):
    return " + ".join((f"{m}x{k}" if m > 1 else k) for k, m in br.items())


def main(out, J=8, s_grid=(0.0, 0.2, 0.35, 0.5, 0.65, 0.8)):
    for t, x, y in [(1.0, 1.0, 1.0), (3.0, (2 - 3) / 3 ** 0.5, 3 ** 0.5)]:
        a, b = background_family(t, x, y), S.background([t, 1, 1])
        assert all(np.allclose(a[2][i], b[2][i]) for i in range(3)), "family does not contain the Levi-Civita field"
        assert all(np.allclose(a[3][p], b[3][p]) for p in S.PAIRS)
    signs = find_signs()
    els = binary_icosahedral()
    tables = two_i_tables(els, 2 * J + 8)
    br = tables["branching"]
    res = dict(signs_frame_colour_right=list(signs), two_i=tables, spectra={})
    twist_err = 0.0
    for s_val in s_grid:
        clusters = []
        for j in range(J + 1):
            for row in labelled_spectrum(j, s_val, signs):
                r = row["r"]
                for kind in ("slice",):
                    for val in row[kind]:
                        clusters.append(dict(j=j, r=r, value=val, L2_mult=row["L2_mult"],
                                             gauge_blind=row["gauge_mult"] == 0, block_mult=row["block_mult"],
                                             content=f"[{content_name(br[j])}] x [{content_name(br[int(round(2 * r))])}]"))
                if abs(r - (j / 2 + 2)) < 1e-9:
                    assert row["block_mult"] == 1 and row["gauge_mult"] == 0
                    twist_err = max(twist_err, abs(row["H"][0] - ((j + 2 * s_val + 2) ** 2 + 4 * s_val * (1 - s_val))))
        clusters.sort(key=lambda c: c["value"])
        res["spectra"][f"{s_val:.2f}"] = clusters[:24]
    res["twist_closed_form_max_error"] = twist_err
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps(dict(signs=signs, twist_closed_form_max_error=twist_err,
                          branching={n: content_name(br[n]) for n in range(13)}), indent=1))
    for s_val in s_grid:
        print(f"--- s = {s_val:.2f}: lowest slice clusters (value, j, r, L2 multiplicity, gauge-blind, predicted content)")
        for c in res["spectra"][f"{s_val:.2f}"][:10]:
            print(f"  {c['value']:10.5f}  j={c['j']}  r={c['r']:.1f}  mult={c['L2_mult']:3d}  "
                  f"{'blind' if c['gauge_blind'] else 'meets gauge':11s}  {c['content']}")


if __name__ == "__main__":
    main(sys.argv[1])
