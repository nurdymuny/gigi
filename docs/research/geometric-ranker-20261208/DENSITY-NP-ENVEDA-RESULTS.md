# Density test results: on natural-product haystacks, the needle floats

Bee Rosa Davis · 10 December 2026 · Scored against
[`REGISTRATION-DENSITY-NP-ENVEDA.md`](REGISTRATION-DENSITY-NP-ENVEDA.md) (69eba448). The import fix (glue only) was
committed before the run. Receipt: [`density-np-enveda.json`](../../../research/geometric_ranker_20261208/density-np-enveda.json).

**Reading, by the registered rule: B1 survives. The needle floats.**

## Result

| Population | Mean within-list AUC of NP-likeness, truth against decoys | Truth above the list median |
| --- | ---: | ---: |
| Development, 1,280 queries ([Buoyancy D0](BUOYANCY-D0-RESULTS.md)) | 0.407 | — |
| **Enveda natural products, 250 queries** | **0.660** [0.626, 0.693] | **74.8%** |
| (reference: B0's score on the same Enveda lists) | 0.927 | — |

- **Coverage:** all 250 lists were scored (21,050 unique candidate PIDs across 22,523 list entries); none was too short.
- **The interval** is a paired query bootstrap (10,000 resamples, seed 20261210). Its lower bound, 0.626, is well above
  0.5.

## How I read it

- **The same liquid sinks the needle in one barn and floats it in the other.** On development, the true molecules are
  *less* natural-product-like than their decoys. On natural-product haystacks, they are *more* so, in three lists out of
  four. This is the population dependence Conjecture B1 predicted (§1.3 of the needle note). It explains why
  development alone cannot settle the natural-product hypothesis. Whether it explains Buoyancy D0's lack of
  incremental ranking gain remains untested.
- **It is a much weaker signal than B0** (0.66 against 0.93), and it may overlap with what B0 already knows. Whether it
  *adds* to B0 on natural products is a separate question. It needs its own registered test, on data where the
  coefficient is not chosen on the same molecules it is scored on.
- **The registration was explicit:** a surviving B1 earns a ranking test after 14 December, never before. I keep that.
  Tuning a weight on these 250 molecules would turn the only natural-product proxy into a development set.

## Limits

- **Version, updated 10 December.** The original run recorded different `npscorer.py` hashes and could not perform
  the Windows descriptor replay. The follow-up verified that the difference is exclusively CRLF versus LF; the
  model hashes match. Both source encodings reproduced 200 cached Windows descriptors and confidence values with
  zero error. This resolves source parity, not a replay of the Mac runtime. See the
  [audit and receipt](FOLLOWUP-HYPOTHESIS-CHECKS.md#1-the-scorer-difference-is-line-endings). The original run receipt is unchanged.
- **What the descriptor may be separating.** The Enveda truths are curated natural products, and many decoys are
  synthetic-looking training structures. The descriptor may partly separate "natural against synthetic" rather than
  "right natural product against wrong one". For a hidden set rich in natural products, that may be exactly the useful
  distinction, but this test does not show it.
- **The Enveda molecules stand in for the hidden set.** They are not a sample of it.
