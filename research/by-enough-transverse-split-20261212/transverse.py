"""Local perturbation theory in an orthonormal chart of the moving gauge slice."""

import numpy as np


def adj(a):
    return a.conj().T


def norm(a):
    return float(np.linalg.norm(a, 2))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def slice_jet(h, g, n, j):
    h0, h1, h2 = h
    g0, g1 = g
    normal = adj(g0) @ j
    t1 = -np.linalg.solve(normal, adj(g1) @ n)
    t2 = -np.linalg.solve(normal, adj(g1) @ j @ t1)
    w1 = j @ t1
    w2 = j @ t2 - 0.5 * n @ adj(t1) @ t1
    a0 = adj(n) @ h0 @ n
    a1 = adj(n) @ h1 @ n + adj(w1) @ h0 @ n + adj(n) @ h0 @ w1
    a2 = (adj(n) @ h2 @ n + adj(w1) @ h1 @ n + adj(n) @ h1 @ w1
          + adj(w1) @ h0 @ w1 + adj(w2) @ h0 @ n + adj(n) @ h0 @ w2)
    return a0, a1, a2


def reduced_model(a0, a1, a2, ax, e, lam):
    require(e.shape[1] == 3 and e.shape[0] > 3, "need a three-mode cluster")
    require(norm(adj(e) @ e - np.eye(3)) <= 1e-9, "cluster basis is not orthonormal")
    require(norm(a0 @ e - lam * e) <= 1e-8, "baseline is not the isolated tie")
    r = np.linalg.qr(e, mode="complete")[0][:, 3:]
    complement = adj(r) @ a0 @ r - lam * np.eye(r.shape[1])
    isolation = float(min(abs(np.linalg.eigvalsh(complement))))
    require(isolation > 1e-3, "need an isolated three-mode cluster")
    er = adj(e) @ a1 @ r
    virtual = -er @ np.linalg.solve(complement, adj(er))
    direct = adj(e) @ a2 @ e
    return dict(first=adj(e) @ a1 @ e, slope=adj(e) @ ax @ e,
                second=direct + virtual, direct=direct, virtual=virtual,
                isolation=isolation)


def center(model):
    a, k = model["slope"], model["second"]
    require(norm(model["first"]) <= 1e-9, "unexpected first-order mixing or shift")
    require(max(norm(a - np.diag(np.diag(a))), abs(a[0, 0]-a[2, 2])) <= 1e-9,
            "unexpected detuning slope structure")
    require(all(norm(v - adj(v)) <= 1e-8 for v in (a, k)), "non-Hermitian cluster model")
    require(max(abs(k[0, 2]), abs(k[2, 0]), abs(k[0, 0]-k[2, 2])) <= 1e-8,
            "second-order charge mask or twist equality failed")
    slope_difference = float((a[1, 1] - a[0, 0]).real)
    require(abs(slope_difference) > 1e-3, "no transverse detuning")
    mixing = norm(k[[0, 2], 1])
    if mixing <= 1e-6:
        return None
    offset = float((k[0, 0] - k[1, 1]).real) / slope_difference
    values = np.linalg.eigvalsh(offset * a + k)
    gaps = np.diff(values)
    require(max(abs(gaps - mixing)) <= 1e-8, "centered three-mode gaps do not match mixing")
    return dict(offset=offset, mixing=mixing, eigenvalues=values, gaps=gaps,
                relative_slope=slope_difference)
