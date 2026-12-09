# Result: likely-fragment weighting (H3), scored as registered

Bee Rosa Davis · 8 December 2026 · Scored against
[`REGISTRATION-LIKELY-FRAGMENTS.md`](REGISTRATION-LIKELY-FRAGMENTS.md) (006ed678), with code at 47fa6505 and models
at b98f2f04. Receipts: `research/geometric_ranker_20261208/lf-result.json`, `lf-models.json`, `g0l-gates.json`. The
fresh reservation stayed sealed.

## Verdict

**H3 is supported.** Weighting each candidate fragment by its estimated probability of appearing improves exact
transport ranking over uniform weights. Nothing else changed.

| | M0, uniform | M5, likely-fragment weights |
| --- | ---: | ---: |
| MRR@25, pooled outer folds (1,280 queries) | 0.4012 | **0.4874** |
| Paired difference | | **+0.0863** |
| One-sided 97.5% bound (10,000 bootstraps) | | **+0.0727** |
| Correct molecule's rank: improved / worsened / tied | | **371 / 98 / 811** |

**By fold.** $\gamma^\ast=0.5$ was chosen on every fold's inner training queries.

| Fold | M0 | M5 | Gain |
| --- | ---: | ---: | ---: |
| 0 | 0.405 | 0.491 | +0.086 |
| 1 | 0.449 | 0.497 | +0.048 |
| 2 | 0.380 | 0.467 | +0.086 |
| 3 | 0.393 | 0.492 | +0.099 |
| 4 | 0.379 | 0.490 | +0.112 |

**Checks.**
- **Size control.** On size-matched candidate sets MRR rises from 0.485 to 0.556, so the gain is not size-driven.
- **Consistency.** M0 reproduces the H1 baseline exactly (0.4012). That is the same exact transport, recomputed by
  this code.
- **The model.** On each fold's external queries' true molecules, the fragment-appearance model scores AUC
  0.81–0.84. It was fitted only on that fold's training molecules, with the disjointness asserted.
- **Degenerate cases.** 340 queries had no usable spectrum, and 14 lack the true molecule. Both score 0 for every
  method. No enumeration was refused.

## What it means

**Structure enters usefully through formation, not through catalogue shape.**
- Two earlier tests encoded structure as the shape of every possible bond cut. Neither helped: one was neutral, the
  other hurt.
- This test keeps the same exact peak-to-fragment transport. It changes only how much each fragment counts, using a
  small declared chemistry model of which bonds break (bond type, the atoms at the cut, fragment size and
  composition).
- That lifts identification by 0.086 MRR on held-out queries, with no encoder and no learned term outside the
  fragment weights. Scaled to the 940 queries that have a usable spectrum, M5 reaches about 0.66.

## What it does not establish

- **This is development evidence.** The cohort has been examined repeatedly. Confirmation requires the sealed
  reservation, opened once, on the frozen method (code 47fa6505, models refitted on all development identities by
  the same declared procedure, $\gamma$ fixed at 0.5). That needs its own decision and registration.
- **The 340 out-of-scope queries** (adducts other than `[M+H]+` and `[M-H]-`) are not addressed.
- **No comparison with the residual architecture's 0.85.** That ran on a different subset, with a frozen neural
  encoder at its centre. This result is a geometry-first ranker standing on its own.
