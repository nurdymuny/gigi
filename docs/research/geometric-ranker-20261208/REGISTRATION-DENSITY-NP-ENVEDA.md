# Registration: the density test for NP-likeness on unseen natural products

Bee Rosa Davis · 10 December 2026 · **Registered before any NP-likeness value is computed on these lists.** Descriptive
only: nothing is fitted, tuned or submitted.

## Why

[Buoyancy D0](BUOYANCY-D0-RESULTS.md) found that on the 1,280 development queries, RDKit NP-likeness separates truth
from decoys the "wrong" way (mean within-query AUC 0.407), and that adding it to B0 does not help. Conjecture B1 of the
[needle note](needle-in-the-haystack-2026-12-10.md) (§1.3) was specifically about natural-product haystacks, where the
needle should be *more* natural-product-like than the hay. Development is not that population. The 250 Enveda lists of
[Tier 0](TIER0-NP-PROXY-RESULTS.md) are.

## What is computed

- **Lists:** the Tier 0 candidate lists (`np_lists.json`, SHA-256 `d6bbb34c…`, the deployed rule on
  `casmi26-v2-pool`), unchanged. The truth is listed in all 250.
- **The descriptor:** RDKit `NP_Score` (`scoreMolWConfidence(...).nplikeness`), on each candidate's pool SMILES, as
  in Buoyancy D0.
  - The model file must match Buoyancy D0's pinned SHA-256 `34db5b02…`. It does, checked before this registration.
  - The local `npscorer.py` hash (`fad19fda…`) differs from Buoyancy D0's (`ff44e9bd…`). As a control, 200 development
    candidates must give the same values as Buoyancy D0's private descriptors, if they are available on this machine.
    If not, the difference is recorded as an unverified version difference.
- **Per query:** the within-list AUC of NP-likeness, truth against every other candidate, with ties at half credit.
  Lists with fewer than 2 candidates are excluded and reported.
- **The summary:** the mean AUC over queries, with a paired query bootstrap 95% interval (10,000 resamples, seed
  20261210). Also reported:
  - the fraction of queries where the truth is above the list median;
  - the same AUC for B0's Tier 0 score, as a reference for what a useful signal looks like.

## Reading (fixed now)

- **B1 survives (needle floats):** the interval's lower bound is above 0.5. It earns a registered ranking test after 14
  December, never before.
- **B1 dies:** the interval's upper bound is at or below 0.5.
- **Otherwise inconclusive.** Either way, nothing changes for the deadline.

The Enveda examples are in the catalog through source 3. NP-likeness is a structure descriptor, and does not use source
membership. These are training labels, not the hidden test.
