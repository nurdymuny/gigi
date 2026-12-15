"""Lattice gauntlet A, the measurement (docs/research/lattice-gauntlet-A-2026-12-14.md, spec as amended by Amendment 1).

Uses Square 3's lattice, exact Hessian, gauge map and symmetry actions unchanged
(research/gauge-observer-20261202/lattice.py). For s in {0, 0.2, 0.35, 0.5, 0.65, 0.8}:
  - labels every slice eigenvalue by its Gamma-content rho_L (x) rho_R, through character projectors built from the
    class sums of the left and right actions and the 2I characters of smooth_round.py;
  - G0 controls: (a) commutation with symmetry generators; (b) the 1x1 eigenvalue against S''(s)/|v|^2, with S''
    differentiated analytically; (c) content dimensions against lattice_content.json; (d) rank G; (e) the mirror;
  - G1: the floor's content and sign; G2': the twist identified by overlap through the exact sector-0 map
    X_e = int_0^1 Ad(h_e^{s tau}) b(Y_e) d tau; benchmarks delta, G2 (class check), G3, G5 (between classes).
usage: python research/lattice-bridge-20261214/lattice_measure.py OUT.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "research" / "gauge-observer-20261202"))
import lattice as SQ3          # noqa: E402  (Square 3, unchanged)
import smooth_round as SR      # noqa: E402

GRID = [0.0, 0.2, 0.35, 0.5, 0.65, 0.8]
TH = math.pi / 5
I2 = np.eye(2, dtype=complex)


def class_index_map(L):
    """Square 3's classes (by real part) -> smooth_round's class order (by angle)."""
    out = {}
    for ci, K in enumerate(L.classes):
        alpha = math.acos(max(-1.0, min(1.0, L.re[K[0]])))
        k = int(np.argmin([abs(alpha - a) for a in SR.CLASS_ANGLES]))
        assert abs(alpha - SR.CLASS_ANGLES[k]) < 1e-9
        out[ci] = k
    return out


def class_sums(L, U):
    n = 3 * L.nE
    KL, KR = [np.zeros((n, n)) for _ in range(9)], [np.zeros((n, n)) for _ in range(9)]
    for ci, K in enumerate(L.classes):
        for k in K:
            KL[ci] += SQ3.rep(L, U, k, "L")[0].toarray()
            KR[ci] += SQ3.rep(L, U, k, "R")[0].toarray()
    return KL, KR


def projectors(L, KL, KR, irr, cmap):
    PL, PR = {}, {}
    for name, chi in irr.items():
        d = chi[0]
        PL[name] = sum((d / 120.0) * chi[cmap[ci]] * KL[ci] for ci in range(9))
        PR[name] = sum((d / 120.0) * chi[cmap[ci]] * KR[ci] for ci in range(9))
    return PL, PR


def exact_S2(L, s):
    """S''(s) for S(s) = sum_tri (1 - Re tr W/2), W = prod of h^s around each triangle; analytic derivatives."""
    U = L.background(s)
    tot = 0.0
    for (x, y, z) in L.tris:
        Ws, Ds = [], []
        for (a, b) in ((x, y), (y, z), (z, x)):
            e, kd, Us = SQ3.slot(L, U, a, b)
            h = L.V[L.h_of(*L.edges[e])]
            u = (h - math.cos(TH) * I2) / math.sin(TH)          # generator direction of the stored orientation
            Ws.append(Us if kd > 0 else Us.conj().T)
            Ds.append(TH * u if kd > 0 else -TH * u)            # d/ds of U^{+-1} = (+-theta u) U^{+-1}
        def term(i_set):
            M = I2
            for k in range(3):
                Mk = Ws[k]
                for _ in range(i_set.count(k)):
                    Mk = Ds[k] @ Mk
                M = M @ Mk
            return M
        W2 = term([0, 0]) + term([1, 1]) + term([2, 2]) + 2 * (term([0, 1]) + term([0, 2]) + term([1, 2]))
        tot += -0.5 * np.trace(W2).real
    return tot


def sector0_map(L, s, S):
    """X_e = int_0^1 Ad(h^{s tau}) b(Y_e) dtau for b_i = sum_c S[i,c] tau_c, Y = log h (frame components Y^a = coords/2)."""
    nodes, weights = np.polynomial.legendre.leggauss(32)
    taus, wts = 0.5 * (nodes + 1), 0.5 * weights
    X = np.zeros(3 * L.nE)
    for e, (x, y) in enumerate(L.edges):
        h = L.V[L.h_of(x, y)]
        u = (h - math.cos(TH) * I2) / math.sin(TH)
        Ya = SQ3.coords(TH * u) / 2.0
        B = Ya @ S                                             # tau-components of b(Y) = sum_a Y^a b_a
        acc = np.zeros(3)
        for t, w in zip(taus, wts):
            Ut = math.cos(s * t * TH) * I2 + math.sin(s * t * TH) * u
            acc += w * (SQ3.ad(Ut) @ B)
        X[3 * e:3 * e + 3] = acc
    return X


def orth(M, tol=1e-9):
    if M.shape[1] == 0:
        return M
    U, sv, _ = np.linalg.svd(M, full_matrices=False)
    return U[:, sv > tol * max(1.0, sv[0])]


def main(out):
    L = SQ3.Lattice()
    cmap = class_index_map(L)
    tables = SR.two_i_tables(SR.binary_icosahedral(), 12)
    irr = {k: np.array(v) for k, v in tables["irreps"].items()}
    dims = {k: int(round(v[0])) for k, v in irr.items()}
    content = json.load(open(HERE / "lattice_content.json"))
    smooth = json.load(open(HERE / "smooth_round.json"))
    sym_basis = []
    for (i, j) in [(0, 0), (1, 1), (0, 1), (0, 2), (1, 2)]:
        S = np.zeros((3, 3)); S[i, j] = S[j, i] = 1.0
        if (i, j) == (0, 0):
            S = np.diag([1.0, -1.0, 0.0])
        elif (i, j) == (1, 1):
            S = np.diag([1.0, 1.0, -2.0]) / math.sqrt(3)
        sym_basis.append(S)
    rng = np.random.default_rng(20261214)
    res = dict(per_s={}, controls={}, gates={})
    spectra = {}
    for s in GRID:
        U = L.background(s)
        _, H = SQ3.grad_hess(L, U)
        G = SQ3.gauge_map(L, U)
        KL, KR = class_sums(L, U)
        PL, PR = projectors(L, KL, KR, irr, cmap)
        # G0(a): commutation with one left and one right generator from the largest classes
        kL, kR = L.classes[2][0], L.classes[5][0]
        RLk = SQ3.rep(L, U, kL, "L")[0].toarray(); RRk = SQ3.rep(L, U, kR, "R")[0].toarray()
        RLs = SQ3.rep(L, U, kL, "L")[1].toarray(); RRs = SQ3.rep(L, U, kR, "R")[1].toarray()
        comm = max(np.abs(H @ RLk - RLk @ H).max(), np.abs(H @ RRk - RRk @ H).max(),
                   np.abs(RLk @ G - G @ RLs).max(), np.abs(RRk @ G - G @ RRs).max())
        rankG = int(np.linalg.matrix_rank(G, tol=1e-9 * np.linalg.norm(G, 2)))
        labelled, dim_ok = {}, True
        for pair, mult in content["link"].items():
            a, b = pair.split("x")
            P = PL[a] @ PR[b]
            P = 0.5 * (P + P.T)
            rank = int(round(np.trace(P)))
            if rank != mult * dims[a] * dims[b]:
                dim_ok = False
            B = np.linalg.qr(P @ rng.standard_normal((P.shape[0], rank)))[0]
            if np.abs(P @ B - B).max() > 1e-8:
                dim_ok = False
            N = np.linalg.svd(G.T @ B, full_matrices=True)[2]
            r = int((np.linalg.svd(G.T @ B, compute_uv=False) > 1e-9).sum())
            Sb = B @ N[r:].T
            ev = np.sort(np.linalg.eigvalsh(Sb.T @ H @ Sb)) if Sb.shape[1] else np.array([])
            d = dims[a] * dims[b]
            vals = [float(ev[k:k + d].mean()) for k in range(0, len(ev), d)]
            spread = max((float(ev[k:k + d].max() - ev[k:k + d].min()) for k in range(0, len(ev), d)), default=0.0)
            labelled[pair] = dict(values=vals, spread=spread, B=B if pair == "1x5" else None)
        # G0(b): the breathing eigenvalue against S''/|v|^2
        v = np.concatenate([SQ3.coords(TH * (L.V[L.h_of(x, y)] - math.cos(TH) * I2) / math.sin(TH)) for (x, y) in L.edges])
        lam_br = labelled["1x1"]["values"][0]
        S2 = exact_S2(L, s)
        br_rel = abs(lam_br - S2 / (v @ v)) / max(1e-12, abs(S2 / (v @ v)))
        # sector-0 identification bridge for the twist (and the breathing control)
        B15 = labelled["1x5"]["B"]
        H15 = B15.T @ H @ B15
        w15, V15 = np.linalg.eigh(0.5 * (H15 + H15.T))
        low, high = B15 @ V15[:, :5], B15 @ V15[:, 5:]
        T = orth(np.column_stack([sector0_map(L, s, S) for S in sym_basis]))
        P15 = B15 @ B15.T
        leak = float(np.linalg.norm(T - P15 @ T) / np.linalg.norm(T))
        om_low = float(np.trace(T.T @ low @ low.T @ T) / 5.0)
        om_high = float(np.trace(T.T @ high @ high.T @ T) / 5.0)
        xb = sector0_map(L, s, np.eye(3))
        br_cos2 = float((xb @ v) ** 2 / ((xb @ xb) * (v @ v)))
        spectra[s] = {k: v_["values"] for k, v_ in labelled.items()}
        res["per_s"][f"{s:.2f}"] = dict(
            commutation_max=float(comm), rank_G=rankG, content_dims_ok=dim_ok,
            breathing=dict(lattice=lam_br, S2_over_v2=float(S2 / (v @ v)), rel=float(br_rel)),
            spread_max=max(v_["spread"] for v_ in labelled.values()),
            twist=dict(leak_out_of_1x5=leak, omega_low=om_low, omega_high=om_high,
                       eig_low=float(w15[:5].mean()), eig_high=float(w15[5:].mean()), breathing_map_cos2=br_cos2),
            slice={k: v_["values"] for k, v_ in labelled.items() if v_["values"]})
        print(json.dumps(dict(s=s, commutation=float(comm), rank_G=rankG, dims_ok=dim_ok, breathing_rel=float(br_rel),
                              twist_omega_low=om_low, leak=leak, br_cos2=br_cos2)), flush=True)
    # scale and benchmarks
    c = 4.0 / spectra[0.0]["1x1"][0]
    res["scale_c"] = c
    def floor_of(s):
        best = min(((v, k) for k, vals in spectra[s].items() for v in vals), key=lambda t: t[0])
        return dict(value=best[0], scaled=c * best[0], content=best[1])
    g1 = {}
    for s in GRID[1:]:
        f = floor_of(s)
        want_sign = 1 if s in (0.2, 0.8) else -1
        g1[f"{s:.2f}"] = dict(**f, content_ok=f["content"] == "1x1", sign_ok=(f["value"] > 0) == (want_sign > 0))
    res["gates"]["G1"] = dict(points=g1, PASS=all(v["content_ok"] and v["sign_ok"] for v in g1.values()))
    g2p, prev = {}, None
    for s in GRID:
        tw = res["per_s"][f"{s:.2f}"]["twist"]
        om = max(tw["omega_low"], tw["omega_high"])
        partner = ("low" if tw["omega_low"] >= tw["omega_high"] else "high") if om >= 0.75 else "mixed"
        lam = tw["eig_low"] if partner == "low" else (tw["eig_high"] if partner == "high" else None)
        g2p[f"{s:.2f}"] = dict(partner=partner, scaled=(c * lam if lam is not None else None), smooth=4 + 12 * s)
    scaled = [v["scaled"] for v in g2p.values()]
    rising = all(a is not None and b is not None and b > a for a, b in zip(scaled, scaled[1:]))
    res["gates"]["G2prime"] = dict(points=g2p, PASS=all(v["partner"] == "low" for v in g2p.values()) and rising)
    # G0(e) mirror
    mirror = 0.0
    for s, t in ((0.2, 0.8), (0.35, 0.65), (0.5, 0.5)):
        for k, vals in spectra[s].items():
            a, b = k.split("x"); kk = f"{b}x{a}"
            other = spectra[t].get(kk, [])
            if len(vals) != len(other):
                mirror = float("inf"); continue
            for x1, x2 in zip(vals, other):
                mirror = max(mirror, abs(x1 - x2) / max(1.0, abs(x1)))
    res["controls"] = dict(
        G0a_commutation_max=max(v["commutation_max"] for v in res["per_s"].values()),
        G0b_breathing_rel_max=max(v["breathing"]["rel"] for v in res["per_s"].values()),
        G0c_content_dims_ok=all(v["content_dims_ok"] for v in res["per_s"].values()),
        G0d_rank=[res["per_s"][f"{s:.2f}"]["rank_G"] for s in GRID],
        G0e_mirror_rel_max=mirror,
        twist_leak_max=max(v["twist"]["leak_out_of_1x5"] for v in res["per_s"].values()),
        breathing_map_cos2_min=min(v["twist"]["breathing_map_cos2"] for v in res["per_s"].values()))
    # benchmark delta at s = 0, G3 and G5 (between classes)
    def smooth_by_content(s):
        out = {}
        for cl in smooth["spectra"][f"{s:.2f}"]:
            L_, R_ = cl["content"].split(" x ")
            if "+" in L_ or "+" in R_:
                continue
            out.setdefault(f"{L_.strip('[]')}x{R_.strip('[]')}", []).append(cl["value"])
        return {k: sorted(v) for k, v in out.items()}
    def matched(s):
        sm = smooth_by_content(s); pairs = []
        for k, vals in sm.items():
            lat = sorted(spectra[s].get(k, []))
            for i, v in enumerate(vals):
                if i < len(lat):
                    pairs.append((k, v, c * lat[i]))
        return pairs
    delta = max(abs(lv - sv) for k, sv, lv in matched(0.0) if sv <= 9.0)
    res["benchmark_delta"] = delta
    g3, g5 = {}, {}
    for s in GRID[1:]:
        sm = smooth_by_content(s)
        low_lat = [(k, c * v) for k, vals in spectra[s].items() for v in vals if c * v <= 9.0]
        ok = all(any(x <= 9.0 + delta for x in sm.get(k, [])) for k, _ in low_lat)
        g3[f"{s:.2f}"] = dict(n_low_lattice=len(low_lat), all_in_hosting_content=ok)
        prs = [(k, sv, lv) for (k, sv, lv) in matched(s)]
        prs = sorted(prs, key=lambda t: t[1])[:8]
        scored = agree = 0
        for i in range(len(prs)):
            for j in range(i + 1, len(prs)):
                if prs[i][0] == prs[j][0] or abs(prs[i][1] - prs[j][1]) <= 2 * delta:
                    continue
                scored += 1
                agree += int((prs[i][1] < prs[j][1]) == (prs[i][2] < prs[j][2]))
        g5[f"{s:.2f}"] = dict(scored_pairs=scored, agreeing=agree)
    res["benchmarks"] = dict(delta=delta, G3=g3, G5_between_classes=g5,
                             G2_class_check={f"{s:.2f}": dict(n_1x5=len(spectra[s]["1x5"]),
                                                              lower_scaled=c * min(spectra[s]["1x5"])) for s in GRID})
    json.dump(res, open(out, "w"), indent=1, default=float)
    print(json.dumps(dict(controls=res["controls"], G1=res["gates"]["G1"]["PASS"], G2prime=res["gates"]["G2prime"],
                          delta=delta, G3=g3, G5=g5), indent=1, default=float))


if __name__ == "__main__":
    main(sys.argv[1])
