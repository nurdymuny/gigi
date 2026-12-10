# Nested ensemble calibration: corrected evaluation, no reliable fusion lift

Bee Rosa Davis · 10 December 2026

I corrected the evaluation to calibrate the same five-head score ensemble that
is evaluated, with separate model-training, calibration and evaluation roles.
The geometry cache arrived from the Mac, passed every binding check, and was
included in the run. The result is a small positive MRR difference whose
descriptive interval includes zero. This does not establish a fusion advantage.

The remaining holdout stayed sealed. I reused the existing frozen-encoder
features and the existing geometry distances. Only the small B0 ranking heads
and scalar temperatures were fitted. No new notebook was submitted or deployed.

## Result

All 1,280 opened development queries remain in the ranking denominator.

| Method | MRR@25 |
|---|---:|
| Five-head neural ensemble, N | 0.855306 |
| Geometry, with N fallback when unavailable | 0.641814 |
| Registered-weight G+N fusion | 0.856660 |

Fusion minus N is **+0.001355**. The descriptive, paired, fixed-prediction 95%
bootstrap interval is **[-0.003069, +0.005917]**. Fusion improves 33 queries,
worsens 50, and ties on 1,197. Reciprocal-rank gains and losses have different
sizes, so a positive mean alongside more worsened queries is not a contradiction.

The bootstrap resamples queries conditional on the fitted predictions. It does
not include model-refitting uncertainty or the dependence between swapped
calibration/evaluation halves. It is not an untouched confirmation interval.
These molecules have already been used throughout development.

The registered weight was fixed before this run at
`0.186 / (0.186 + 0.295) = 0.3866943867`. The M5 public submission completed with
**0.186**, down 0.109 from B0's **0.295**. That public result is recorded in
[its receipt](../../../research/geometric_ranker_20261208/m5-kaggle-v2-score.json).
The existing weight rule uses those two public scores; it remains a heuristic,
not a proven way to estimate the best fusion weight. I did not choose a new
weight after looking at these development results.

## Calibration did not uniformly improve

Lower negative log-likelihood is better. These means are over queries whose
answer is present; the geometry row also requires available geometry.

| Channel | Eligible queries | Mean NLL at T=1 | Mean NLL after calibration |
|---|---:|---:|---:|
| Neural ensemble | 1,266 | 0.677817 | 0.678505 |
| Geometry | 1,189 | 4.237798 | 1.914824 |

Neural temperature scaling slightly worsens evaluation NLL. Geometry scaling
improves it substantially. Fusion's mean NLL is **0.841572** over the 1,266
eligible queries, worse than the calibrated neural ensemble's **0.678505**.
The tiny MRR increase is therefore not evidence of better probability estimates.

All 20 temperature fits converged without hitting the bounded-search limits.
N temperatures range from 0.860477 to 1.218875; G temperatures from 0.016893 to
0.024151. I did not revert to T=1 based on evaluation labels. It remains a fixed
comparison, not a retrospectively selected method.

## What changed mathematically

The [registration](REGISTRATION-GN-NESTED.md) was committed as `f858f798` before
fitting. The implementation and removal controls were committed as `fc424fea`
before the empirical run.

Let B_k be one of the original five held-out blocks, containing 256 queries.
Its complement contains 1,024 queries. I split B_k into two 128-query halves by
a fixed identity hash, independently of labels. In one evaluation the first
half is scored and the second calibrates; in the other their roles swap.

This produces ten outer evaluation folds. For each, the calibration half is
inside the outer training side, but excluded from every fitted head. The models
train on the other 1,024 queries. Across the ten folds every query is evaluated
once. A query may be used to calibrate a different evaluation fold, as explicitly
registered; that does not put its label into its own evaluation's calibration.

Inside each 1,024-query model-training pool I form five further blocks. Each
head trains on four, giving 819 or 820 declared training queries per head.
Training-only penalty selection uses the original B0 procedure. The trainer
receives a cropped dataset containing only that model-training pool, so it does
not receive calibration or evaluation labels. There are 25 final heads in total,
plus their internal penalty trials.

For each candidate, the deployed scoring equation is preserved:

```text
s_N(k, q, c) = mean_j [beta(k,j) * baseline(q,c)
                       + base8(q,c) @ (coefficients(k,j) / scale(k,j))]
```

The code calls the unchanged `baseline_head.score_ensemble` from the B0 package.
It averages scores from all five heads; it does not substitute one held-out head
and does not average probabilities. Exactly that averaged score is passed to
both calibration and evaluation.

For each half, temperature minimizes the candidate-set negative log-likelihood
on its separate calibration queries only. Evaluation labels enter afterward,
when ranks and losses are computed. The stored geometry model for B_k was
trained outside all of B_k, so its existing distances are valid inputs for both
halves without a geometry refit.

This evaluates the actual **ensemble procedure**, with smaller independent
training pools. It does not honestly evaluate the old five frozen numerical
heads on development molecules that four of those heads had already seen.
Nor does it prove how calibration transfers to a future full-data refit. No
production temperature file has been replaced with these fold temperatures.

