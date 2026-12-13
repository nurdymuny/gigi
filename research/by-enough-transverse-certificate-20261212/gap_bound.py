"""GAP-SPEC.md (registered before this code): rigorous finite-e bound on the avoided gap at the sector-4 tie.
Exact half-turn-even restriction, x-dependent cluster frame {t+, r(x)}, exact Schur complement with certified
remainder c1 e^4 + c2 e^2|mu| + c3 mu^2, monotonicity, Weyl. Writes gap-receipt.json."""
import json
import time
from fractions import Fraction
from pathlib import Path

import sympy as sp
from flint import acb, acb_mat, arb, ctx

from coupling import block, interval, normalized_chart, require, verified_solve
from crossing_check import half_turn
from model import X, assemble
from run_certificate import LO, HI, bounds, enclose_matrix

ctx.prec = 160
HERE = Path(__file__).resolve().parent


def frob(m):
    """Upper bound on the spectral norm: Frobenius norm of the enclosure."""
    s = arb(0)
    for i in range(m.nrows()):
        for j in range(m.ncols()):
            s += abs(m[i, j])**2
    return arb(s.upper()).sqrt().upper()


def inverse(m):
    n = m.nrows()
    one = acb_mat(n, n, [int(i == j) for i in range(n) for j in range(n)])
    z, _ = verified_solve(m, one)
    return z


def contains_zero(m):
    return all(m[i, j].real.contains(0) and m[i, j].imag.contains(0) for i in range(m.nrows()) for j in range(m.ncols()))


def even_basis(S, charges, n):
    N = S.rows
    img = {}
    for i in range(N):
        js = [j for j in range(N) if S[j, i] != 0]
        require(len(js) == 1, "S is not monomial")
        img[i] = (js[0], S[js[0], i])
    vecs = []                      # (dict coord->coeff, |q|, is_field)
    done = set()
    for i in range(N):
        if charges[i] % 2 or i in done:
            continue
        j, s = img[i]
        done |= {i, j}
        if j == i:
            if s == 1:
                vecs.append(({i: sp.Integer(1)}, abs(charges[i]), i < n))
        else:
            vecs.append(({i: 1/sp.sqrt(2), j: s/sp.sqrt(2)}, abs(charges[i]), i < n))
    vecs.sort(key=lambda v: (not v[2],))            # field vectors first
    U = sp.zeros(N, len(vecs))
    for c, (d, _, _) in enumerate(vecs):
        for k, val in d.items():
            U[k, c] = val
    return U, [v[1] for v in vecs], [v[2] for v in vecs]


