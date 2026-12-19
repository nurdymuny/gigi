# GIGI Route B: isolated certified quadrature prototype

Prepared 2026-12-19 for Bee Rosa Davis. Repository **read-only**; no commits, branch changes, or edits. All code here is standalone. No new spectrum run. This is not a full V2w assembly certificate.

## Reproduce

Python 3.13.5 was used; install in a clean environment. SciPy and NumPy are needed only for the baseline and reporting; the certification arithmetic uses Python integers, Fraction, and SymPy exact root isolation.

```sh
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python quadrature.py --bits 64 96 128 --out results.json
python metric_probe.py
python -m unittest -v
```

- `quadrature.py`: 1D exact construction, dyadic intervals, 1536-point rule, exact audit of reconstructed binary64 values and interval audit of ideal rule.
- `metric_probe.py`: selected M1, M2 and I entries on four rational inscribed test cells; independent reference by Dirichlet integrals and rigorous geometric-series tail. Direct binary64 metric evaluator is batched; not byte-identical to the repository's loop. Also compares simplified binary64 kernel.
- `test_quadrature.py`, `test_metric.py`: regression and negative-control tests.
- `results.json`, `metric_results.json`, `tests.log`: execution receipts. JSON decimal displays are nearest-rounded; exact rational fields are authoritative for bounds. In metric results, the mass reference midpoint is the finite series, not the integral itself; its certified tail must be included. The exact bound on the ideal-rule error is given as a rational field.
- `HANDOFF.md`: detailed derivation, scope and integration gates.

No mesh files required for the prototype. `certified_rule(bits)` returns ideal barycentric-node and weight intervals, whose integer endpoints are in units of 2**(-bits). Weights are normalized to 1; divide by 6 for reference-cell Lebesgue integration. Do not cast to binary64 and call the result exact. Do not use interval midpoints as if they were the exact nodes. Each interval encloses a component of the exact ideal algebraic rule, and shared dependence can widen the enclosures but cannot invalidate them.
