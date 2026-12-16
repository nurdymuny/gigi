"""S_C R2 amendment 5: tests T1-T8 on the scored R2 code, and mutants M1-M10 (each must make at least one test fail).
Registration: docs/research/helike-sc-R2-interval-lehmann-registration-2026-11-26.md, amendment 5 (with its correction).
usage (repo root): R2_CACHE=research/sc-r2-20261215/cache python3.11 research/sc-r2-20261215/tests_r2.py
"""
import hashlib
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, "scripts")
from flint import arb

import helike_sc_r1 as r1

HERE = Path(__file__).resolve().parent
SRC = Path("scripts/helike_sc_r2_lehmann.py").read_text()
TMP = Path(tempfile.mkdtemp(prefix="r2mut_"))
CACHE = os.environ["R2_CACHE"]
log = lambda s: print(s, flush=True)
EPS = 2.0 ** -53
G = 0.002
RUN = json.load(open(HERE / "r2_g0.002.json"))
RUN4 = json.load(open(HERE / "r2_g0.004.json"))
# M8: the 6-decimal constants of 26 November, as passed on the 28 November command line (the provisional receipt
# predates amendment 3 and does not record them)
PROV = dict(vj="-0.000939", beta_u="0.046285", beta_v="0.003756")
STEP1 = "0.385:23"

MUTANTS = {
    "M1": [("    shift = lmax * (2 * delta + delta * delta) + e2 / (1 - eta)",
            "    shift = 0 * (lmax * (2 * delta + delta * delta) + e2 / (1 - eta))")],
    "M2": [("    return arb_mat([[arb(float(m[i, j]), float(r[i, j])) for j in range(n)] for i in range(n)])",
            "    return arb_mat([[arb(float(m[i, j])) for j in range(n)] for i in range(n)])")],
    "M3": [("            u1 = d1.abs_upper(); u2 = d2.abs_upper()\n            E1 += u1 * u1; E2 += u2 * u2\n"
            "    eta = E1.sqrt(); e2 = E2.sqrt()\n"
            "    if not (math.isfinite(float(eta.upper())) and math.isfinite(float(e2.upper()))):\n"
            "        raise ArithmeticError(\"congruence bounds are not finite\")\n",
            "            E1 += d1 * d1; E2 += d2 * d2\n    eta = E1.sqrt(); e2 = E2.sqrt()\n")],
    "M4": [("            rho = lows[N]  ", "            rho = lows[N + 1]  ")],
    "M4p": [("            rho = lows[N]  ", "            rho = next(x for x in lows if x > lows[N] + 1e-9)  ")],
    "M5": [("    if arb(f) > lo:\n        f = math.nextafter(f, -math.inf)\n    return f", "    return f")],
    "M6": [("    Bcomp = min(Uinfo", "    Bcomp = max(Uinfo")],
    "M7": [("        tau = arb(a.frozen_rho_C) - M.V0  ", "        tau = arb(rho_C) + 0 * M.V0  ")],
    "M9": [("        A2m = EE[0] + s * (ED[0] + ED[0].T) + s * s * CD2C[0]", "        A2m = EE[0] + s * (ED[0] + ED[0].T)")],
    "M10": [("        tu = arb(float(t)) + shift ", "        tu = arb(float(t)) ")],
}
MAIN_LEVEL = {"M4", "M4p", "M6", "M7", "M9"}


