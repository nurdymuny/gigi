"""Registered shifted horizontal response study; writes new private receipts."""

import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import scipy.linalg as la
import sympy as sp


HERE = Path(__file__).resolve().parent
REG_SHA = "f17f77362b7ff423f5bcabc644b99643c27d90aa2d5e0cc7a44c24ba7b7a0c51"
SOURCES = {
    "ricci_su3_test2_family.py": "2303f38ca3822cdc3c17a27164f614e36174de9e83f24f591c42e8eae1451305",
    "ricci_su2_spin_sector.py": "9c4ba749f4ff96e045022315e744086d257399b1287383a91f756472f999bf50",
}
ALPHAS = [sp.Rational(1, 4), sp.Rational(1), sp.Rational(4), sp.Rational(16), sp.Rational(64), sp.Rational(256)]
DELTAS = [sp.Rational(1, 100), sp.Rational(1, 20)]
LEVELS = (0, 2, 4, 8, 12)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


assert sha(HERE / "REGISTRATION.md") == REG_SHA
for f, h in SOURCES.items():
    assert sha(HERE / "source" / "scripts" / f) == h
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE / "source" / "scripts"))
import ricci_su3_test2_family as builder  # noqa: E402

SPIN, FRAME, LIE = builder.su2_data()


def herm(x):
    return (x + x.conj().T) / 2


def norm(x):
    return float(np.linalg.norm(x))


def relative(x, scale):
    return norm(x) / max(1.0, norm(scale))


def close(a, b):
    return abs(a - b) <= 1e-8 * (1 + max(abs(a), abs(b)))


def floor_formula(t, x, y, j):
    return (x + (j + 2) / math.sqrt(t)) ** 2 + 2 * math.sqrt(t) * x - y * y


def field(t, x, y, j):
    M = [x * np.eye(3)[0], y * np.eye(3)[1], y * np.eye(3)[2]]
    return builder.hessian_and_gauge(FRAME, [t, 1., 1.], LIE, M, SPIN.spin_rep(j))


def parts(H, G, mu=None):
    U, s, _ = la.svd(G, full_matrices=True)
    r = int(np.sum(s > 1e-10 * (s[0] if s.size else 0.)))
    Q, P = U[:, :r], U[:, r:]
    S = herm(P.conj().T @ H @ P)
    C = P.conj().T @ H @ Q
    B = herm(Q.conj().T @ H @ Q)
    K = herm(Q.conj().T @ G @ G.conj().T @ Q)
    e, v = la.eigh(S)
    if mu is None:
        mu = min(float(e[0]), 0.) - 1.
    T = herm(S - mu * np.eye(len(S)))
    te, tv = la.eigh(T)
    assert te[0] > 0.
    root = (tv * np.sqrt(te)) @ tv.conj().T
    iroot = (tv / np.sqrt(te)) @ tv.conj().T
    errors = {
        "hermiticity": relative(H - H.conj().T, H),
        "frame": relative(U.conj().T @ U - np.eye(len(U)), np.eye(len(U))),
        "horizontal": relative(G.conj().T @ P, G),
        "gauge_reconstruction": relative(G - Q @ (Q.conj().T @ G), G),
        "H_reconstruction": relative(H - P @ S @ P.conj().T - P @ C @ Q.conj().T
                                     - Q @ C.conj().T @ P.conj().T - Q @ B @ Q.conj().T, H),
    }
    return dict(P=P, Q=Q, S=S, C=C, B=B, K=K, T=T, root=root, iroot=iroot, mu=mu,
                slice_eigen=e, slice_vectors=v, rank=r, singular=[float(a) for a in s],
                errors=errors)


def thresholds(p):
    if p["rank"] == 0:
        return {str(delta): 0. for delta in DELTAS}
    B, K, C, T, mu = (p[k] for k in ("B", "K", "C", "T", "mu"))
    N = herm(C.conj().T @ la.solve(T, C, assume_a="pos"))
    out = {}
    for delta in DELTAS:
        mat = herm(float((1 + delta) / delta) * N - (B - mu * np.eye(len(K))))
        out[str(delta)] = max(0., float(la.eigvalsh(mat, K)[-1]))
    return out