## Data and provenance

The model inputs are the hash-pinned development `base8.npz`, `layout.npz` and
`groups.json`: 1,280 queries and 165,444 candidate rows. No raw parquet, new
encoder cache, or holdout measurement loader is part of this runner.

The private Drive archive supplied from the Mac is
`casmi-dev-geometry-scores-2026-12-10.zip`, SHA-256:

```text
188c26cb44b733d32273c65f2b95e34cdb0d9db280765b82d881333d29f2e416
```

It contains the C3 replay distances from `confirm_h3.py replay`, revision
`e667babc`. The checked local `lf-models.json`, producer source, groups, and five
fold files match the manifest. Every per-query file hash, candidate-list hash,
length, query index, fold and model index matches. The loader reads column 1
only for G. There are **1,195 queries with G**, with zero binding mismatches.

These checks authenticate the supplied cached artifacts and their declared
producer/model binding; I did not independently recompute geometry from raw
spectra. The receipt makes that limit explicit. No Drive sharing settings were
changed, and the private score archive is not checked into this repository.

## Tests and independent audit

Eight new nested-calibration tests pass, alongside the eleven fusion tests.
Six executed source mutations are caught by assertion, with no execution-error
substitutes for a failure:

1. Permit training/calibration/evaluation overlap.
2. Accept the wrong development-cache checksum.
3. Use only the first head instead of the five-head mean.
4. Fit temperature using evaluation labels.
5. Expose the full external-label dataset to the trainer.
6. Ignore the per-query geometry model index.

The ensemble fixture deliberately makes the first head prefer the opposite
candidate from the five-head mean. The calibration fixture changes evaluation
labels and verifies the calibration inputs and result stay unchanged.

The post-fit verifier checks all 25 heads' exact training subsets, tuning roles,
selected penalties, and prediction identities. It computes ensemble scores by
an independent dense matrix expression: maximum difference from the portable
CSR scorer is **2.84e-14**. It independently reconstructs all **3,840** query-level
N, G and fusion reciprocal ranks, calibration-set losses, and pooled summaries.
No head or encoder is fitted by that verifier. No role overlaps were found.

This is numerical and workflow validation. It cannot turn an inconclusive
accuracy result into a positive one.

## Reproduce

Use Python 3.12. The nested runner needs only NumPy and SciPy; it does not need
Torch or an encoder checkpoint. From `research/geometric_ranker_20261208`:

```powershell
python -m pip install -r requirements-gn-nested.txt
python -m unittest test_gn_nested test_gn_fusion -v
python check_gn_nested_controls.py

$cache = 'C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26/bits-v1/development'
$folds = 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/evidence/ranking-development-v2'
$archive = 'C:/Users/nurdm/AppData/Local/DavisGeometric/casmi-m5-preflight-20261210/gn-nested/geometry.zip'
$out = 'C:/Users/nurdm/AppData/Local/DavisGeometric/casmi-m5-preflight-20261210/gn-nested/evaluation-v1'

python run_gn_nested.py --cache $cache --folds $folds --geometry-zip $archive --out $out --workers 2
python verify_gn_nested.py --cache $cache --folds $folds --geometry-zip $archive --out $out
```

On another machine substitute paths to the restored development cache, original
fold metadata and the private Drive ZIP. The ZIP is read directly; extraction is
unnecessary. Use a new output directory for a clean replay. An existing run is
resumed only when its saved configuration matches; altered source hashes require
a new directory. Do not edit the pinned data hashes to bypass a refusal.

The output directory retains all five ensemble packages, head training/tuning
indices, the complete split plan, per-block score arrays, per-query metrics,
temperatures and verification receipts. The aggregate receipts are committed
below; the private cached score arrays and full local run remain in the work
directory above. Neither running this script nor resuming it uploads or submits
anything to Kaggle.

- [Complete aggregate results and temperatures](../../../research/geometric_ranker_20261208/gn-nested-results.json)
- [Geometry binding receipt](../../../research/geometric_ranker_20261208/gn-nested-geometry-receipt.json)
- [Independent verification receipt](../../../research/geometric_ranker_20261208/gn-nested-verification.json)
- [Executed removal controls](../../../research/geometric_ranker_20261208/gn-nested-controls.json)
- [Runner](../../../research/geometric_ranker_20261208/run_gn_nested.py)
- [Split, training and calibration primitives](../../../research/geometric_ranker_20261208/gn_nested.py)
- [Independent verifier](../../../research/geometric_ranker_20261208/verify_gn_nested.py)
- [Copied B0 source hashes](../../../research/geometric_ranker_20261208/gn-nested-source-pins.json)

I would not use this result alone to justify another fusion submission. The
evaluation now asks the intended ensemble question without the identified
calibration leakage. Its answer is still that a reliable ranking improvement
has not been demonstrated.
