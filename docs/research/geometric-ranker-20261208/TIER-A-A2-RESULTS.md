# Tier A, A2: on unseen natural products the extra candidates cost three points

Bee Rosa Davis · 11 December 2026 · Amendment 3 (dilution part of A2; descriptive, no gate). The scorer
`tier_a_eval.py` (a2) was committed before the Windows encoder export was read. Receipt:
[`tier-a-a2-dilution.json`](../../../research/geometric_ranker_20261208/tier-a-a2-dilution.json).

## Inputs and control

- **Encoder export:** the frozen encoder outputs for the 250 Enveda queries, exported on Windows (`np_encoder.npz`,
  SHA-256 `7043bd60…`, RTX 5070, bf16 autocast, no glue changes).
- **C5:** the base arm reproduced all 250 Tier 0 lists exactly and the Tier 0 five-head scores in order for all 250,
  with a maximum absolute score difference of 7.1×10⁻¹⁵. The export is therefore the same encoder output that produced
  `np_b0`.

## Result

| 250 Enveda natural products (all five heads held out) | MRR@25 |
| --- | ---: |
| Base lists | 0.5550 |
| Tier A lists | 0.5241 |
| **Difference** | **−0.0309** [−0.0477, −0.0160] |

The expansion improved 11 queries and worsened 52.

## How I read it

- **Every truth here was already listed,** so this is pure dilution, like A1. It is about three times A1's cost (−0.011
  on development). On natural-product haystacks, the new candidates are better distractors.
- **The new sources are mostly PubChemLite** (373,592 of 432,299 new structures). Only 1,898 are new from LOTUS. The
  expansion adds many exposome and literature compounds and few new natural products. That may explain both the
  larger dilution here and a limited coverage gain on natural-product queries.
- **For the probe (A3):** to beat 0.295, the added coverage on the hidden set must win back more than this dilution.
  A2 makes a loss on the leaderboard plausible. It does not change the registered decision. A1 passed, so the one
  probe is made, and it becomes a final selection only if it scores above 0.295.
