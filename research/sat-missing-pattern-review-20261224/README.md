# Receipts: missing-pattern review (24 December 2026)

Exact-arithmetic receipts for
[`docs/research/sat-hessian-rewrites/missing-pattern-review-2026-12-24.md`](../../docs/research/sat-hessian-rewrites/missing-pattern-review-2026-12-24.md).
That note reviews "One peak is enough" ([`peak-and-width.md`](../../docs/research/sat-hessian-rewrites/peak-and-width.md)) and the
component-size note ([`component-size.md`](../../docs/research/sat-hessian-rewrites/component-size.md)).
Proof work and exact arithmetic only: no experiments, solver runs or spectra.

| file | contents |
|---|---|
| `rebuild_component_bounds.py` | Outward-rounded interval rebuild (mpmath, 60 digits; exact rationals where possible) of every numerical inequality in both notes. It also computes the two-point counterexample to the survival bound $(1-q)^k$, the first moment of fully supported solutions, and the comparison between the component-size floor and the threshold-limited fragility ceiling. It shares no code with `component_bounds.py`. |
| `rebuild_component_bounds.log` | Its printed output. |

Run: `python3.11 -I rebuild_component_bounds.py > rebuild_component_bounds.log`.
`SHA256SUMS` covers the files above.
