"""Basis-only certificate. Does not assemble a Hessian or compute spectral counts."""

import argparse
import hashlib
import json
import math
import os
import platform
import sys
import time
import types
from pathlib import Path

import numpy as np
from flint import acb, arb, ctx


HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "lattice-bridge-20261214"
U = arb(2) ** -53
TINY = arb("1e-290")
ENTRY = 2.0 ** -43


class Refusal(Exception):
    pass


def require(condition, message):
    if not condition:
        raise Refusal(message)


def upper(x):
    return 0.0 if x.is_zero() else math.nextafter(float(x.upper()), math.inf)


def absolute_upper(x):
    return abs(x).upper()


def amplitude(A):
    return float(max(np.abs(A.real).max(initial=0), np.abs(A.imag).max(initial=0)))


def kernel_bound(k):
    # Complex dot products with coordinate components <= 2. Each component
    # sums <= 2k signed products of magnitude <= 4. This also covers the
    # subtraction of two products, and includes a subnormal allowance.
    return 64 * (k + 3) ** 2 * U + TINY


def exact_rank(trace, ceiling):
    require(trace.is_finite(), "non-finite character trace")
    k = round(float(trace.mid()))
    require(0 <= k <= ceiling and trace.contains(k) and trace > k - 1 and trace < k + 1,
            f"no isolated integer character rank: {trace}")
    return k


def seed(E):
    d = E.shape[0]
    require(E.shape == (d, d) and np.isin(E, [-1, 0, 1]).all()
            and np.all(np.count_nonzero(E, axis=0) == 1) and np.array_equal(E, E.T),
            "invalid real structure")
    w = np.zeros(d, dtype=complex)
    if E[0, 0] != 0:
        w[0] = 1 if E[0, 0] == 1 else 1j
        return w, arb(0)
    a = 1 / math.sqrt(2)
    w[:] = a * E[:, 0]
    w[0] = a
    return w, arb(2).sqrt() * absolute_upper(arb(a) - 1 / arb(2).sqrt())


def real_templates(T, E):
    p = np.argmax(np.abs(E), axis=0)
    s = E[p, np.arange(len(p))]
    T = np.asarray(T, dtype=complex).copy()
    for j, i in enumerate(p):
        if i > j:
            T[..., i] = s[j] * T[..., j].conj()
        elif i == j:
            T[..., j] = T[..., j].real if s[j] == 1 else 1j * T[..., j].imag
    return T


def propose(D, B, E, rank):
    d = E.shape[0]
    if rank == 0:
        return np.empty((0, 3, d), dtype=complex)
    proj = sum(np.kron(b.T, z.T) for z, b in zip(D, B)) / len(D)
    vecs = np.linalg.svd(proj, full_matrices=False)[0][:, :rank].T.reshape(rank, 3, d)
    partner = vecs.conj() @ E
    real = np.concatenate(((vecs + partner) * 0.5, (vecs - partner) * 0.5j))
    X = real.reshape(2 * rank, 3 * d)
    Vh = np.linalg.svd(np.hstack((X.real, X.imag)), full_matrices=False)[2][:rank]
    return real_templates((Vh[:, :3*d] + 1j * Vh[:, 3*d:]).reshape(rank, 3, d), E)


def character_rank(D, B, dD, dB):
    d = D.shape[-1]
    center = sum(sum(arb(float(z[i, i].real)) for i in range(d)) *
                 sum(arb(float(b[i, i])) for i in range(3)) for z, b in zip(D, B)) / len(B)
    # |tr(error)| <= dimension * operator-norm error.
    radius = 3 * d * (dD + dB + dD * dB)
    return exact_rank(center + arb(0, radius.upper()), 3 * d)


def frobenius_defect(T, D, B, dD, dB, tnorm):
    d = T.shape[-1]
    R = T[None] @ D[:, None] - B[:, None] @ T[None]
    return (arb(3 * d).sqrt() * (2 * arb(amplitude(R)) + kernel_bound(d)) + tnorm * (dD + dB)).upper()


