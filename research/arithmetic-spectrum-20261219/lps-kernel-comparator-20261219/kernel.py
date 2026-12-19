"""The full atom-removal test as a comparator.
Registration: docs/research/arithmetic-spectrum-20261219/07-kernel-comparator-registration.md (79a321cf), posted before
this computation, with Amendment 1 (7eab6045): the class-table check normalizes line endings. Reads the sequential study's frozen ledger and outcomes; computes no walks.

Rule X keeps P's localizing-failure and power-safe certificates, W's rank closure for singular H_s, and replaces W's
polynomial witness by the full test: g(x) = K_s(T + x) - 1 with K_s(y) = z(y)^T H_s^-1 z(y), certified safe exactly when
g > 0 on (0, inf), decided by Sturm's theorem in the block's character field with the study's own exact signs.

usage (repository root): python3.11 research/arithmetic-spectrum-20261219/lps-kernel-comparator-20261219/kernel.py
"""
import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.set_int_max_str_digits(0)   # the root-sign refinement converts long exact rationals through strings
SEQ = HERE.parent / "lps-sequential-certification-20261219"
sys.path.insert(0, str(SEQ))
from flint import fmpq_poly as P                 # noqa: E402
import sector_core as sec                        # noqa: E402
import sequential as SQ                          # noqa: E402

sec.OUT = HERE            # class_data writes its class table here, never into the sequential study's receipts
REGISTRATION = "79a321cf"
BUDGETS = (4, 6, 10, 14, 20, 28, 40)
T = 20
ZERO, ONE = SQ.ZERO, SQ.ONE
EARLY = SEQ / "receipts" / "EARLY.json"
OUTCOMES = SEQ / "receipts" / "OUTCOMES.json"
PINS = {"EARLY.json": "1760e5fcf5153d6695379011b527118895906be8baa34fbb097c0ba2778edb0c",
        "OUTCOMES.json": "84b44c85a4b84e7c9a00a29113e90e5ebc5a5cd36671aa353317cbad862d154b",
        "class-table-29.json": "266cf232b3a9bb5599ee4a5002e4df7da1a8c8c9c57981da6ac3c35f8c89728c"}
SCORED = ("H-0", "H-53", "H-107", "L-0", "L-161", "L-323")
T0 = time.time()


def log(m):
    print(f"[{time.time() - T0:7.1f}s] {m}", flush=True)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------ polynomials in x over the character field Q[t]/(f)
def trim(a):
    a = list(a)
    while a and not a[-1]:
        a.pop()
    return a


def deriv(a, f):
    return trim([(a[i] * i) % f for i in range(1, len(a))])


def rem(a, b, f):
    a, b = trim([v % f for v in a]), trim(b)
    ib = SQ.inv(b[-1], f)
    while a and len(a) >= len(b):
        c = (a[-1] * ib) % f
        sh = len(a) - len(b)
        for i, bi in enumerate(b):
            a[i + sh] = (a[i + sh] - c * bi) % f
        a = trim(a)
    return a


def variations(signs):
    s = [v for v in signs if v]
    return sum(u != v for u, v in zip(s, s[1:]))


def roots_in_open_halfline(g, f, rt):
    """Distinct real roots of g in (0, inf) by Sturm's theorem; requires g(0) != 0 at this embedding."""
    seq = [g, deriv(g, f)]
    while seq[-1]:
        r = rem(seq[-2], seq[-1], f)
        if not r:
            break
        seq.append([(-v) % f for v in r])
    at0 = [rt.sign(p[0]) if p else 0 for p in seq]
    atinf = [rt.sign(p[-1]) for p in seq if p]
    return variations(at0) - variations(atinf)