def variant(name):
    text = SRC
    for old, new in MUTANTS.get(name, []):
        assert text.count(old) == 1, (name, old[:60], text.count(old))
        text = text.replace(old, new)
    p = TMP / f"r2_{name}.py"
    p.write_text(text)
    spec = importlib.util.spec_from_file_location(f"r2_{name}", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m, p


# ------------------------------------------------------------------ the base spectrum, independently from the caches
def cache_levels(w2, L, beta, c, ecut):
    key = hashlib.sha256(repr((w2, L, beta, c, ecut, 128)).encode()).hexdigest()[:16]
    spec = [(l, arb(e)) for l, e in json.loads(open(os.path.join(CACHE, f"r2_radial_spectrum_{key}.json")).read())]
    return spec


def base_of(run):
    import dryrun_helike_sc_lehmann_homotopy as dr
    cu, cv = run["completeness"]["soft"], run["completeness"]["stiff"]
    su = cache_levels(run["w2s"], dr.LU, run["beta_u"], run["vj"], cu["ecut"])
    sv = cache_levels(run["w2t"], dr.LV, run["beta_v"], 0, cv["ecut"])
    Eu = [E for l, E in su for _ in range(2 * l + 1)]            # every level, with multiplicity 2l + 1
    Ev = [E for l, E in sv for _ in range(2 * l + 1)]
    B = min(cu["ecut"] + min(float(E.lower()) for E in Ev), min(float(E.lower()) for E in Eu) + cv["ecut"])
    prods = sorted((eu + ev for eu in Eu for ev in Ev), key=lambda x: float(x.lower()))
    return prods, B, Eu, Ev


# ------------------------------------------------------------------ the tests
def T1(M, shift_mid=0.0, extra_rad=0.0, label="T1"):
    """Exact base eigenfunctions as trial states (s = 0): A0 = I, A1 = diag E, A2 = diag E^2."""
    prods, B, _, _ = base_of(RUN)
    N = 23
    gap = float(prods[N].lower()) - float(prods[N - 1].upper())
    while gap < 1e-2 and N > 5:
        N -= 1
        gap = float(prods[N].lower()) - float(prods[N - 1].upper())
    E = prods[:N]
    rho = M.down(prods[N]) if hasattr(M, "down") else float(prods[N].lower())
    Em = np.array([float(e.mid()) for e in E]) + shift_mid
    Er = np.array([float(e.rad()) + abs(float(e.mid())) * 2 * EPS for e in E]) + extra_rad
    A0 = (np.eye(N), np.zeros((N, N)))
    A1 = (np.diag(Em), np.diag(Er))
    A2 = (np.diag(Em * Em), np.diag(2 * np.abs(Em) * Er + Er * Er + 8 * EPS * Em * Em + 20 * extra_rad))
    try:
        lo, dg = M.verified_lehmann(A0, A1, A2, rho)
    except Exception as e:
        return False, f"{label}: raised {type(e).__name__}: {e}"
    ok = all(math.isfinite(lo[k]) and lo[k] <= float(E[k].upper()) for k in range(N))
    sharp = max(float(E[k].upper()) - lo[k] for k in range(N)) if all(math.isfinite(x) for x in lo) else float("inf")
    if label == "T1":
        ok = ok and sharp <= 1e-8
    worst = max((lo[k] - float(E[k].upper()) for k in range(N) if math.isfinite(lo[k])), default=float("nan"))
    return ok, (f"{label}: N {N} (gap {gap:.3f}), rho {rho!r}; every bound finite and <= its level: {ok}; "
                f"largest (bound - level) {worst:.2e}; largest (level - bound) {sharp:.2e}")


def T3(M):
    return T1(M, shift_mid=1e-6, extra_rad=2e-6, label="T3")


def T4(M):
    out = []
    for x in (arb(1) / 3, -arb(1) / 3, arb.pi(), -arb.pi(), arb("1e-300")):
        f = M.down(x)
        lo = x.lower()
        nxt = math.nextafter(f, math.inf)
        out.append(bool(arb(f) <= lo) and not bool(arb(nxt) <= lo))
    return all(out), f"T4: down() is the largest double <= the lower end on +-1/3, +-pi, 1e-300: {out}"


def T2(run_s, run_s4=None):
    msgs, ok = [], True
    for run, label in ((run_s, "0.002"), (run_s4, "0.004")):
        if run is None:
            continue
        prods, B, _, _ = base_of(run)
        N = run["steps"][0]["N"]
        rho = run["steps"][0]["rho"]
        ind = prods[N]
        good = bool(arb(rho) <= ind.lower()) and float(ind.upper()) < B
        ok = ok and good
        msgs.append(f"{label}: first rho {rho!r} <= independent lambda_{N + 1} lower end {float(ind.lower())!r} "
                    f"(complete below {B:.6f}): {good}")
    return ok, "T2: " + "; ".join(msgs)


def T5(run):
    _, B, Eu, Ev = base_of(run)
    Bs = run["completeness"]["B"]
    eq = abs(Bs - B) <= 1e-12
    # the criterion flags a missing level: drop the lowest soft level, so the first unused level is E_u,min itself
    rho = run["steps"][0]["rho"]
    B_missing = min(float(Eu[0].lower()) + min(float(E.lower()) for E in Ev), 10.0)
    flags = not (rho <= B_missing)
    return eq and flags, f"T5: B in the run {Bs!r} against independent {B!r}: equal {eq}; a missing low level is flagged: {flags}"


def T6(run):
    T = json.load(open(HERE.parent / "temple-20261125" / "cone_temple_c31aab8e.json"))
    hi = max(c["decision"]["rho_c"][1] for c in T["results"]["controls"] if abs(c["g2"] - G) < 1e-12)
    ind = arb(repr(hi)) - r1.Model(G).V0
    got = arb(run["frozen"]["tau"])
    rec = arb(repr(run["rho_C"]))
    ok = bool(got.overlaps(ind)) and abs(float((got - ind).mid())) < 1e-12 and not got.overlaps(rec)
    return ok, f"T6: run tau {got.str(15)} against independent {ind.str(15)}: equal {ok} (recomputed {rec.str(10)})"


def T7(consts):
    txt = (HERE / "const_check.log").read_text()
    def bound(g, name):
        m = re.search(rf"g2 = {g}: {name} (?:>=|<=) \[([-0-9.e]+) \+/- ([0-9.e-]+)\]", txt)
        return arb(m.group(1), float(m.group(2)))
    vj, bu, bv = arb(consts["vj"]), arb(consts["beta_u"]), arb(consts["beta_v"])
    ok = bool(vj <= bound(G, "v_J").lower()) and bool(bu >= bound(G, "beta_u").upper()) and bool(bv >= bound(G, "beta_v").upper())
    return ok, f"T7: constants vJ {consts['vj']}, beta_u {consts['beta_u']}, beta_v {consts['beta_v']} on the safe side of the R1.3 bounds: {ok}"


def floating_step1():
    """Step 1 by the floating route: floating moment matrices and floating Lehmann, the same trial states and rho."""
    import dryrun_helike_sc_lehmann_homotopy as dr
    import estimate_helike_sc_gbase as gb
    import vscf_helike_sc_lehmann as vs
    S, _ = variant("scored")
    a = RUN
    M = r1.Model(G)
    fa, fb = (float(x) for x in a["fold"].split(","))
    w2s, w2t = a["w2s"], a["w2t"]
    vs.FOLD = (fa, fb)
    gb.curvature = lambda m, L, rng, n=0: (float(a["vj"]), float(a["vj"]), float(a["beta_u"]))
    _Block = dr.Block

    class FaceBlock(_Block):
        def __init__(self, w2r, L, beta, shift, ecut, K=dr.K_RAD):
            w2r = w2s if L == dr.LU else w2t
            super().__init__(w2r, L, float(a["beta_u"]) if L == dr.LU else float(a["beta_v"]), shift, ecut, K)
    dr.Block = FaceBlock
    V = vs.VSCF(G, dict(gb.CONTROLS)[G], lambda s: None)
    Pu = np.flatnonzero(V.Eu < 10.0); Pv = np.arange(len(V.vi))
    s, N = 0.385, 23
    rho = a["steps"][0]["rho"]
    C = V.trial(s, N)[:, Pu][:, :, Pv]
    C = C / np.sqrt(np.einsum("nij,nij->n", C, C))[:, None, None]
    D = S.exact_D(M, w2s, w2t); D2 = D * D
    Um = {k: (V.U[k][np.ix_(Pu, Pu)], np.zeros((len(Pu), len(Pu)))) for k in V.U}
    Vm = {k: (V.V[k][np.ix_(Pv, Pv)], np.zeros((len(Pv), len(Pv)))) for k in V.V}
    gD, gD2 = S.groups_mr(D, Vm), S.groups_mr(D2, Vm)
    Esum = V.Eu[Pu][:, None] + V.Ev[Pv][None, :]
    DC = S.apply_mr(gD, Um, C)[0]; D2C = S.apply_mr(gD2, Um, C)[0]
    EC = Esum[None] * C
    g = lambda A, B: np.einsum("nij,mij->nm", A, B)
    A0 = g(C, C); A1 = g(C, EC) + s * g(C, DC)
    A2 = g(EC, EC) + s * (g(EC, DC) + g(EC, DC).T) + s * s * g(C, D2C)
    import scipy.linalg as sla
    K = A1 - rho * A0; B = A2 - 2 * rho * A1 + rho * rho * A0
    tau = np.sort(sla.eigh((K + K.T) / 2, (B + B.T) / 2, eigvals_only=True))
    lo = [rho + 1 / t if t < 0 else -math.inf for t in tau][::-1]
    return lo


def T8(run_lower, weyl, fl):
    ok = True; worst_up = -math.inf; worst_dn = 0.0
    for k in range(11):
        up = run_lower[k] - fl[k]
        dn = fl[k] - run_lower[k]
        worst_up = max(worst_up, up); worst_dn = max(worst_dn, dn)
        ok = ok and up <= 1e-9 and dn <= 10 * weyl + 1e-6
    return ok, f"T8: interval minus floating, k <= 11: largest {worst_up:.2e} (must be <= 1e-9); floating minus interval up to {worst_dn:.2e} (must be <= {10 * weyl + 1e-6:.2e})"


def main_run(name):
    """Step 1 of the g2 = 0.002 run with a mutated driver (cached enclosures; the scored arguments)."""
    _, p = variant(name)
    out = TMP / f"{name}.json"
    env = dict(os.environ, PYTHONPATH=os.path.abspath("scripts") + os.pathsep + os.environ.get("PYTHONPATH", ""))
    cmd = [sys.executable, "-s", "-B", str(p), "--g2", "0.002", "--fold", RUN["fold"], "--vj", RUN["vj"], "--beta-u",
           RUN["beta_u"], "--beta-v", RUN["beta_v"], "--steps", STEP1, "--soft-cut", "10", "--frozen-rho-C",
           "-87.73782566196785", "--out", str(out)]
    return subprocess.Popen(cmd, env=env, stdout=open(TMP / f"{name}.log", "w"), stderr=subprocess.STDOUT), out


if __name__ == "__main__":
    log(f"mutant copies in {TMP}")
    procs = {n: main_run(n) for n in sorted(MAIN_LEVEL)}           # the main-level mutants run while the rest is tested
    S, _ = variant("scored")
    results = {}
    log("== the scored code")
    fl = floating_step1()
    st1 = RUN["steps"][0]
    for name, fn in (("T1", lambda: T1(S)), ("T2", lambda: T2(RUN, RUN4)), ("T3", lambda: T3(S)), ("T4", lambda: T4(S)),
                     ("T5", lambda: T5(RUN)), ("T6", lambda: T6(RUN)), ("T7", lambda: T7(RUN)),
                     ("T8", lambda: T8(st1["lower"], st1["weyl_shift"], fl))):
        ok, msg = fn()
        results[name] = ok
        log(("PASS " if ok else "FAIL ") + msg)
    log("== the mutants (each must fail at least one test)")
    caught = {}
    for name, tests in (("M1", ("T3",)), ("M2", ("T3",)), ("M3", ("T1",)), ("M5", ("T4",)), ("M10", ("T3",))):
        Mm, _ = variant(name)
        fails = []
        for t in ("T1", "T3", "T4"):
            ok, msg = {"T1": T1, "T3": T3, "T4": T4}[t](Mm)
            if not ok:
                fails.append(t)
            log(f"  {name} {('pass' if ok else 'FAIL')} {msg}")
        caught[name] = fails
    ok, msg = T7(PROV)
    caught["M8"] = [] if ok else ["T7"]
    log(f"  M8 {('pass' if ok else 'FAIL')} {msg}")
    for name, (p, out) in procs.items():
        p.wait()
        if not out.exists():
            tail = (TMP / f"{name}.log").read_text()[-400:]
            refused = "not positive definite" in tail or "ArithmeticError" in tail or "LinAlgError" in tail
            caught[name] = ["aborted by the code's own checks"] if refused else []
            log(f"  {name}: the mutant run produced no receipt ({'killed: the code refused' if refused else 'crash of unknown kind'}): "
                + tail.strip().splitlines()[-1][:200])
            continue
        R = json.load(open(out))
        fails = []
        for t, fn in (("T2", lambda: T2(R)), ("T5", lambda: T5(R)), ("T6", lambda: T6(R)),
                      ("T8", lambda: T8(R["steps"][0]["lower"], R["steps"][0]["weyl_shift"], fl))):
            ok, msg = fn()
            if not ok:
                fails.append(t)
            log(f"  {name} {('pass' if ok else 'FAIL')} {msg}")
        caught[name] = fails
    # amendment 5, second correction: M4 is declared equivalent; it counts as equivalent only if its first rho is exactly
    # the scored one (then no test can tell it apart)
    equivalent = []
    if (TMP / "M4.json").exists() and not caught.get("M4"):
        r4 = json.load(open(TMP / "M4.json"))
        if r4["steps"][0]["rho"] == RUN["steps"][0]["rho"]:
            equivalent.append("M4")
            log(f"  M4: equivalent, as declared before the run (first rho {r4['steps'][0]['rho']!r} = the scored one)")
    log("== summary")
    log(f"tests on the scored code: {sum(results.values())} of {len(results)} pass: {results}")
    log(f"mutants caught: {sum(1 for v in caught.values() if v)} of {len(caught) - len(equivalent)} non-equivalent "
        f"(equivalent, declared before the run: {equivalent}): {caught}")
    verdict = all(results.values()) and all(v for k, v in caught.items() if k not in equivalent)
    log(f"verdict: {'the battery passes: S_C stands as reported' if verdict else 'the battery FAILS: S_C returns to UNRESOLVED'}")
