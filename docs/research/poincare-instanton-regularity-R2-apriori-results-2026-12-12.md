# REG-2 results: every room above 36 closes, at all three squashings

Bee Rosa Davis · 12 December 2026 · [registration](poincare-instanton-regularity-R2-apriori-prereg-2026-12-12.md) ·
script `research/poincare-floer-20261210/reg2_apriori.py` · receipt `reg2_apriori.json`

**Verdict: run 1 FAIL (a control I misstated); run 2, after Amendment 1, PASS.**

## What closes

The deformation operator in room j is invertible wherever (g_j − X)² > Y, where g_j is the free gap and X, Y bound the
connection term and its rate along the instanton. Squaring the free operator gives g_j² ≥ min(1, 1/t)·j(j+2) − βj.

| t | β | X = sup ‖V(M)‖ | Y = sup ‖V(Ṁ)‖ | analytic bound closes |
| --- | --- | --- | --- | --- |
| 0.4 | 10.53 | 4.82 | 2.60 | every j ≥ 12 |
| 1 (paper, exact gap) | — | 4 | 2 | every j ≥ 6 |
| 3 | 7.59 | 3.46 | 1.31 | every j ≥ 24 |

Both thresholds are below 36, so the analytic bound alone covers every room above 36; no computed gap was needed in
between. With REG-1's rooms up to 36, the instanton is numerically regular in every room at t = 0.4, 1 and 3.

## Controls

- E_i² = −1 and the E_i anticommute: exact (0).
- The squared decomposition reproduces (K^free)² to 2e-16 relative.
- Λ_t ≥ min(1, 1/t)·j(j+2) for j ≤ 40 (slack ≥ −2e-13).
- ‖V(M)‖ is the same in every room to 4e-15.
- Round free gap = j for 2 ≤ j ≤ 40 to 3e-13.

## The failure

Run 1 failed the last control as I registered it ("exactly j for every j ≤ 40"): the round gap at j = 1 is √3. The
statement was mine and wrong; Paper B repeated it ("exactly j in sector j") in a place where only j ≥ 6 is used. Both
are corrected. Sector 1 has no 2I-invariant modes, and √3 > 1, so no conclusion changes.

## Scope

Floating point and not certified: the constants are computed along a numerically integrated instanton. Other
squashings and global uniqueness are not covered.
