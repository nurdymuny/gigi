# Correction before the confirmation: peak weights, the identity map, and the peak-overlap rule

Bee Rosa Davis · 9 December 2026 · Written before the confirmation set was built or scored. No reserved candidate
list or answer has been read. Reserved rows' peak arrays **were** read and hashed by the duplicate audit: see
[What the duplicate audit accessed](#what-the-duplicate-audit-accessed). An earlier version of this note and the
commit messages of c7eabf1f and e667babc said that no reserved data had been read. That was too strong.

The confirmation registration ([`REGISTRATION-HOLDOUT-CONFIRMATION.md`](REGISTRATION-HOLDOUT-CONFIRMATION.md)) requires
the rebuilt pipeline to reproduce the development candidate lists (C1) and prepared peaks (C2) exactly before anything
reserved is opened. The first two attempts failed those gates. Investigating the failures found three discrepancies.
One of them affects every registered result I have reported on this branch. All three are fixed, the gates now pass,
and the affected result has been rerun and is reported beside the original.

## 1. Peak weights were proportional to I, not √I (affects H2, H1 and H3)

- **What was registered.** Each peak carries weight proportional to √I (the square root of its relative intensity),
  which is the convention of `fpnet.prep_peaks`.
- **What the code did.** The F3 trace header's field `intensity` is the relative intensity I itself: `build_bank.py`
  stores `pi = sqrt * sqrt`. `fr_casmi.query_peaks` read that field as if it were √I. So every registered run so
  far (H2, H1, H3) weighted peaks in proportion to I.
- **How it was found.** Gate C2 compared the rebuilt `prep_peaks` output with the F3 header: 3,941 of 3,951 spectra
  mismatched in intensity, and none in m/z.
- **The fix.** `query_peaks` now takes `sqrt_i = sqrt(intensity)`. C2 compares `sqrt_i**2` with the F3 field at
  float32.
- **What it does not touch.** The fragment model's labels (`class_explained`) use m/z only, so the fold models
  (`lf-models.json`) are unchanged.

## 2. Raw rows were selected by inchikey14, not through the identity map (C1: 17 mismatches)

- The frozen extractor selects raw rows by their own `inchikey14` and labels them with the official key from the
  identity-only split. My builder grouped rows by `inchikey14` directly.
- **The fix.** The builder now reads `split.parquet` (`inchikey14 → key`). The gate adds
  `identity_map_matches_cohort`.

## 3. The peak-overlap rule was missing (C1 and C2: 2 mismatches each)

- The frozen extractor (`build_rank_features.extract_and_audit`) excludes any selected row whose exact peaks (the
  sorted float64 digest of `casmi/peaks.py`) also occur under a different official identity. It also raises an error
  if a row's structure identity disagrees with its key.
- Without that rule:
  - two development queries kept spectra the frozen cohort had removed, so they gained candidates;
  - and one removed row shifted the spectrum numbering in two others.
- **The fix.** The builder applies the same rule and the same identity check.
- **The audit needs a hash of every row of `train.parquet`.** The frozen pipeline did the same. I cache those hashes
  once (`row-digests.npz`). Only one thing is ever used from the other rows: whether an exact peak list also occurs
  under another identity. What that means for the sealed sets is set out below.
- **On development it reproduces the frozen audit exactly:** 10,728 rows selected, 50 removed (frozen:
  `casmi/evidence/fold-holdout/peak-overlap-audit.json`).

## Gates now

| gate | first attempt | second | third (this commit) |
| --- | --- | --- | --- |
| identity map matches cohort | — | yes | **yes** |
| C1, candidate parity (1,280 queries) | 17 mismatched | 2 | **0** |
| C2, peak parity (3,951 spectra) | 3,941 mismatched | 2 | **0** |

The receipt is `confirm-gates.json`. The first two attempts' inputs and gate files are kept in
`~/casmi26-data/work-confirm/dev-first-attempt` and `dev-second-attempt`.

## What the duplicate audit accessed

The receipt is `research/geometric_ranker_20261208/confirm-audit-access.json`.

- **What was read.** Every row of `train.parquet`: 2,539,608 rows, columns `inchikey14`, `ms2_mzs` and
  `ms2_normalized_intensities`.
  - That includes **39,391 rows of test-role identities** and **18,034 rows of validation-role identities**.
  - The peak arrays of those rows were read and hashed.
- **What was kept.** A SHA-256 digest and the raw `inchikey14` per row: `row-digests.npz`, SHA-256 `0e9eea24…`.
  - No peak array was kept.
  - Nothing computed from reserved rows other than digests.
- **What was used.** Only the equality of a selected development row's digest with a row of a different official
  identity.
  - 50 development rows were removed this way.
  - For **2** of them, one of the other owners is a test-role identity: its exact peak list also occurs under a
    reserved test molecule.
  - The other owners are train-pool (27), unreserved (6) and unmapped (38) rows; a digest can have several.
- **What this means.**
  - Information from reserved rows entered the development inputs in exactly one way: 2 exclusions.
  - The frozen pipeline (`extract_and_audit`) made the same scan and the same exclusions. C1 reproduces its candidate
    lists exactly.
  - No reserved candidate list, truth or score has been computed or read.
- **A deviation from C4 as written.** The registration's C4 says that the builder reads reserved rows only after C1
  and C2 pass and the coefficients are committed. The hash scan ran during the development build, which came before
  both. I did not foresee that the frozen extractor's audit needs every row, and the registration did not provide for
  it. I record it here as a deviation. The holdout's own candidate lists, spectra and answers are still built only
  after the model and its pin are committed.
- **The holdout build will use the same rule.** It removes a test row whose exact peaks occur under another identity,
  including development, train-pool and validation identities, by digest equality only.

## H3 rerun with √I, beside the original

The same registered protocol and code, with only `query_peaks` corrected. The original receipt `lf-result.json` is
unchanged. The corrected one is `lf-result-sqrtI.json`.

| | original (weights ∝ I) | corrected (weights ∝ √I, as registered) |
| --- | ---: | ---: |
| M0, uniform weights | 0.401 | 0.369 |
| M5, likely-fragment weights | 0.487 | 0.470 |
| gain (one-sided 97.5% bound) | +0.086 (+0.073) | **+0.101 (+0.085)** |
| improved / worsened / tied | 371 / 98 / 811 | **409 / 134 / 737** |
| γ* by fold | 0.5, 0.5, 0.5, 0.5, 0.5 | 0.5, 1, 0.5, 1, 1 |
| size-matched M0 → M5 | 0.485 → 0.556 | 0.458 → 0.545 |

**H3 stays supported, and its gain grows.** Every fold improves under both weightings.

## Does the frozen γ = 0.5 still hold?

The confirmation registration freezes γ = 0.5 and describes it as "the value chosen on all five development folds".
Under √I that is no longer literally true: three folds chose γ = 1.

I keep the frozen value. Holding γ fixed for all folds, under √I, gives (descriptive, development only):

| γ | M5 | gain | 97.5% bound | improved / worsened |
| --- | ---: | ---: | ---: | --- |
| **0.5 (frozen)** | 0.471 | **+0.102** | **+0.087** | **401 / 104** |
| 1.0 | 0.472 | +0.103 | +0.086 | 413 / 156 |
| 2.0 | 0.440 | +0.071 | +0.052 | 386 / 231 |

γ = 0.5 and γ = 1 give the same gain within 0.001, and γ = 0.5 worsens fewer queries. **No amendment is made:** the
registered method, with γ = 0.5, goes to the confirmation unchanged.

## C3, development replay (reported, not a gate)

M0 and M5 with γ = 0.5 and the five H3 fold models, recomputed on development with the confirmation pipeline's own
spectra (every supported baseline row, instead of F2's common-spectra mask). Receipt: `confirm-dev-replay.json`.

| | M0 | M5 | gain (97.5% bound) | improved / worsened |
| --- | ---: | ---: | ---: | --- |
| all 1,280 queries | 0.476 | 0.604 | +0.128 (+0.111) | 508 / 123 |
| registered subset: at least one usable spectrum (1,198) | 0.509 | 0.645 | | |
| stricter subset: a usable spectrum **and** the truth among the candidates (1,189) | 0.512 | 0.650 | | |

The input change moves the development result up. That is a property of the inputs, not evidence about the
holdout. **H3 is supported on development only. The holdout is still closed.**

## Safeguards added before the holdout is opened

1. **Pins.** `confirm_h3.py pin model` records the SHA-256 of:
   - the refitted model;
   - the five code files;
   - the reservation list;
   - the row-digest cache;
   - the gate receipt.

   `pin inputs`, run after the build and before scoring, adds the holdout inputs and their audit. Both pins are
   committed. `build-holdout` and `score-holdout` refuse to run if any pinned hash has changed.
2. **Fresh directories.** `build-holdout` refuses to run if a holdout directory exists. `score-holdout` refuses if a
   score directory exists, so scores cannot be resumed or mixed.
3. **Both descriptive subsets.** The report gives MRR on the registered spectrum-only subset and, separately, on the
   stricter spectrum-and-truth subset.

## H2 and H1 rerun with √I (10 December), beside the originals

The same registered protocols and code, each run into a fresh directory. The original receipts are unchanged. The
corrected ones are `fr-casmi-result-sqrtI.json` and `tlb-casmi-result-sqrtI.json`.

| | original (∝ I) | corrected (∝ √I) |
| --- | --- | --- |
| **H2, Riemannian:** β = 0 → β* | 0.357 → 0.361, +0.005 (bound −0.002) | 0.346 → 0.344, −0.002 (bound −0.008) |
| H2, improved / worsened | 176 / 147 | 152 / 150 |
| **H1, exact structural:** α = 0 → α* | 0.401 → 0.390, −0.011 (bound −0.017) | 0.369 → 0.365, −0.004 (bound −0.009) |
| H1, improved / worsened | 85 / 169 | 77 / 141 |

**Both verdicts stand: neither H2 nor H1 is supported.**
- The reasons given in their result notes do not depend on the peak weighting:
  - summarised structure adds nothing;
  - structure built from every possible cut matches by chance.
- **A consistency check.** H1's structure-off score under √I is 0.3693, identical to H3's uniform-weight M0 (0.3693).
  That is as it must be: they are the same exact transport with structure switched off.
