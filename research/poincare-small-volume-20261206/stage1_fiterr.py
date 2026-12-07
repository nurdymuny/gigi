"""Fit error of the window coefficients in stage1_plane.json, reported beside the convergence spread.
The window design is fixed by T: s in linspace(T, 4T, 25), columns s^{3/2}, s^{5/2}, after subtracting c2 sqrt(s).
sigma^2 = rms^2 n/(n-2); SE(c3) = sigma sqrt((X^T X)^{-1}_00); the error of V from the fit is
(1/2)|g0| sigma sqrt(v^T (X^T X)^{-1} v), v = (T, T^2/2). Writes stage1_fiterr.json."""
import json
import math
from pathlib import Path

import numpy as np
from scipy.special import gamma

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "stage1_plane.json").read_text())
conv = json.loads((HERE / "stage1_conv.json").read_text())
T = d["T"]
ss = np.linspace(T, 4 * T, 25)
X = np.column_stack([ss ** 1.5, ss ** 2.5])
Ci = np.linalg.inv(X.T @ X)
v = np.array([T, T * T / 2])
g0 = abs(1 / gamma(-0.5))
out = {}
for t in sorted({r["t"] for r in d["rows"]}):
    rows = [r for r in d["rows"] if r["t"] == t and r["rms"] is not None]
    sig = [r["rms"] * math.sqrt(25 / 23) for r in rows]
    se_c3T = max(s * math.sqrt(Ci[0, 0]) * T for s in sig)
    se_V = max(0.5 * g0 * s * math.sqrt(v @ Ci @ v) for s in sig)
    spread = max(x["spread"] for x in conv["summary"] if x["t"] == t)
    out[str(t)] = dict(c3_fit_error_times_T=se_c3T, V_fit_error=se_V, convergence_spread=spread,
                       quoted_uncertainty=max(spread, se_c3T))
    print(t, f"SE(c3)T={se_c3T:.2e}  V fit err={se_V:.2e}  spread={spread:.2e}  quoted={max(spread, se_c3T):.2e}")
(HERE / "stage1_fiterr.json").write_text(json.dumps(out, indent=1) + "\n")