def kernel_g(mm, f):
    """(g, pivots) with g(x) = K_s(T + x) - 1, or (None, pivots) if H_s is singular."""
    k = len(mm) - 1
    s = k // 2
    H = [[mm[i + j] for j in range(s + 1)] for i in range(s + 1)]
    rank, piv = SQ.leading_rank(H, f)
    if rank < s + 1:
        return None, piv
    cols = [SQ.solve(H, [ONE if i == j else ZERO for i in range(s + 1)], f) for j in range(s + 1)]
    kappa = [ZERO] * (2 * s + 1)
    for i in range(s + 1):
        for j in range(s + 1):
            kappa[i + j] = (kappa[i + j] + cols[j][i]) % f
    g = list(sec.shift(kappa, Fraction(T), f))
    g[0] = (g[0] - ONE) % f
    return trim(g), piv


def kernel_safe(g, f, rt):
    if not g:
        return False                                  # K_s(T + x) = 1 identically: not > 1
    assert rt.sign(g[-1]) > 0, "K_s grows to +infinity"
    while g and not g[0]:
        g = g[1:]                                     # remove the factor x for a root at x = 0
    if rt.sign(g[0]) < 0:
        return False
    return roots_in_open_halfline(g, f, rt) == 0


def decide_x(mm, f, rt, witness):
    """Rule X at one budget: P's two certificates, W's rank closure, or the full test."""
    val = SQ.decide_base(SQ.base_proofs(mm, f), rt)
    if val:
        return dict(val)
    if witness["method"] == "rank":
        return SQ.decide_witness(witness, f, rt)
    g, piv = kernel_g(mm, f)
    assert g is not None and all(rt.sign(v) > 0 for v in piv)
    if kernel_safe(g, f, rt):
        return {"verdict": "safe", "kind": "kernel-safe", "degree": len(g) - 1}
    return None


def fixtures():
    f = P([0, 1])
    rt = sec.Root(f, 1, (0, 0))

    def moments(a):
        return [P([sum(v ** j for v in a)]) for j in range(3)]
    good, _ = kernel_g(moments([9, 9, 16, 16]), f)
    bad, _ = kernel_g(moments([9, 9, 16, 21]), f)
    return dict(certifies_9_9_16_16=kernel_safe(good, f, rt), refuses_9_9_16_21=not kernel_safe(bad, f, rt),
                g_9_9_16_16=[str(v) for v in good])


