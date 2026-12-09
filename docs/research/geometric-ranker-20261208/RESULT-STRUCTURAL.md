# Result: the exact structural arm (H1), scored as registered

Bee Rosa Davis · 8 December 2026 · Scored against [`REGISTRATION-STRUCTURAL.md`](REGISTRATION-STRUCTURAL.md), with
code at decbe29f. All 1,280 queries were scored on the Mac (two shards). Receipt:
`research/geometric_ranker_20261208/tlb-casmi-result.json`. The fresh reservation stayed sealed.

## Verdict

**H1 is not supported.** Adding each node's local structural profile **lowered** identification.

| | Masses only ($\alpha=0$) | With structure ($\alpha^\ast=0.25$) |
| --- | ---: | ---: |
| MRR@25, pooled outer folds (1,280 queries) | **0.4012** | 0.3902 |
| Paired difference | | −0.0110 |
| One-sided 97.5% bound | | −0.0165 |
| Correct molecule's rank: improved / worsened / tied | | 85 / 169 / 1,026 |

**The trend is monotone and clear in every fold.**

| Fold | α = 0 | 0.25 | 0.5 | 0.75 |
| --- | ---: | ---: | ---: | ---: |
| 0 | 0.405 | 0.391 | 0.340 | 0.220 |
| 1 | 0.449 | 0.434 | 0.402 | 0.243 |
| 2 | 0.380 | 0.375 | 0.334 | 0.208 |
| 3 | 0.393 | 0.383 | 0.340 | 0.199 |
| 4 | 0.379 | 0.369 | 0.332 | 0.206 |

$\alpha^\ast=0.25$, the smallest structural weight, was chosen on every fold. It still loses to masses alone.

**Size control.** On size-matched candidate sets, MRR is 0.4850 at $\alpha=0$ and 0.4800 at $\alpha^\ast$. The
size correlation is −0.13. **Degenerate cases** are as before: 340 queries outside the adduct scope and 14 without
the true molecule. No enumeration was refused.

## What the two arms now say together

| Representation | Masses only | With structure |
| --- | ---: | ---: |
| Riemannian (Fisher–Rao densities, no correspondence) | 0.357 | 0.361 (n.s.) |
| Exact transport (peak-to-fragment correspondence) | **0.401** | 0.390 (worse) |

1. **Correspondence helps.**
   - Matching each peak to a fragment by exact optimal transport (with a void, hydrogen shifts and the precursor
     node) beats comparing densities: 0.401 against 0.357.
   - This is the best purely geometric score so far, with nothing learned and no encoder. Chance is about 0.03.
2. **Structure, as represented in either arm, does not help.**
   - The structure is the candidate's bond-cut catalogue (at most two cuts), compared with the spectrum's
     neutral-loss graph.
   - Summarised as a loss density, it is neutral. Attached to each node as its profile, it hurts, more so as its
     weight grows.
   - This agrees with the earlier F3 result, where removing parent links nearly tied the full method.

## How to read the negative

These are statements about **this** representation of structure:
- RDKit cuts limited to two;
- a uniform weight per mass class;
- a 50-loss radical library;
- Hausdorff class distances.

Plausible reasons it misleads:
- **The candidate side contains every possible cut,** observed or not. A node's profile reflects the whole
  combinatorial catalogue rather than the few fragments that actually form.
- **The spectrum side's structure comes from a fixed loss library** that does not see each candidate's own losses.

Candidates whose catalogue shape resembles the spectrum's peak-gap shape by chance get rewarded. A representation
that weighs fragments by how likely they are to form (a fragmentation model), or uses only the explained subgraph,
would be a different hypothesis. It would need its own registration.

## What is established

- Distance alone, with exact peak-to-fragment transport, ranks the true molecule at MRR 0.40 (about 0.55 on the
  940 queries with a usable spectrum), with nothing learned.
- Structure, as bond-cut catalogues represented here, does not add to it. Two registered tests confirm this.
- The sealed holdout stays closed: neither structural hypothesis earned a confirmation run.
