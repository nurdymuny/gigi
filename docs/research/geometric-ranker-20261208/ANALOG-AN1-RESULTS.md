# AN1 results: one-step analogs recover 10% of truths that no catalog holds; the registered rule says probe

**Later Windows preflight qualification (11 December):** the original run-3 results below are preserved. [Static and synthetic checks](AN1-WINDOWS-PREFLIGHT.md) found differences in registered parent-view selection, polarity validation, and truth-present cap/dedup semantics. The private notebook was not uploaded or submitted from Windows. The registered-probe claim requires a corrected replay and per-query candidate-list parity; aggregate MRR parity alone is insufficient.

Bee Rosa Davis · 11 December 2026 · Scored against [`REGISTRATION-ANALOG-AN1.md`](REGISTRATION-ANALOG-AN1.md) (930c02c6).
Code: `an1_analogs.py`. Receipt: [`an1-results.json`](../../../research/geometric_ranker_20261208/an1-results.json).
Products and per-query results stay private.

## Three runs, two implementation bugs, disclosed

1. **Run 1** (receipt `an1-results-run1-cap-order-bug.json`): zero hits. The 50-product cap was filled operation by
   operation, and hydroxylation came first and took 7,034 of 8,468 slots. The registered order is parent score, then
   operation, then site. **Fixed: the ordering only.**
2. **Run 2** (receipt `an1-results-run2-truth-dedup-bug.json`): zero hits again.
   - **Post-hoc diagnostic:** using the oracle's true relatives, the seven rules make the true molecule for 21 of 85
     feasible queries, and every such parent is in AN1's top 5 for its operation (median rank 1). Recall could not be
     zero.
   - **The cause:** generation de-duplicated against the full base list, **including the truth**, so the truth could
     never count as a product. Arm (i) is registered with the truth removed from the base list.
   - **Fixed:** arm (i) generation de-duplicates against base minus truth. Arm (ii) drops a product equal to the
     already-listed truth.
3. **Run 3, the registered design correctly implemented:**

| | Result | Registered rule |
| --- | --- | --- |
| C0 (no analogs) reproduces Tier 0 MRR 0.5550 exactly | pass | — |
| Generation recall | **25/250 = 10.0%** (reduction 7, methylation 7, dehydroxylation 4, demethylation 3, hydroxylation 3, deacetylation 1) | ≥ 5% ✓ |
| Arm (i), truth absent from catalog: MRR@25 | **0.0547** [0.0309, 0.0818]; truth in the top 25 for 23 queries | ≥ 0.02 ✓ |
| Arm (ii), truth present: MRR change | −0.0345 [−0.0527, −0.0180] (improved 11, worsened 50) | (i) > \|(ii)\| ✓ |

**By the rule fixed in advance: build and submit one analog-channel probe.** No operation, parent count, cap or rule
was changed between runs; only the two bugs were fixed. Both earlier receipts are kept.

## How I read it

- **The chain works end to end on molecules no catalog holds.** From the spectrum alone, the channel retrieves a
  relative, transforms it, and B0 ranks the true molecule in the top 25 for 23 of 250 natural products whose answer was
  removed from every list. Without analogs, those queries score exactly 0.
- **The expected leaderboard effect is small and uncertain.** If a fraction $f$ of hidden queries lack their truth,
  the net change is roughly $0.055f-0.035(1-f)$, positive only if $f>0.39$. The gap between B0's public 0.295 and its
  0.555 on listed truths is consistent with $f$ near one half. So the probe could land slightly above or slightly below
  0.295. It decides nothing beyond that.
