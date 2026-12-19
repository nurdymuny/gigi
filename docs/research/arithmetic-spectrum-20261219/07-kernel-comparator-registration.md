# The full atom-removal test as a comparator (registration)

Bee Rosa Davis · 19 December 2026 · *Which Walks Are Enough?* (version 1:
[10.5281/zenodo.25430518](https://doi.org/10.5281/zenodo.25430518)) · Registered before computing.

## Why

Version 1 states the full atom-removal test and proves that it dominates my polynomial witness W.
- **The test.** For positive definite H_s, put 𝒦_s(y) = z(y)ᵀH_s⁻¹z(y). If y is a squared eigenvalue of the block, then
  𝒦_s(y) ≤ 1, so 𝒦_s(T + x) > 1 for every x > 0 certifies the block safe.
- **The dominance.** By Cauchy–Schwarz, 𝒦_s(y) ≥ p(y)²/(cᵀH_sc). So every block W certifies at a budget, the full test
  certifies at the same degree.

Version 1 does not say how much more the full test settles on the held-out graph. This run measures that, on exactly
the same inputs.

## Inputs (frozen, read only)

All of these are in `../lps-sequential-certification-20261219/`.
- **Moments:** `receipts/EARLY.json`, the ledger frozen at `3c142e0b` (SHA-256 `1760e5fcf5153d66…`). It holds every
  sector's exact moments through word length 40.
- **Truth:** `receipts/OUTCOMES.json` (`84b44c85a4b84e7c…`).
- **Fields and roots:** `sector_core.class_data(5, 29)`, re-run with its output redirected into this folder. The class
  table it writes must reproduce the archived `class-table-29.json` byte for byte (`266cf232b3a9bb55…`).
- **Unchanged from the sequential study:** the same 96 nontrivial blocks (six graphs times 16), the same threshold
  T = 20, and the same ladder 4, 6, 10, 14, 20, 28, 40. Every sector settled by length 28 there, so length 40 is enough.

## Rule X

At each budget b, put k = ⌊b/2⌋ and s = ⌊k/2⌋. Rule X keeps P's two certificates unchanged:
1. the localizing failure of Theorem 3.1(i), with r = ⌊(k − 1)/2⌋;
2. the power-safe certificate of Theorem 3.1(ii).

It then adds one of two tests:
3. **Rank closure**, exactly as in W, when H_s is singular.
4. **The full test** otherwise.
   - Compute H_s⁻¹ exactly in the block's character field, and from it
     𝒦_s(y) = Σ_{i,j}(H_s⁻¹)_{ij} y^{i+j} and g(x) = 𝒦_s(T + x) − 1.
   - Certify the block safe exactly when g(x) > 0 for every x > 0. That holds when g(0) ≥ 0, and Sturm's theorem finds
     no root of g in (0, ∞). If g(0) = 0, the factor x is removed first.
   - Signs come from the existing interval refinement at the selected real root. A sign that cannot be resolved leaves
     the block unresolved.

As for P and W, the earliest valid call is kept. There is no full-polynomial fallback: this is a moment-only comparison.

## Checks (scored)

| Item | Requirement |
| --- | --- |
| X1, soundness | no incorrect call against `OUTCOMES.json`, at any budget |
| X2, dominance | at every budget, every block W has settled is also settled by X. Dominance is proved, so a violation is an implementation defect, not a finding |
| X3, the inputs | recomputing W from the same moments with the existing functions reproduces every sector's frozen W verdict and budget, and hence the coverage row 0, 0, 56, 83, 92, 96, 96 |
| X4, the fixtures | the full test certifies the planted fixture 9, 9, 16, 16 at s = 1, and it must not certify 9, 9, 16, 21 |

**Reported, not scored:**
- X's moment-only coverage at each budget;
- the number of blocks X settles strictly earlier than W, with their earliest budgets.

## What each outcome means

- **X1 to X4 pass.** X's coverage row can be reported in a later version as an exploratory comparator. Whether and how
  to add it is my call.
- **X1 or X2 fails.** There is an implementation defect. Nothing is reported until it is found.
- **X settles no block earlier than W.** That is reported as it stands: on these blocks the witness of version 1 is
  already as strong as the full test.

## Scope and honesty

The outcomes of these 96 blocks are already known. So this comparison is not held out in the way the sequential study
was, and any report of it must say so. It uses no new walks and no new graphs. It does not change the registered P
and W results, the frozen ledger, or version 1.

## Outputs

`kernel.py`, its receipt `KERNEL.json` and log `kernel.log`, then `RESULTS.md`, with `SHA256SUMS`.

## Amendment 1 (19 December 2026, before the comparison was computed)

The first run stopped at the class-table check. The regenerated table differs from the archived one only in its line
endings: the archive was written on Windows (CRLF) and the regeneration on macOS (LF). After CRLF is converted to LF the
two files are byte-identical, and their parsed JSON is identical. The check is amended to read: byte-identical after
line-ending normalization, with the archived file still matching its pinned SHA-256. Nothing else changes. When this
was written only the fixtures (X4) had run, and they passed; no comparison, coverage or check X1 to X3 had been
computed.
