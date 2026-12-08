# Result: the Riemannian arm (H2), scored as registered

Bee Rosa Davis · 8 December 2026 · Scored against [`REGISTRATION-RIEMANNIAN.md`](REGISTRATION-RIEMANNIAN.md),
code at c46b60d9.

**Receipts** (`research/geometric_ranker_20261208/`):
- `fr-casmi-result.json`: the report;
- `fr-casmi-merge-manifest.json`: provenance of all 1,280 query files;
- `g0r7-parity.json`: the parity gate.

The fresh reservation stayed sealed.

## Verdict

**H2 is not supported.** Adding the loss structure to the Fisher–Rao distance did not reliably improve
identification over masses alone.

| | Structure off ($\beta=0$) | Structure on ($\beta^\ast=0.1$) |
| --- | ---: | ---: |
| MRR@25, pooled outer folds (1,280 queries) | 0.3569 | 0.3615 |
| Paired difference | | +0.0046 |
| One-sided 97.5% bound (10,000 bootstraps) | | −0.0018 |
| Correct molecule's rank: improved / worsened / tied | | 176 / 147 / 957 |

**The gate.** It needs the bound above 0 *and* more improved than worsened queries. The second holds and the first
does not, so H2 fails as registered.

**By fold.**
- $\beta^\ast=0.1$, the smallest structure weight on the grid, was chosen on every fold's inner training queries.
- Four of the five outer folds moved up: +0.011, +0.007, −0.008, +0.005 and +0.008.

The direction is mildly positive. The size is too small to separate from noise at this sample.

## Size bias

- **Correlation.** The within-query Spearman correlation between the mass distance and catalogue size has median
  $-0.22$ over 923 queries. Larger catalogues tend to sit closer, which is the declared risk of uniform fragment
  weights.
- **Size-matched candidates** (within 10% of the correct one's catalogue size): MRR is 0.4521 with structure off
  and 0.4600 with it on. The small gain survives there, so it is not size-driven. Neither is it significant.

## Degenerate cases, as registered

- **340 queries had no usable spectrum** in the F3 common set, which covers only `[M+H]+` and `[M-H]-`. Every one
  scores 0 for both methods.
- **14 queries lack the true molecule** and score 0.
- **52,549 candidates (32%) have no parent→child cut edge.** For them the loss term is set to its maximum, $\pi$.
- **No enumeration was refused.**

## Reproducibility across machines

The Mac and Windows shards ran the same commit. On the 275 queries both scored:
- the distances agree to $1.8\times10^{-15}$;
- the candidate sizes, edge counts and missing-value patterns are identical;
- the true molecule's reciprocal rank is identical in all 1,128 (query, $\beta$) cases.

The byte-exact merge helper refused the merge because of last-bit rounding differences. Those differences break
exact ties among identical candidates differently on each platform. The merge used the planned split instead: even
queries from the Mac, odd from Windows. This is recorded in the merge manifest.

## Context (not part of the registered test)

These are post-hoc, descriptive figures.
- **Chance.** Random ranking over about 130 candidates gives MRR@25 near 0.03. Distance alone, with no learned
  component, gives 0.357. On the 940 queries that have a spectrum, that is about 0.49.
- **The earlier residual pipeline.** It scored about 0.85 on a different subset (768 queries) with a frozen neural
  encoder at its centre. The two are not comparable as a test of geometry. The gap is what the encoder supplies.

## What this does and does not say

**It says:**
- A pure Fisher–Rao distance between mass densities identifies the correct molecule far above chance, with nothing
  learned.
- Adding the bond-cut loss density, as defined here, does not reliably improve it.

**It does not say anything about:**
- **The other arm.** Structure kept as structure, in the fused Gromov–Wasserstein arm, where peak-to-fragment
  correspondence and cut chaining are preserved. This arm summarises both away.
- **Energy-resolved representations.**
- **The 340 queries outside the adduct scope.**

**The obvious next questions:**
- Run the first arm, where the structure is not summarised away.
- Recover the 340 out-of-scope queries.
- Decide whether to open the sealed holdout. Not warranted for H2, which failed.
