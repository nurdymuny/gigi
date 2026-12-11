# Registration AN1: a minimal analog channel, from retrieved relatives to ranked products

Bee Rosa Davis · 11 December 2026 · **Registered before any product is generated or scored.** Follows
[R1, relative retrieval](RELATIVE-RETRIEVAL-R1-RESULTS.md) (passed: predicted logits put a relative in the top 25 for
63/250 queries, 63/85 feasible), [E2-i](LATTICE-E2i-RESULTS.md), and [Tier A](TIER-A-A3-RESULTS.md) (catalog expansion
closed).

## Question

R1 showed the spectrum can find the parent. **Can a one-step transformation of the retrieved parents produce the true
molecule, and can B0 rank it?** This is the last link before an analog channel could matter for molecules no catalog
holds.

## Fixed design

- **Queries:** the 250 Enveda NP queries (Tier 0), with the Windows encoder export (`np_encoder.npz`, `7043bd60…`; the
  same outputs that reproduced `np_b0` exactly).
- **Library:** pool `src == 1` minus the whole `np` fold (R1's rule).
- **Transformations:** one step only. Seven operations, each with fixed reaction SMARTS (RDKit, applied at every
  matching site, products sanitised and then standardised with the pool's `chem.standardize_smiles`):

  | Operation | Formula change | SMARTS (parent → product) |
  | --- | --- | --- |
  | hydroxylation | +O | `[CX4;!H0:1]>>[C:1]O`; `[c;H1:1]>>[c:1]O` |
  | dehydroxylation | −O | `[#6:1][OX2H1]>>[#6:1]` |
  | methylation | +CH₂ | `[OX2H1:1]>>[O:1]C`; `[NX3;H1,H2;!$(NC=O):1]>>[N:1]C` |
  | demethylation | −CH₂ | `[#6:2][OX2:1][CH3]>>[#6:2][O:1]`; `[NX3:1][CH3]>>[N:1]` |
  | reduction | +H₂ | `[C:1]=[C:2]>>[C:1][C:2]`; `[#6:1]=[O:2]>>[#6:1][O:2]` |
  | acetylation | +C₂H₂O | `[OX2H1:1]>>[O:1]C(C)=O` |
  | deacetylation | −C₂H₂O | `[O:1]C(=O)[CH3]>>[O:1]` |

- **Parents.** For each query and each operation with mass change $\Delta$, the library molecules within 10 ppm of
  $m-\Delta$ (measured neutral masses, R1's adduct handling) are ranked by R1's predicted-logit score $f_\ell\cdot z_q$,
  and the **top 5 per operation** are kept. Only that operation is applied to them. A product's mass must lie within
  10 ppm of a measured neutral mass.
- **Products.** De-duplicated by the pool's `score_key`. A product whose identity is already in the query's base list
  is dropped. **At most 50 per query**, taken in order of parent score, then operation, then site.
- **Ranking.** B0 unchanged: five-head ensemble on the eight evidence features. The products are featurised with the
  pool's own code (Tier A control C1) and added to the query's base candidate list; B0 ranks the union.

## Arms and measurements

- **(i) Truth removed, simulating a molecule in no catalog.** The truth's identity is deleted from the base list. The
  library already excludes it. Measured:
  - **generation recall:** the fraction of the 250 queries whose truth identity is among the products;
  - **MRR@25** of B0 on (base list minus truth) ∪ products. The baseline without analogs is 0 by construction.
- **(ii) Truth present (dilution).** MRR@25 of B0 on (base list ∪ products) against the base list alone (0.5550, Tier 0).
- **The query-level bootstrap** (10,000 resamples, seed 20261210) gives intervals for (i) and for (ii)'s difference.

## Decision rule for one Kaggle probe (fixed now)

**Build and submit one analog-channel notebook if and only if all of these hold:**
1. generation recall ≥ 5% (at least 13 of 250 queries);
2. MRR in arm (i) ≥ 0.02;
3. MRR in arm (i) is greater than the dilution cost in arm (ii), $|\Delta_{ii}|$.

Rule 3 means that if half the hidden queries lacked their truth and half did not, the channel would be net positive. Otherwise there is no probe, and B0
stands as final. **No parameter (operations, top-5, cap 50) is changed after seeing results.**

## What it is not

- **One step only.** E2-i's two-step relatives are out of reach by design.
- **A product equal to the truth requires the exact site and stereochemistry-free structure.** Recall measures
  exactly that.
- **The Enveda molecules are a proxy for the hidden set's novel natural products,** not a sample of them.
- **Private data stays private.** Products and per-query results are not committed.