def main():
    t0 = time.time()
    out = dict(registered=True)
    b, g, charges = assemble()
    n = g.rows
    S = half_turn()
    U, cls, isf = even_basis(S, charges, n)
    m = U.cols
    require((S*U - U).applyfunc(sp.simplify).is_zero_matrix, "V+ not S-even")
    require((U.H*U - sp.eye(m)).applyfunc(sp.simplify).is_zero_matrix, "V+ basis not orthonormal")
    Dfull = sp.diag(*([1]*n + [0]*(b[0].rows - n)))
    bp = [(U.H*bk*U).applyfunc(sp.expand) for bk in b]
    Dp = (U.H*Dfull*U).applyfunc(sp.simplify)
    A_ = [i for i in range(m) if cls[i] in (0, 4)]
    B_ = [i for i in range(m) if cls[i] == 2]
    tp = [i for i in range(m) if cls[i] == 4]
    require(len(tp) == 1 and isf[tp[0]], "expected a single twist coordinate in V+")
    tp = tp[0]
    zero = [i for i in range(m) if cls[i] == 0]
    # G1: class structure (exact)
    def zero_between(M, I, J):
        return all(M[i, j] == 0 for i in I for j in J)
    g1 = dict(b1_AA=zero_between(bp[1], A_, A_), b1_BB=zero_between(bp[1], B_, B_),
              b0_AB=zero_between(bp[0], A_, B_), b2_AB=zero_between(bp[2], A_, B_),
              D_AB=zero_between(Dp, A_, B_), D_diag=all(Dp[i, j] == 0 for i in range(m) for j in range(m) if i != j),
              twist_column_zero=all(sp.expand(bp[0][i, tp]) == 0 for i in range(m)),
              twist_zero_coupling_to_zero_block_B2=None)
    out["G1"] = {k: v for k, v in g1.items() if v is not None}
    out["G1"]["passed"] = all(v for v in out["G1"].values())
    out["dims"] = dict(V_plus=m, class_A=len(A_), class_B=len(B_), zero_block=len(zero))
    print("G1", out["G1"], out["dims"], f"{time.time()-t0:.0f}s", flush=True)
    require(out["G1"]["passed"], "class structure failed")

    def frame(xi):
        """Blocks of the Schur reduction, enclosed for x in the ball xi."""
        B0, B1, B2 = (enclose_matrix(M, xi) for M in bp)
        Dn = enclose_matrix(Dp, xi)
        nfz = sum(isf[i] for i in zero)
        r, piv, _ = normalized_chart(block(B0, zero, zero), nfz)
        RA = [i for k, i in enumerate(zero) if k != piv]
        RB = B_
        def cols(M, rows):
            c_t = block(M, rows, [tp])
            c_r = block(M, rows, zero)*r
            return acb_mat(len(rows), 2, [v for i in range(len(rows)) for v in (c_t[i, 0], c_r[i, 0])])
        rH = r.conjugate().transpose()
        def pp(M):
            a = M[tp, tp]
            bt = (block(M, [tp], zero)*r)[0, 0]
            ct = (rH*block(M, zero, [tp]))[0, 0]
            d = (rH*block(M, zero, zero)*r)[0, 0]
            return acb_mat([[a, bt], [ct, d]])
        beta = cols(B1, RB)
        KB = inverse(block(B0, RB, RB))
        KA = inverse(block(B0, RA, RA))
        C2 = pp(B2) - beta.conjugate().transpose()*KB*beta
        p = (rH*block(B0, zero, zero)*r)[0, 0]
        return dict(B0=B0, B1=B1, B2=B2, D=Dn, r=r, RA=RA, RB=RB, beta=beta, KA=KA, KB=KB, C2=C2, p=p,
                    b1_RA_P=cols(B1, RA), b2_RB_P=cols(B2, RB), b2_RA_P=cols(B2, RA), D_RA_P=cols(Dn, RA))

    xc = (Fraction(LO) + Fraction(HI))/2
    lo_f, hi_f = Fraction(LO), Fraction(HI)
    results = {}
    for w in (Fraction(1, 10000), Fraction(1, 20000), Fraction(1, 50000)):
        W = interval(xc - w, xc + w)
        f = frame(W)
        fl = frame(arb(str(xc - w)))
        fh = frame(arb(str(xc + w)))
        # consistency of class zeros
        require(contains_zero(f["b1_RA_P"]) and contains_zero(f["b2_RB_P"]), "class selection failed on W")
        C2 = f["C2"]
        dt, dr, kap = C2[0, 0], C2[1, 1], C2[0, 1]
        kap_abs = abs(kap)
        k_lo = kap_abs.lower()
        k_hi = kap_abs.upper()
        Dd = abs(dr - dt).upper()
        c0 = (abs(dt) + abs(dr) + kap_abs).upper()
        pmax = abs(f["p"]).upper()
        p_lo_end, p_hi_end = fl["p"].real, fh["p"].real
        # certified norm constants on W
        kA, kB = frob(f["KA"]), frob(f["KB"])
        RA, RB = f["RA"], f["RB"]
        b2aa = frob(block(f["B2"], RA, RA))
        b2b = frob(block(f["B2"], RB, RB))
        dA = frob(block(f["D"], RA, RA))
        dB = frob(block(f["D"], RB, RB))
        c = frob(block(f["B1"], RB, RA))
        bb = frob(f["beta"])
        b2a = frob(f["b2_RA_P"])
        delta = frob(f["D_RA_P"])
        consts = dict(kA=kA, kB=kB, b2aa=b2aa, b2b=b2b, dA=dA, dB=dB, c=c, bb=bb, b2a=b2a, delta=delta)
        best = None
        for e0s in ("0.05", "0.03", "0.02", "0.01", "0.005", "0.002", "0.001", "0.0005", "0.0001"):
            e0 = arb(e0s)
            for m0s in ("0.02", "0.01", "0.005"):
                m0 = arb(m0s)
                lA = e0**2*b2aa + m0*dA
                lB = e0**2*b2b + m0*dB
                if not (kA*lA < 1 and kB*lB < 1):
                    continue
                XA = kA/(1 - kA*lA)
                XB = kB/(1 - kB*lB)
                den = 1 - XB*e0**2*c**2*XA
                if not den > 0:
                    continue
                SB = XB/den
                DB = 1/(1 - kB*lB)
                a1 = XA + XA**2*e0**2*c**2*SB
                a2 = 2*XA*c*SB*bb
                a3 = bb**2*SB*XB*c**2*XA
                a4 = bb**2*kB**2*DB
                c1 = a1*b2a**2 + a2*b2a + a3 + a4*b2b
                c2 = 2*a1*b2a*delta + a2*delta + a4*dB
                c3 = a1*delta**2
                N = a1 + 2*XA*e0*c*SB + SB
                a21 = e0**2*b2a + m0*delta + e0*bb
                ell = 2*delta*N*a21 + N**2*a21**2
                if not ell < 1:
                    continue
                rho_m0 = c1*e0**4 + c2*e0**2*m0 + c3*m0**2
                count_ok = m0 - pmax - c0*e0**2 - rho_m0 > 0
                # near region |p| <= S0 e^2, far region S0 e^2 <= |p| <= pmax
                for S0s in ("6", "10", "20", "40"):
                    S0 = arb(S0s)
                    v = S0 + c0
                    Enear = (c1 + c2*(v + 1) + c3*(v + 1)**2)/(1 - ell)
                    near_consistent = Enear*e0**2 <= 1
                    eta = 2*Enear
                    w_ = 2 + c0/S0
                    phi = (c1*e0**2/S0 + c2*w_*e0**2 + c3*w_**2*pmax)/(1 - ell)
                    far_ok = phi < arb("0.5") and S0*(1 - 2*phi) - Dd >= 2*k_hi
                    iii_ok = (p_lo_end > Dd*e0**2 and p_hi_end < -Dd*e0**2) or \
                             (p_lo_end < -Dd*e0**2 and p_hi_end > Dd*e0**2)
                    eta_ok = eta*e0**2 <= arb("0.01")*2*k_lo
                    if count_ok and near_consistent and far_ok and iii_ok and eta_ok:
                        best = dict(e0=e0s, m0=m0s, S0=S0s, eta=bounds(eta, 6), ell=bounds(ell, 6),
                                    c1=bounds(c1, 6), c2=bounds(c2, 6), c3=bounds(c3, 6), Enear=bounds(Enear, 6),
                                    phi=bounds(phi, 8), rho_m0=bounds(rho_m0, 10))
                        break
                if best:
                    break
            if best:
                break
        results[str(w)] = dict(window=[str(xc - w), str(xc + w)], kappa_abs=bounds(kap_abs), two_kappa_lo=bounds(2*k_lo),
                               two_kappa_hi=bounds(2*k_hi), d_t=bounds(dt.real), d_r=bounds(dr.real), Dd=bounds(Dd, 8),
                               pmax=bounds(pmax, 10), p_at_ends=[bounds(p_lo_end), bounds(p_hi_end)],
                               constants={k: bounds(v, 8) for k, v in consts.items()}, theorem=best)
        print("w", w, json.dumps({k: results[str(w)][k] for k in ("kappa_abs", "pmax", "theorem")}), f"{time.time()-t0:.0f}s",
              flush=True)
    # G2: consistency with the certified values
    cert = dict(d_t=("0.223268703788", "0.223268703790"), d_r=("1.734082745448", "1.734082745472"),
                kappa=("0.167238233215", "0.167238233238"))
    g2 = {}
    for wk, rr in results.items():
        def overlaps(enc, lohi):
            lo_, hi_ = map(float, enc["outward_decimal"]); a, bnd = map(float, lohi)
            return lo_ <= bnd and a <= hi_
        g2[wk] = dict(d_t=overlaps(rr["d_t"], cert["d_t"]), d_r=overlaps(rr["d_r"], cert["d_r"]),
                      kappa=overlaps(rr["kappa_abs"], cert["kappa"]))
    out["G2"] = g2
    out["results"] = results
    good = {wk: rr["theorem"] for wk, rr in results.items() if rr["theorem"]}
    best_w = max(good, key=lambda k: float(good[k]["e0"])) if good else None
    out["best"] = dict(window=best_w, **(good[best_w] if best_w else {}))
    g4 = bool(best_w) and float(good[best_w]["e0"]) >= 1e-4
    out["gates"] = dict(G1=out["G1"]["passed"], G2=all(all(v.values()) for v in g2.values()), G3=bool(good), G4=g4)
    out.update(verdict="pass" if all(out["gates"].values()) else "fail", seconds=time.time()-t0)
    (HERE / "gap-receipt.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps(out["gates"]), out["verdict"], json.dumps(out["best"]))


if __name__ == "__main__":
    main()
