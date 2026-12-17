"""Replay of sweep step 0 (the 3x3 midpoint doublet on V2w: stageD_level2.py, receipt stageD_level2w.json at 7ed69539)
with the verified sign test.

Step 0 decided every count with stageD_square1_supplement.count_detail. That test's rounding allowance is not a bound as
written:
- it omits the rounding of Q * mu in the residual;
- it scales the rounding of K @ Q by a column sum of |Q| where a 2-norm bound of |K||Q| is needed;
- it takes ||Q^T Q - I|| from a floating product without that product's rounding.

This replay changes only the sign test. Every count, including the parity-sector counts, goes through
routeB_newchart.verified_inertia, the test of the replacement-chart certificate. It uses the same reduced matrices and the
same error budget eA, eB, eC, plus the rounding of forming A - sigma B. The reduced mass of every pencil is checked
positive definite with the same test. Nothing else in stageD_level2 changes, and the original receipt is not touched.
usage: python3.11 stageD_level2w_verified.py OUT.json
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_newchart as NC                # noqa: E402
import stageD_level2 as SD2                 # noqa: E402

MASS = {}


def mass_check(Bm, eB):
    key = hashlib.sha256(np.ascontiguousarray(Bm).tobytes()).hexdigest()
    if key not in MASS:
        r = NC.verified_inertia(Bm, eB * (1 + 1e-10))
        MASS[key] = dict(dim=int(len(Bm)), positive_definite=bool(r["certified"] and r["neg"] == 0),
                         margin=r.get("margin"))
    return MASS[key]


def count_verified(P, sigma):
    """Verified count of pencil eigenvalues below sigma on the slice: #neg(K) - g, K certified nonsingular, B > 0."""
    A, Bm, Cr, g = P["A"], P["Bm"], P["Cr"], P["gm"]
    mass = mass_check(Bm, P["eB"])
    S = A - sigma * Bm
    K = np.block([[S, Cr.T], [Cr, np.zeros((g, g))]]) if g else S
    form = NC.UR * NC.nb(np.abs(S) + 2 * abs(sigma) * np.abs(Bm))              # rounding of A - sigma B
    epsK = (P["eA"] + abs(sigma) * P["eB"] + (2 * P["eC"] if g else 0.0) + form) * (1 + 1e-10)
    r = NC.verified_inertia(K, epsK)
    return dict(sigma=float(sigma), count=int(r["neg"]) - g, certified=bool(r["certified"] and mass["positive_definite"]),
                min_abs_eig=r.get("min_abs", float("nan")), radius=r.get("radius", float("nan")),
                margin=r.get("margin", float("nan")), terms=dict(epsK=epsK))


SD2.SUP.count_detail = count_verified
SD2.count_any = count_verified

if __name__ == "__main__":
    out = sys.argv[1]
    SD2.main(out, "2w")
    R = json.load(open(out))
    old = json.load(open(HERE / "stageD_level2w.json"))
    R["replay"] = dict(of="stageD_level2w.json (sweep step 0, 7ed69539)", sign_test="routeB_newchart.verified_inertia",
                       mass_checks=list(MASS.values()), same_lines=bool(R["lines"] == old["lines"]),
                       old=dict(enclosures=old["enclosures"], centre_error=old["centre_error"], split=old["split"],
                                parities_lower=old["parities"]["lower"], angle_bound=old["angle"]["bound"]))
    json.dump(R, open(out, "w"), indent=1, default=float)
    print(f"replay: lines identical to step 0: {R['replay']['same_lines']}; masses positive definite: "
          f"{all(m['positive_definite'] for m in MASS.values())} ({len(MASS)} pencils)", flush=True)
    for e_new, e_old in zip(R["enclosures"], old["enclosures"]):
        print(f"line {e_new['rho']!r}: eta {e_new['eta']!r} (step 0: {e_old['eta']!r})", flush=True)
    print(f"centre error {R['centre_error']!r} (step 0: {old['centre_error']!r}); split {R['split']!r} (step 0: {old['split']!r}); "
          f"lower line {R['parities']['lower']} (step 0: {old['parities']['lower']}); angle bound {R['angle']['bound']!r} "
          f"(step 0: {old['angle']['bound']!r}); identification {R['identification']}", flush=True)