def check_orbit(T, D, B, E, size, dD, dB):
    w, dw = seed(E)
    d = len(w)
    require(size > 0 and len(D) == len(B) != 0 and amplitude(D) <= 2 and amplitude(B) <= 2,
            "invalid stabilizer or transport coefficient")
    rank = character_rank(D, B, dD, dB)
    require(T.shape == (rank, 3, d), "proposal does not have the character rank")
    if rank == 0:
        return {"rank": 0, "gram": 0.0, "distance": 0.0}
    p = np.argmax(np.abs(E), axis=0)
    s = E[p, np.arange(d)]
    require(amplitude(T) <= 2 and np.array_equal(T[..., p] * s, T.conj()), "proposal is not exactly real")
    tf = T.reshape(rank, 3 * d)
    gram = tf.conj() @ tf.T - np.eye(rank)
    b = rank * (2 * arb(amplitude(gram)) + kernel_bound(3 * d))
    tn = (1 + b).sqrt()
    dt = frobenius_defect(T, D, B, dD, dB, tn)
    a = arb(rank).sqrt() * dt
    gram_bound = b + (2 * tn + a) * a
    require(gram_bound < arb(1) / 100, f"projected Gram defect exceeds gate: {gram_bound}")

    scale = (arb(d) / size).sqrt()
    scale_rel = absolute_upper(arb(math.sqrt(d / size)) / scale - 1)
    local = dt + tn * (dB + dD + dB * dD + (1 + dB) * (1 + dD) * dw)
    distance = arb(rank * d).sqrt() * ((1 + scale_rel) * local + scale_rel * (tn + dt))
    require(distance <= arb("0.000001"), f"lift distance exceeds gate: {distance}")
    return {"rank": rank, "gram": upper(gram_bound), "distance": upper(distance), "template_defect": upper(dt)}


def disjoint_max(values):
    return max(values, default=0.0)


def q2m(q):
    a, b, c, d = q
    return [[acb(a, b), acb(c, d)], [acb(-c, d), acb(a, -b)]]


def exact_power(A, n):
    out = [[acb(0) for _ in range(n + 1)] for _ in range(n + 1)]
    for k in range(n + 1):
        for p in range(n - k + 1):
            for q in range(k + 1):
                j = p + q
                c = math.comb(n - k, p) * math.comb(k, q) * (arb(math.comb(n, k)) / math.comb(n, j)).sqrt()
                out[j][k] += c * A[0][0] ** (n-k-p) * A[1][0] ** p * A[0][1] ** (k-q) * A[1][1] ** q
    return out


def exact_q(q):
    phi = (1 + arb(5).sqrt()) / 2
    types_ = [(arb(0), arb(0)), (arb(1)/2, arb(1)/2), (arb(1), arb(1)),
              (phi/2, (1-phi)/2), ((phi-1)/2, -phi/2)]
    Q, Qg = [], []
    for x in q:
        matches = [(z, zg) for z, zg in types_ if abs(arb(abs(float(x))) - z) < arb(ENTRY)]
        require(len(matches) == 1, "group coordinate is not uniquely isolated")
        z, zg = matches[0]; sign = -1 if x < 0 else 1
        Q.append(sign * z); Qg.append(sign * zg)
    return q2m(Q), q2m(Qg)


def inspect_acb(candidate, exact):
    for ii, row in enumerate(exact):
        for jj, z in enumerate(row):
            v = candidate[ii, jj]
            require(abs(z.real - arb(float(v.real))) < arb(ENTRY) and abs(z.imag - arb(float(v.imag))) < arb(ENTRY),
                    "group/irrep coefficient exceeds ball input gate")


