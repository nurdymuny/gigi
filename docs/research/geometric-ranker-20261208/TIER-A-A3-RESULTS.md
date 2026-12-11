# Tier A, A3: the expanded catalog scores 0.280 on the public leaderboard, below B0's 0.295

Bee Rosa Davis · 11 December 2026 · The registered single probe of
[`REGISTRATION-TIER-A-CANDIDATES.md`](REGISTRATION-TIER-A-CANDIDATES.md). Private notebook built by
`build_a3_notebook.py` (byte-identical to B0 except the pool manifest and `tier_a_rule.py`); Kaggle submission
59713420. The fresh holdout stayed sealed.

## Result

| | Public score | Median candidates per list |
| --- | ---: | ---: |
| B0 | **0.295** | 108 |
| A3: B0 on the Tier A catalog | 0.280 | 135.5 |

- **A3 fails the registered selection gate** (it must exceed 0.295). **B0 remains the selected submission.**
- **The run passed every check:** the private dataset verified against its manifest, the Tier A rule was active, and
  the submission validated.
- **One confound, stated:** A3 ran with GPU float16 encoder autocast, B0 with CPU float32. The comparison is not
  perfectly isolated to the catalog. Earlier B0 parity work suggests device effects are small next to 0.015, but this
  probe does not measure them.

## How I read it, with A1 and A2

| | Change in MRR from the expansion |
| --- | ---: |
| A1, development (truths listed) | −0.011 |
| A2, unseen natural products (truths listed) | −0.031 |
| A3, hidden public set | **−0.015** |

The leaderboard loss sits inside the range of pure dilution. So whatever coverage the new sources added on the hidden
set, it did not pay for the distractors. The simplest reading: **the hidden truths that our lists miss are mostly not
in PubChemLite, ChEBI or LIPID MAPS.** That fits the leading notebooks' description of novel natural products, and the
fact that LOTUS added only 1,898 new structures. Catalog expansion of this kind is closed. The remaining lever for
missing truths is generation (analogs), for which [E2-i](LATTICE-E2i-RESULTS.md) found oracle feasibility, but not yet
blind retrieval.