def numeric_response(H, G, p, alpha, twist=None):
    P, Q, S, C, B, K, T, rt, irt, mu = (p[k] for k in ("P", "Q", "S", "C", "B", "K", "T", "root", "iroot", "mu"))
    A = herm(H + float(alpha) * G @ G.conj().T)
    Ae = la.eigvalsh(A)
    R = A - mu * np.eye(len(A))
    if Ae[0] <= mu:
        return {"alpha": str(alpha), "admissible": False, "min_shifted": float(Ae[0] - mu)}
    X = la.solve(R, P, assume_a="pos")
    direct = herm(P.conj().T @ X)
    direct_whitened = herm(rt @ direct @ rt)
    excess = float(la.eigvalsh(direct_whitened)[-1] - 1.)
    solve_residual = relative(R @ X - P, P)
    if p["rank"]:
        D = herm(B + float(alpha) * K - mu * np.eye(len(K)))
        Dmin = float(la.eigvalsh(D)[0])
        assert Dmin > 0.
        E = herm(irt @ C @ la.solve(D, C.conj().T, assume_a="pos") @ irt)
        re, rv = la.eigh(E)
        rho = max(0., float(re[-1]))
        assert rho < 1
        f = rt @ rv[:, -1]
        N = herm(C.conj().T @ la.solve(T, C, assume_a="pos"))
        criterion = {}
        for delta in DELTAS:
            smallest = float(la.eigvalsh(herm(D - float((1 + delta) / delta) * N))[0])
            criterion[str(delta)] = {"min_eigenvalue": smallest, "pass": smallest >= 0.}
    else:
        rho, Dmin = 0., None
        f = rt[:, 0]
        criterion = {str(d): {"min_eigenvalue": None, "pass": True} for d in DELTAS}
    scalar_reference = np.real(f.conj() @ la.solve(T, f, assume_a="pos"))
    scalar = float(np.real(f.conj() @ direct @ f) / scalar_reference - 1.)
    schur = rho / (1. - rho)
    consistency = all(close(a, b) for a, b in ((excess, schur), (scalar, schur))) and solve_residual <= 1e-9
    tol_check = all(item["pass"] == (excess <= float(key)) or abs(excess - float(key)) <= 1e-8
                    for key, item in ((sp.Rational(k), v) for k, v in criterion.items()))
    out = {
        "alpha": str(alpha), "admissible": True, "min_shifted": float(Ae[0] - mu), "gauge_D_min": Dmin,
        "direct_excess": excess, "schur_excess": schur, "worst_force_excess": scalar, "rho": rho,
        "solve_residual": solve_residual, "condition_bound": float((Ae[-1]-mu)/(Ae[0]-mu)),
        "criterion": criterion, "G1": bool(consistency), "G2_numeric": bool(tol_check),
    }
    if twist is not None and alpha >= 1:
        V = p["slice_vectors"][:, :2]
        ref = 1. / (twist - mu)
        err = relative(V.conj().T @ direct @ V - ref * np.eye(2), ref * np.eye(2))
        floor_err = max(abs(float(Ae[0]) - twist), abs(float(Ae[1]) - twist),
                        max(abs(p["slice_eigen"][:2] - twist))) / max(1., abs(twist))
        out.update(floor_error=float(floor_err), protected_response_error=err,
                   G1_protected=bool(max(err, floor_err) <= 1e-9))
    return out


def numeric_case(H, G, twist=None):
    p = parts(H, G, None if twist is None else twist - 1.)
    out = {
        "rank": p["rank"], "dimension": len(H), "singular": p["singular"], "mu": p["mu"],
        "slice_floor": float(p["slice_eigen"][0]), "twist": twist,
        "construction_errors": p["errors"], "G0": all(v <= 1e-10 for v in p["errors"].values()),
        "coupling_norm": norm(p["C"]), "HG_relative": relative(H @ G, norm(H) * norm(G)),
        "thresholds": thresholds(p),
        "weights": [numeric_response(H, G, p, a, twist) for a in ALPHAS],
    }
    return out


def exact_builder():
    """Differentiate the scalar energy polynomial with independent frame constants."""
    s = sp.symbols("s", positive=True)
    z = sp.symbols("m0:9", real=True)
    m = [sp.Matrix(z[i*3:(i+1)*3]) for i in range(3)]
    f01 = m[0].cross(m[1]) - 2/s*m[2]
    f02 = m[0].cross(m[2]) + 2/s*m[1]
    f12 = m[1].cross(m[2]) - 2*s*m[0]
    E = sp.Rational(1, 2) * sum(f.dot(f) for f in (f01, f02, f12))
    H = sp.hessian(E, z)
    G = sp.Matrix.vstack(*(sp.Matrix.hstack(*(v.cross(sp.eye(3)[:, i]) for i in range(3))) for v in m))
    return H, G, s, z