def main():
    out = dict(registration=REGISTRATION, inputs={}, fixtures={}, coverage={}, checks={}, earlier=[])
    for name, want in PINS.items():
        if name != "class-table-29.json":
            got = sha(SEQ / "receipts" / name)
            out["inputs"][name] = got
            assert got == want, f"{name}: pinned hash"
    fx = fixtures()
    out["fixtures"] = fx
    log(f"X4 fixtures: 9,9,16,16 certified {fx['certifies_9_9_16_16']}; 9,9,16,21 refused {fx['refuses_9_9_16_21']}")
    archived = SEQ / "receipts" / "class-table-29.json"
    assert sha(archived) == PINS["class-table-29.json"], "archived class table: pinned hash"
    data = sec.class_data(5, 29)
    regen = (HERE / "class-table-29.json").read_bytes()
    same = regen.replace(b"\r\n", b"\n") == archived.read_bytes().replace(b"\r\n", b"\n")      # Amendment 1
    out["inputs"]["class-table-29.json (regenerated)"] = hashlib.sha256(regen).hexdigest()
    out["inputs"]["class_table_identical_after_line_endings"] = same
    log(f"class table regenerated; identical to the archived one after line-ending normalization: {same}")
    assert same
    fields = {a["id"]: a for a in data[-1]}
    early = json.loads(EARLY.read_text())
    truth = {(r["name"], r["sector"]): bool(r["truth"]) for r in json.loads(OUTCOMES.read_text())["scored_rows"]}
    assert len(truth) == 96

    rows = []
    for case in early["cases"]:
        if case["name"] not in SCORED:
            continue
        frozen = {r["sector"]: r for r in case["rows"]}
        for fid, coeffs in case["moments"].items():
            a = fields[fid]
            if a["name"] == "trivial":
                continue
            f = a["f"]
            m = [SQ.pol(c) for c in coeffs]
            assert m[0] == P([a["d"]])
            for rt in a["roots"]:
                sector = f"{fid}.{rt.ordinal}"
                rec = {"name": case["name"], "sector": sector, "dimension": a["d"], "truth_fail": truth[(case["name"], sector)],
                       "P": None, "W": None, "X": None}
                for b in BUDGETS:
                    mm = m[: b // 2 + 1]
                    base = SQ.decide_base(SQ.base_proofs(mm, f), rt)
                    w = SQ.moment_witness(mm, f)
                    if rec["P"] is None and base:
                        rec["P"] = {"verdict": base["verdict"], "kind": base["kind"], "budget": b}
                    if rec["W"] is None:
                        val = base or SQ.decide_witness(w, f, rt)
                        if val:
                            rec["W"] = {"verdict": val["verdict"], "kind": val["kind"], "budget": b}
                    if rec["X"] is None:
                        val = decide_x(mm, f, rt, w)
                        if val:
                            rec["X"] = {"verdict": val["verdict"], "kind": val["kind"], "budget": b}
                fr = frozen[sector]
                rec["W_matches_frozen"] = all(
                    (rec[k] is None and fr[k] is None) or
                    (rec[k] is not None and fr[k] is not None and rec[k]["verdict"] == fr[k]["verdict"]
                     and rec[k]["kind"] == fr[k]["kind"] and rec[k]["budget"] == fr[k]["budget"]) for k in ("P", "W"))
                rows.append(rec)
        log(f"{case['name']}: {sum(1 for r in rows if r['name'] == case['name'])} sectors done")
    assert len(rows) == 96

    def correct(r, k):
        return r[k] is not None and (r[k]["verdict"] == "fail") == r["truth_fail"]
    for k in ("P", "W", "X"):
        out["coverage"][k] = [sum(1 for r in rows if r[k] is not None and r[k]["budget"] <= b and correct(r, k))
                              for b in BUDGETS]
    wrong = sum(1 for r in rows for k in ("X",) if r[k] is not None and not correct(r, k))
    dominance = all(r["W"] is None or (r["X"] is not None and r["X"]["budget"] <= r["W"]["budget"]
                                       and r["X"]["verdict"] == r["W"]["verdict"]) for r in rows)
    inputs_ok = all(r["W_matches_frozen"] for r in rows)
    out["checks"] = dict(X1_no_incorrect_call=wrong == 0, X2_dominance=dominance, X3_reproduces_frozen_P_and_W=inputs_ok,
                         X3_W_row_is_registered=out["coverage"]["W"] == [0, 0, 56, 83, 92, 96, 96],
                         X4_fixtures=fx["certifies_9_9_16_16"] and fx["refuses_9_9_16_21"])
    out["earlier"] = [dict(name=r["name"], sector=r["sector"], dimension=r["dimension"], W=r["W"]["budget"], X=r["X"]["budget"],
                           X_kind=r["X"]["kind"]) for r in rows if r["X"] and r["W"] and r["X"]["budget"] < r["W"]["budget"]]
    out["kinds_X"] = {k: sum(1 for r in rows if r["X"] and r["X"]["kind"] == k) for k in
                      ("localizing", "power-safe", "kernel-safe", "rank-closure")}
    out["rows"] = rows
    out["seconds"] = time.time() - T0
    (HERE / "KERNEL.json").write_text(json.dumps(out, indent=1) + "\n")
    log(f"budgets {list(BUDGETS)}")
    for k in ("P", "W", "X"):
        log(f"  {k} correct moment-only calls: {out['coverage'][k]}")
    log(f"X earliest calls by kind: {out['kinds_X']}")
    log(f"blocks X settles strictly earlier than W: {len(out['earlier'])}")
    for e in out["earlier"]:
        log(f"  {e['name']} {e['sector']} (dimension {e['dimension']}): W at {e['W']}, X at {e['X']} ({e['X_kind']})")
    for k, v in out["checks"].items():
        log(f"{k}: {v}")


if __name__ == "__main__":
    main()
