"""The identification bridge beyond sector 0 (docs/research/lattice-bridge-identification-prereg-2026-12-14.md, with
Amendment 1 and its correction).

For s in {0.2, 0.35, 0.5, 0.65, 0.8}: the lowest eight smooth slice clusters (builder vectors, labelled by (j, r);
exactly degenerate clusters with the same (j, r) form one group), mapped onto the 600-cell's links by
    X_e = int_0^1 Ad(e^{tau s Y}) B(tau) dtau,   B(tau) = sum_i Y^i b_i(x e^{tau Y}),   b_i(g)_c = sum_m pi_j(g)[m', m] w[i, c, m],
projected onto the lattice slice inside the predicted content, and compared with the content's eigenlines.
Gates I0-I2; I3 reported.
usage: python research/lattice-bridge-20261214/identify.py OUT.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import expm

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "research" / "gauge-observer-20261202"))
import lattice as SQ3              # noqa: E402  (Square 3, unchanged)
import smooth_round as SR          # noqa: E402
import lattice_measure as LM       # noqa: E402

GRID = [0.2, 0.35, 0.5, 0.65, 0.8]
TH = math.pi / 5
I2 = np.eye(2, dtype=complex)
NAME = {0: "1", 1: "2", 2: "3", 3: "4s", 4: "5", 5: "6"}
TOL_DEG = 1e-9          # Amendment 1, A1
NAMED = 0.75


def smooth_groups(s, signs, jmax=5):
    """Slice clusters of the builder at t = 1, A = s theta, grouped by (j, r) and value."""
    bg = SR.background_family(1.0, 2 * s, 2 * s)
    out = []
    for j in range(jmax + 1):
        H, G = SR.hessian_and_gauge(bg, j)
        T, _ = SR.right_generators(j, signs)
        cw, cv = np.linalg.eigh(sum(Ta @ Ta for Ta in T))
        for rr in sorted({round(float(v), 6) for v in cw}):
            r = (-1 + math.sqrt(1 + 4 * rr)) / 2
            n = int(round(2 * r + 1))
            Q = cv[:, np.abs(cw - rr) < 1e-6]
            U_, sv, _ = np.linalg.svd(Q.conj().T @ G, full_matrices=True)
            rank = int((sv > 1e-10 * max(1.0, sv[0] if len(sv) else 1.0)).sum())
            P = U_[:, rank:]
            if P.shape[1] == 0:
                continue
            ev, vec = np.linalg.eigh(P.conj().T @ Q.conj().T @ H @ Q @ P)
            full = Q @ P @ vec
            i = 0
            while i < len(ev):
                k = i
                while k < len(ev) and abs(ev[k] - ev[i]) <= TOL_DEG * max(1.0, abs(ev[i])):
                    k += 1
                assert (k - i) % n == 0, (j, r, k - i, n)
                out.append(dict(j=j, r=r, value=float(ev[i:k].mean()), m=(k - i) // n, vecs=full[:, i:k]))
                i = k
    out.sort(key=lambda g: g["value"])
    chosen, count = [], 0
    for g in out:
        if count >= 8:
            break
        chosen.append(dict(g, in_eight=True)); count += g["m"]
    if not any(g["j"] == 0 and abs(g["r"] - 2) < 1e-9 for g in chosen):      # A3: the sector-0 control at every s
        chosen += [dict(g, in_eight=False) for g in out if g["j"] == 0 and abs(g["r"] - 2) < 1e-9]
    return chosen


def frame_log(M):
    """Frame components z of log M (e_a = 2 tau_a), for M in SU(2) as a 2x2 matrix."""
    a = max(-1.0, min(1.0, M[0, 0].real))
    phi = math.acos(a)
    if abs(math.sin(phi)) < 1e-12:
        return np.array([math.pi, 0.0, 0.0]) if a < 0 else np.zeros(3)
    return phi * SQ3.coords(M - a * I2) / (2 * math.sin(phi))


def pi_table(L, j):
    rho = SR.S.spin_rep(j)
    pis = [expm(sum(z * rho[a] for a, z in enumerate(frame_log(L.V[x])))) for x in range(len(L.V))]
    rng = np.random.default_rng(7)
    hom = 0.0
    for _ in range(200):                                       # control: pi_j is a homomorphism on 2I
        x, y = rng.integers(0, len(L.V), 2)
        hom = max(hom, float(np.abs(pis[x] @ pis[y] - pis[L.mul[x, y]]).max()))
    return rho, pis, hom


def image(L, s, j, vecs, nodes=24):
    """Orthonormal basis of the real span of the mapped fields (all left indices m', all vectors, Re and Im)."""
    d = j + 1
    rho, pis, hom = pi_table(L, j)
    xg, wg = np.polynomial.legendre.leggauss(nodes)
    taus, wts = 0.5 * (xg + 1), 0.5 * wg
    edge_data = []
    for (x, y) in L.edges:
        h = L.V[L.h_of(x, y)]
        u = (h - math.cos(TH) * I2) / math.sin(TH)
        Ya = SQ3.coords(TH * u) / 2.0                          # frame components of Y = log h
        gen = sum(Ya[a] * rho[a] for a in range(3))
        rows = np.array([(pis[x] @ expm(t * gen)) for t in taus])               # pi_j(x e^{tau Y})
        Ads = np.array([SQ3.ad(math.cos(s * t * TH) * I2 + math.sin(s * t * TH) * u) for t in taus])
        edge_data.append((Ya, rows, Ads))
    fields = []
    for v in vecs.T:
        w = v.reshape(3, 3, d)                                 # [frame i, colour c, V_j index m]
        for mp in range(d):
            X = np.zeros(3 * L.nE, complex)
            for e, (Ya, rows, Ads) in enumerate(edge_data):
                b = np.einsum("tm,icm->tic", rows[:, mp, :], w)          # b_i(g(tau))_c
                B = np.einsum("i,tic->tc", Ya, b)                         # sum_i Y^i b_i
                X[3 * e:3 * e + 3] = np.einsum("t,tab,tb->a", wts, Ads, B)
            fields.append(X.real); fields.append(X.imag)
    M = np.column_stack(fields)
    U_, sv, _ = np.linalg.svd(M, full_matrices=False)
    return U_[:, sv > 1e-8 * sv[0]], hom


def main(out):
    L = SQ3.Lattice()
    for _ in range(50):                                        # control: the lattice's matrices multiply as its table
        x, y = np.random.default_rng(_).integers(0, len(L.V), 2)
        assert np.abs(L.V[x] @ L.V[y] - L.V[L.mul[x, y]]).max() < 1e-12
    cmap = LM.class_index_map(L)
    tables = SR.two_i_tables(SR.binary_icosahedral(), 12)
    irr = {k: np.array(v) for k, v in tables["irreps"].items()}
    dims = {k: int(round(v[0])) for k, v in irr.items()}
    smooth = json.load(open(HERE / "smooth_round.json"))
    signs = tuple(smooth["signs_frame_colour_right"])
    gA = json.load(open(HERE / "lattice_measure.json"))
    c_scale = gA["scale_c"]
    rng = np.random.default_rng(20261214)
    res = dict(per_s={}, gates={}, scale_c=c_scale, signs=signs)
    hom_max = 0.0
    for s in GRID:
        U = L.background(s)
        _, H = SQ3.grad_hess(L, U)
        G = SQ3.gauge_map(L, U)
        KL, KR = LM.class_sums(L, U)
        PL, PR = LM.projectors(L, KL, KR, irr, cmap)
        rows, content_cache = [], {}
        for g in smooth_groups(s, signs):
            pair = f"{NAME[g['j']]}x{NAME[int(round(2 * g['r']))]}"
            a, b = pair.split("x")
            dd = dims[a] * dims[b]
            if pair not in content_cache:
                P = PL[a] @ PR[b]; P = 0.5 * (P + P.T)
                rank = int(round(np.trace(P)))
                Bc = np.linalg.qr(P @ rng.standard_normal((P.shape[0], rank)))[0]
                GB = G.T @ Bc
                sv = np.linalg.svd(GB, compute_uv=False)
                rk = int((sv > 1e-9 * max(1.0, sv[0])).sum())
                Sb = Bc @ np.linalg.svd(GB, full_matrices=True)[2][rk:].T      # slice basis inside the content
                ev, V = np.linalg.eigh(Sb.T @ H @ Sb)
                lines = [Sb @ V[:, k:k + dd] for k in range(0, len(ev), dd)]
                vals = [float(ev[k:k + dd].mean()) for k in range(0, len(ev), dd)]
                content_cache[pair] = (P, Sb, lines, vals)
            P, Sb, lines, vals = content_cache[pair]
            T, hom = image(L, s, g["j"], g["vecs"])
            hom_max = max(hom_max, hom)
            leak = float(np.linalg.norm(T - P @ T) / np.linalg.norm(T))
            Ts = Sb @ (Sb.T @ T)
            gauge_leak = float(1 - np.sum(Ts * Ts) / np.sum(T * T))
            want = g["m"] * dd
            Tq = np.linalg.svd(Ts, full_matrices=False)[0][:, :want]
            omegas = [float(np.trace(Tq.T @ ln @ ln.T @ Tq) / want) for ln in lines]    # sum over lines = 1
            top = sorted(range(len(omegas)), key=lambda k: -omegas[k])[:g["m"]]
            Omega = float(sum(omegas[k] for k in top))                                  # A1, corrected
            named = sorted(top) if Omega >= NAMED else None
            lat = [c_scale * vals[k] for k in sorted(top)]
            rows.append(dict(j=g["j"], r=g["r"], m=g["m"], content=pair, smooth=g["value"],
                             image_dim=int(T.shape[1]), dim_expected=want, leak=leak, gauge_leak=gauge_leak,
                             omegas=omegas, Omega=Omega, named_lines=named, lattice_scaled=lat,
                             lattice_lines_scaled=[c_scale * v for v in vals],
                             rel_err=[abs(x - g["value"]) / max(1e-12, abs(g["value"])) for x in lat],
                             in_eight=g["in_eight"], informative=bool(g["in_eight"] and g["j"] >= 1 and len(lines) >= 2)))
            print(json.dumps(dict(s=s, j=g["j"], r=g["r"], m=g["m"], content=pair, smooth=round(g["value"], 5),
                                  Omega=round(Omega, 6), named=named, n_lines=len(lines),
                                  lattice=[round(x, 5) for x in lat], gauge_leak=round(gauge_leak, 6),
                                  leak=float(f"{leak:.2e}"), dim=f"{T.shape[1]}/{want}")), flush=True)
        res["per_s"][f"{s:.2f}"] = rows
    gated = {s: [r_ for r_ in rows if r_["in_eight"]] for s, rows in res["per_s"].items()}
    # I0: content, dimension, homomorphism, and the sector-0 overlaps against gauntlet A
    s0 = 0.0
    for s, rows in res["per_s"].items():
        for r_ in rows:
            if r_["j"] == 0 and abs(r_["r"] - 2) < 1e-9:
                tw = gA["per_s"][s]["twist"]
                s0 = max(s0, abs(r_["omegas"][0] - tw["omega_low"]), abs(r_["omegas"][1] - tw["omega_high"]))
    leak_max = max(r_["leak"] for rows in res["per_s"].values() for r_ in rows)
    dims_ok = all(r_["image_dim"] == r_["dim_expected"] for rows in res["per_s"].values() for r_ in rows)
    I0 = dict(content_leak_max=leak_max, dims_ok=dims_ok, pi_hom_max=hom_max, sector0_vs_gauntletA=s0,
              PASS=bool(leak_max <= 1e-9 and dims_ok and hom_max <= 1e-10 and s0 <= 1e-9))
    i1, i2 = {}, {}
    for s, rows in gated.items():
        by = {}
        for r_ in rows:
            by.setdefault(r_["content"], []).append(r_)
        named = all(r_["named_lines"] is not None for r_ in rows)
        used_ok = True
        for grp in by.values():
            used = [k for r_ in grp if r_["named_lines"] for k in r_["named_lines"]]
            used_ok &= len(used) == len(set(used))
        i1[s] = dict(all_named=named, distinct=used_ok,
                     informative=sum(1 for r_ in rows if r_["informative"]),
                     informative_named=sum(1 for r_ in rows if r_["informative"] and r_["named_lines"] is not None))
        order = {}
        for k, grp in by.items():
            singles = [r_ for r_ in grp if r_["m"] == 1 and r_["named_lines"] is not None]
            if len(singles) >= 2:                                                  # A2: groups with m >= 2 excluded
                g2 = sorted(singles, key=lambda r_: r_["smooth"])
                order[k] = all(g2[i]["named_lines"][0] < g2[i + 1]["named_lines"][0] for i in range(len(g2) - 1))
        i2[s] = order
    scored = [v for o in i2.values() for v in o.values()]
    res["gates"] = dict(I0=I0, I1=dict(points=i1, PASS=all(v["all_named"] and v["distinct"] for v in i1.values())),
                        I2=dict(points=i2, scored=len(scored), agreeing=sum(scored),
                                PASS=(all(scored) if scored else None)))
    json.dump(res, open(out, "w"), indent=1, default=float)
    print(json.dumps(res["gates"], indent=1, default=float))


if __name__ == "__main__":
    main(sys.argv[1])