def exact_field(polys, t, x, y):
    H, G, s, z = polys
    data = dict(zip(z, [x, 0, 0, 0, y, 0, 0, 0, y]))
    data[s] = sp.sqrt(t)
    return H.subs(data), G.subs(data)


def exact_positive(M):
    minors = [M[:i, :i].det() for i in range(1, M.rows + 1)]
    return all(x > 0 for x in minors), [str(x) for x in minors]


def exact_psd(M):
    minors = []
    for n in range(1, M.rows + 1):
        for ii in itertools.combinations(range(M.rows), n):
            d = M.extract(ii, ii).det()
            minors.append((list(ii), str(d), int(sp.sign(d))))
    return all(d[2] >= 0 for d in minors), minors


def matstr(M):
    return [[str(M[i, j]) for j in range(M.cols)] for i in range(M.rows)]


def exact_case(H, G, mu):
    P = sp.Matrix.hstack(*G.T.nullspace())
    Q = sp.Matrix.hstack(*G.columnspace())
    assert P.T * Q == sp.zeros(P.cols, Q.cols)
    T = P.T * (H - mu*sp.eye(H.rows)) * P
    C = P.T * H * Q
    K = Q.T * G * G.T * Q
    D0 = Q.T * (H - mu*sp.eye(H.rows)) * Q
    N = C.T * T.inv() * C
    Tpos, Tmins = exact_positive(T)
    assert Tpos and exact_positive(K)[0]

    def check(alpha, delta):
        D = D0 + alpha*K
        dpos, dmins = exact_positive(D)
        fullpos, fullmins = exact_positive(D - N)
        mpos, mmins = exact_psd(D - (1 + delta)/delta*N)
        return {"alpha": str(alpha), "D_positive": bool(dpos), "D_leading_minors": dmins,
                "full_shifted_positive": bool(fullpos), "full_schur_leading_minors": fullmins,
                "M_psd": bool(mpos), "M_principal_minors": mmins, "accept": bool(dpos and mpos)}

    def bracket(delta):
        lo, hi = sp.Rational(0), sp.Rational(1)
        low = check(lo, delta)
        if low["accept"]:
            return [low, low]
        high = check(hi, delta)
        while not high["accept"] and hi < 65536:
            hi *= 2
            high = check(hi, delta)
        assert high["accept"]
        for _ in range(22):
            mid = (lo + hi)/2
            v = check(mid, delta)
            if v["accept"]:
                hi, high = mid, v
            else:
                lo, low = mid, v
        return [low, high]

    return {
        "mu": str(mu), "P": matstr(P), "Q": matstr(Q), "H": matstr(H), "G": matstr(G),
        "T_leading_minors": Tmins, "T": matstr(T), "C": matstr(C), "K": matstr(K), "D0": matstr(D0),
        "tolerances": {str(d): {"weights": [check(a, d) for a in ALPHAS], "bracket": bracket(d)} for d in DELTAS},
    }


def check_exact(numeric, exact):
    matches, brackets = [], []
    for key, d in exact["tolerances"].items():
        candidate = numeric["thresholds"][key]
        lo, hi = map(lambda x: float(sp.Rational(x["alpha"])), d["bracket"])
        slack = 1e-8 * (1 + abs(candidate))
        brackets.append(lo - slack <= candidate <= hi + slack)
        for n, e in zip(numeric["weights"], d["weights"]):
            matches.append(e["full_shifted_positive"] == n["admissible"] or abs(n["min_shifted"]) <= 1e-8)
            if e["D_positive"] and n["admissible"]:
                v = n["direct_excess"]
                matches.append((e["accept"] == (v <= float(sp.Rational(key)))) or abs(v-float(sp.Rational(key))) <= 1e-8)
    return bool(all(matches) and all(brackets))


