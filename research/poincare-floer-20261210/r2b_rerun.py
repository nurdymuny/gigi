"""R2' (docs/research/poincare-floer-R2b-rerun-prereg-2026-12-11.md, registered after R2's first run and before this
code): the same computation as r2_beta.py with the corrected C-alpha formula and R2a at J_K = 50, window |lambda| <= 12.5,
matched level by level. Writes r2b_rerun.json."""
import json
import time
from collections import Counter

import numpy as np
import sympy as sp

import f2_spectral_flow as F2
import r2_beta as R

WINDOW = 12.5


def levels(vals, tol=5e-3):
    """Group sorted values into levels (clusters within tol): [(centre, count)]."""
    out = []
    for v in np.sort(vals):
        if out and abs(v - out[-1][0]) <= tol:
            c, n = out[-1]
            out[-1] = ((c * n + v) / (n + 1), n + 1)
        else:
            out.append((float(v), 1))
    return out


def main():
    t0 = time.time()
    m = F2.molien(R.KMAX + 4)
    nk = R.multiplicities(R.KMAX)
    controls = dict(
        C_theta=all(nk["theta"][k] == 3 * m[k] for k in range(601)),
        C_alpha_corrected=all(nk["alpha"][k] == (m[k - 2] if k >= 2 else 0) + (m[k] if k >= 1 else 0) + m[k + 2]
                              for k in range(601)),
        C_0=nk["beta"][0] == 0)
    e = {r: R.eta(nk[r]) for r in ("theta", "alpha", "beta")}
    controls["C_eta"] = (e["theta"] == sp.Rational(-361, 60)) and (e["alpha"] == sp.Rational(-23, 20))
    rho_beta = sp.nsimplify(e["beta"] - e["theta"])
    r2b = sp.nsimplify((rho_beta - sp.Rational(97, 15)) / 16).is_integer
    pred = R.predicted_low(nk["beta"], bound=WINDOW)
    pl = levels(pred, 1e-9)
    r2a = {}
    for JK in (50, 44, 36):
        ev = R.f3_beta_spectrum(JK)
        num = ev[np.abs(ev) <= WINDOW]
        nl = levels(num)
        rows, ok = [], len(nl) == len(pl)
        for (pc, pn), (nc, nn) in zip(pl, nl):
            good = abs(pc - nc) <= 1e-3 and pn == nn
            ok &= good
            rows.append(dict(predicted=round(pc, 6), predicted_mult=pn, numerical=round(nc, 6), numerical_mult=nn, match=good))
        r2a[str(JK)] = dict(levels_predicted=len(pl), levels_numerical=len(nl), rows=rows, pass_=ok,
                            max_value_dev=max(abs(pc - nc) for (pc, _), (nc, _) in zip(pl, nl)) if nl else None)
        print(JK, ok, flush=True)
    out = dict(controls=controls, eta={r: str(v) for r, v in e.items()}, rho_beta=str(rho_beta), R2b=bool(r2b),
               R2a=r2a, window=WINDOW, seconds=time.time() - t0)
    out["R2prime"] = "pass" if all(controls.values()) and r2b and r2a["50"]["pass_"] else "fail"
    (R.HERE / "r2b_rerun.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: (v if k != "R2a" else {j: {kk: vv for kk, vv in d.items() if kk != "rows"} for j, d in v.items()})
                      for k, v in out.items()}, indent=1))


if __name__ == "__main__":
    main()
