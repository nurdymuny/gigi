# H1-hol passes: the descended field's holonomy is the Galois-conjugate representation

Bee Rosa Davis · 11 December 2026 · Scored against
[`poincare-floer-H1hol-prereg-2026-12-11.md`](poincare-floer-H1hol-prereg-2026-12-11.md) (ee045ad8). Code
`h1_holonomy.py`, committed before the run. Receipt: `h1_holonomy.json` (42 minutes).

## Result

For each of the 120 elements $\gamma\in2I$, I parallel-transported the descended $\beta$ field along a path from $x_0$
to $\gamma x_0$, which is a loop on the Poincaré sphere, and took the trace of the holonomy.

| Plain trace of $\gamma$ | Holonomy trace of $\beta$ (identity base point) | Galois prediction |
| ---: | ---: | ---: |
| 1.618 (order 10) | −0.618039 | −0.618 |
| −1.618 (order 5) | 0.618015 | 0.618 |
| 0.618 (order 5) | −1.618028 | −1.618 |
| −0.618 (order 10) | 1.618043 | 1.618 |
| 2, −2, 1, −1, 0 | 2.000000, −1.999999, 1.000233, −0.999534, 0.000122 | unchanged |

| Check | Identity base point | Random base point | Gate |
| --- | ---: | ---: | ---: |
| G1: max \|trace − Galois prediction\| over all 120 | 0.0023 | 0.0018 | ≤ 0.05 ✓ |
| max \|trace − plain (fundamental) prediction\| | 2.2379 | 2.2378 | (√5 ≈ 2.236 apart) |
| G2: path dependence (bent path) | 0.0025 | 0.0029 | ≤ 0.05 ✓ |

**Controls:**
- **Invariance:** $A(\gamma q)=A(q)$ to $5\times10^{-14}$.
- **α calibration:** the Maurer–Cartan field reproduces the plain traces to $2\times10^{-11}$ at both base points.
- **Empty field:** it gives the identity exactly.

## What it means

The field found by energy descent on 7 December has the holonomy of the Galois-conjugate representation $\mathbf
2'$ of $2I$. **That is the definition of $\beta$.** This is the fourth independent identification:

1. Chern–Simons value: $120\,\mathrm{CS}=-70.9999975$;
2. spectral flow: F3, $\alpha\to\beta=-4$;
3. spectrum, level by level: R2′;
4. holonomy (here).

The small deviations (about 0.002), and the equally small path dependence, are the field's residual curvature in
truncation (energy about 0.0076). They are three orders of magnitude below the $\sqrt5$ separation from $\alpha$.