def main():
    controls = {}
    for name, H, G in (
        ("no_gauge", np.array([[2.]]), np.zeros((1, 1))),
        ("decoupled", np.diag([2., 0.]), np.array([[0.], [1.]])),
        ("coupled_2x2", np.array([[2., 1.], [1., 0.]]), np.array([[0.], [1.]])),
    ):
        p = parts(H, G, 0.)
        results = [numeric_response(H, G, p, a) for a in ALPHAS]
        expected = []
        for a, r in zip(ALPHAS, results):
            ans = None if name == "coupled_2x2" and a <= sp.Rational(1, 2) else (float(1/(2*a-1)) if name == "coupled_2x2" else 0.)
            expected.append(ans)
        check = all((v is None and not r["admissible"]) or (v is not None and r["admissible"] and abs(v-r["direct_excess"]) <= 1e-10) for v,r in zip(expected, results))
        controls[name] = {"expected": expected, "weights": results, "thresholds": thresholds(p), "G0": bool(check)}
    for x in (0., 1.):
        for j in (0, 2, 4):
            H, G = field(1., x, x, j)
            n = numeric_case(H,G)
            n["critical_decoupled"] = bool(n["HG_relative"] <= 1e-10 and all(not r["admissible"] or abs(r["direct_excess"]) < 1e-9 for r in n["weights"]))
            controls[f"critical_x{x:g}_j{j}"] = n

    polys = exact_builder()
    numeric, exact = {}, {}
    for t,x,y in itertools.product((4,9), map(sp.Rational, (-3,-2,-1.5)), map(sp.Rational, (.5,1.5,3))):
        for j in LEVELS:
            key = f"t={t},x={x},y={y},j={j}"
            H,G = field(float(t),float(x),float(y),j)
            twist = floor_formula(float(t),float(x),float(y),j)
            n = numeric_case(H,G,twist)
            if j == 0:
                Hr,Gr = exact_field(polys, sp.Rational(t),x,y)
                errH = relative(np.array(Hr.tolist(), float)-H,H)
                errG = relative(np.array(Gr.tolist(), float)-G,G)
                n["exact_builder_error"] = {"H":errH,"G":errG}
                n["G0_exact_builder"] = bool(max(errH,errG)<=1e-12)
                mu = (x+2/sp.sqrt(t))**2 + 2*sp.sqrt(t)*x-y*y-1
                e = exact_case(Hr,Gr,mu)
                n["G2_exact"] = check_exact(n,e)
                exact[key] = e
            numeric[key] = n
        print(f"completed t={t} x={x} y={y}",flush=True)
    gates = {
        "G0_controls": all(v["G0"] and v.get("critical_decoupled", True) for v in controls.values()),
        "G0_in_box": all(v["G0"] and v.get("G0_exact_builder",True) for v in numeric.values()),
        "G1_in_box": all((r["admissible"] or sp.Rational(r["alpha"]) < 1) and
                         (not r["admissible"] or (r["G1"] and r.get("G1_protected",True)))
                         for v in numeric.values() for r in v["weights"]),
        "G2_numeric_in_box": all(not r["admissible"] or r["G2_numeric"] for v in numeric.values() for r in v["weights"]),
        "G2_exact_j0": all(v.get("G2_exact",True) for v in numeric.values()),
    }
    p1 = [k for k,e in exact.items() if e["tolerances"]["1/100"]["weights"][1]["D_positive"] and not e["tolerances"]["1/100"]["weights"][1]["M_psd"]]
    summary = {
        "case_count": len(numeric), "exact_j0_count":len(exact), "gates":gates,
        "P1_exact_j0_floor_but_response_failures_at_alpha1": p1,
        "P1":bool(p1 and gates["G0_controls"]), "P2":bool(gates["G2_exact_j0"] and gates["G2_numeric_in_box"]),
        "admissible_counts": {str(a):sum(v["weights"][i]["admissible"] for v in numeric.values()) for i,a in enumerate(ALPHAS)},
        "threshold_ranges": {str(d):[min(v["thresholds"][str(d)] for v in numeric.values()),max(v["thresholds"][str(d)] for v in numeric.values())] for d in DELTAS},
        "tolerance_pass_counts": {str(a):{str(d):sum(v["weights"][i]["admissible"] and v["weights"][i]["direct_excess"]<=float(d) for v in numeric.values()) for d in DELTAS} for i,a in enumerate(ALPHAS)},
        "alpha1_max_response_excess":max(v["weights"][1]["direct_excess"] for v in numeric.values() if v["weights"][1]["admissible"]),
    }
    for name,data in (("numeric.json",numeric),("exact-j0.json",exact),("controls.json",controls),("summary.json",summary)):
        with (HERE/name).open("x",encoding="utf8",newline="\n") as f:
            json.dump(data,f,indent=2,allow_nan=False); f.write("\n")
    print(json.dumps(summary,indent=2),flush=True)


if __name__ == "__main__":
    main()