def inspect_inputs(C, pts, bg, F, IR, Q, iv):
    elems = C.P[:120]
    Dirr = F.irreps_bounded(elems)[0]
    for i, q in enumerate(elems):
        A, Ag = exact_q(q)
        inspect_acb(C.A[i], A)
        for name in IR.NAMES:
            if name == "4":
                ref = [[A[j//2][k//2] * Ag[j%2][k%2] for k in range(4)] for j in range(4)]
            else:
                ref = exact_power(Ag if "'" in name else A, int(2 * IR.SPIN[name]))
            inspect_acb(Dirr[name][i], ref)
    Uiv = Q.u0_intervals(C, pts)
    cap = iv.mpf(ENTRY)
    for approx, exact in zip(bg["U"], Uiv, strict=True):
        for i, j in ((0, 0), (0, 1), (1, 0), (1, 1)):
            for v, z in zip((approx[i, j].real, approx[i, j].imag), exact[i][j]):
                require(abs(iv.mpf(float(v)) - z).b < cap, "midpoint link coefficient exceeds interval input gate")
    return Dirr


def validate_partition(orbits, size):
    seen = np.zeros(size, bool)
    for o in orbits:
        ids = list(o["trans"])
        stabilizer = {(a, b) for a, b, _ in o["stab"]}
        require(len(stabilizer) == len(o["stab"]) and len(stabilizer) * len(ids) == 14400,
                "orbit-stabilizer gate")
        require(o["e0"] in o["trans"] and min(ids) >= 0 and max(ids) < size and not seen[ids].any(),
                "overlapping or invalid orbit support")
        seen[ids] = True
    require(seen.all(), "incomplete orbit partition")


def chart(orbits, Da, Db, E, dD, dB, archived):
    require(len(orbits) == len(archived), "orbit count differs from archive")
    summaries = []
    for i, (o, expected) in enumerate(zip(orbits, archived, strict=True)):
        D = np.array([np.kron(Da[a], Db[b]) for a, b, _ in o["stab"]])
        B = np.array([B for _, _, B in o["stab"]])
        try:
            rank = character_rank(D, B, dD, dB)
            require(rank == expected, f"rank {rank} differs from archive {expected}")
            T = propose(D, B, E, rank)
            summaries.append(check_orbit(T, D, B, E, len(o["trans"]), dD, dB))
        except Refusal as e:
            raise Refusal(f"orbit {i}: {e}") from e
    return dict(copies=sum(o["rank"] for o in summaries), orbits=summaries,
                distance=disjoint_max(o["distance"] for o in summaries), gram=disjoint_max(o["gram"] for o in summaries))


def original_modules():
    if os.name == "nt" and "resource" not in sys.modules:
        stub = types.ModuleType("resource")

        def unavailable(name):
            if name.startswith("__"):
                raise AttributeError(name)
            raise RuntimeError("POSIX resource accounting unavailable on this host")

        stub.__getattr__ = unavailable
        sys.modules["resource"] = stub
    sys.path.insert(0, str(ORIGINAL))
    import stageD_level2 as L2
    import stageD_square1b as Q
    import sweep_frob as F
    import sweep_irreps as IR
    from mpmath import iv
    return L2, Q, F, IR, iv


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_mesh(level, report):
    L2, Q, F, IR, iv = original_modules()
    C, pts, _, _, _ = L2.build(level)
    print(f"level {level}: mesh built; inspecting coefficient inputs", flush=True)
    bg = C.background(0.5)
    D = inspect_inputs(C, pts, bg, F, IR, Q, iv)
    LT, ST = F.link_transports(C, bg), F.site_transports(C)
    validate_partition(LT, C.nE)
    validate_partition(ST, C.n)
    # Ad(U) is conjugation in Hilbert-Schmidt norm. ||dU|| <= 4*ENTRY.
    # The direct 16-term adjoint evaluation has <= 4096*u spectral error;
    # two length-3 real products in a link transport use another 4096*u.
    eta = 4 * arb(ENTRY)
    dBsite = 2 * eta + eta**2 + 4096 * U
    dBlink = (1 + dBsite)**3 - 1 + 4096 * U
    require(amplitude(bg["U"]) <= 2 and amplitude(C.A) <= 2 and
            all(amplitude(B) <= 2 for orbs in (LT, ST) for o in orbs for _, _, B in o["trans"].values()),
            "transport outside rounding envelope")
    archive = ORIGINAL / f"stageD_sweep_level{level}.json"
    report.update(archive_sha256=digest(archive), sites=C.n, links=C.nE, entry_gate=ENTRY,
                  transport_error={"link": upper(dBlink), "site": upper(dBsite)}, blocks={})
    saved = {r["block"]: r for r in json.loads(archive.read_text())["blocks"]}
    for a in IR.NAMES:
        for b in IR.NAMES:
            if (a in IR.SPINORIAL) != (b in IR.SPINORIAL):
                continue
            key = f"{a}x{b}"
            print(f"level {level}: {key}", flush=True)
            da, db = D[a].shape[1], D[b].shape[1]
            d = da * db
            e1, e2 = 2 * da * arb(ENTRY), 2 * db * arb(ENTRY)
            # One complex product per Kronecker entry, with tested input cap.
            dD = e1 + e2 + e1 * e2 + d * (64 * U + TINY)
            E = np.kron(IR.real_structure(a), IR.real_structure(b))
            link = chart(LT, D[a], D[b], E, dD, dBlink, saved[key]["link_mult"])
            site = chart(ST, D[a], D[b], E, dD, dBsite, saved[key]["gauge_mult"])
            require(link["copies"] == saved[key]["link_copies"] and site["copies"] == saved[key]["gauge_copies"],
                    f"{key}: archived multiplicities differ")
            V, W = arb(link["distance"]), arb(site["distance"])
            nv, nw = (1 + arb(link["gram"])).sqrt(), (1 + arb(site["gram"])).sqrt()
            report["blocks"][key] = dict(dimension=d, link=link, site=site, D_error=upper(dD),
                relative_reduced_error=dict(A=upper(V * (2 * nv + V)), M=upper(V * (2 * nv + V)),
                                            C=upper(W * nv + (nw + W) * V)))
    blocks = report["blocks"]
    require(len(blocks) == 41 and set(blocks) == set(saved), "not the 41 archived admissible blocks")
    report["weighted_dimensions"] = {k: sum(r["dimension"] * r[k]["copies"] for r in blocks.values())
                                      for k in ("link", "site")}
    require(report["weighted_dimensions"] == {"link": 3 * C.nE, "site": 3 * C.n}, "incomplete weighted dimensions")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("level", choices=["1", "2w"])
    p.add_argument("out", type=Path, help="new receipt; existing files are never overwritten")
    a = p.parse_args()
    if a.out.resolve().is_relative_to(ORIGINAL):
        p.error("cannot write into the archived research directory")
    with a.out.open("x", encoding="utf-8") as file:
        import flint
        import scipy
        ctx.prec = 128
        report = dict(level=a.level, scope="basis only, conditional on exact prescribed mesh action",
                      implementation_sha256=digest(Path(__file__)), spec_sha256=digest(HERE / "SPEC.md"),
                      environment=dict(python=platform.python_version(), flint=flint.__version__,
                                       numpy=np.__version__, scipy=scipy.__version__))
        t0 = time.monotonic()
        try:
            check_mesh(int(a.level) if a.level == "1" else a.level, report)
            report["verdict"] = "CERTIFIED BASIS"
        except Refusal as e:
            report.update(verdict="REFUSED", reason=str(e))
        except Exception as e:
            report.update(verdict="IMPLEMENTATION STOP", reason=f"{type(e).__name__}: {e}")
            raise
        finally:
            report["seconds"] = time.monotonic() - t0
            json.dump(report, file, indent=2, allow_nan=False)
            file.write("\n")
    print(report["verdict"], report.get("reason", ""), flush=True)
    return int(report["verdict"] != "CERTIFIED BASIS")


if __name__ == "__main__":
    raise SystemExit(main())
