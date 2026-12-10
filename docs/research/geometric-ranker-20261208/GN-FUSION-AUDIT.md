# G+N fusion: endpoint correction and calibration audit

Bee Rosa Davis · 10 December 2026

I checked the fusion before spending more compute. The endpoint defect is fixed.
The calibration is **not validated for the deployed ensemble**. This audit does
not establish a fusion accuracy gain, and I have not fitted another model,
rerun the encoder, opened the remaining holdout, or submitted another notebook.
The already-submitted M5 v2 is separate and unchanged.

Follow-up: the [nested ensemble evaluation](GN-NESTED-RESULTS.md) now tests the
actual five-head scoring procedure with separate calibration and evaluation
roles. This original audit remains unchanged as the record of the defect.

The original registration and development receipt remain on the record. This
is an amendment and audit of revision `f513d598`, not a replacement account of
what was registered or measured.

## 1. The endpoint defect was real

M5 sorts distances rounded to 12 decimal places, then B0 score, then canonical
identity. Fusion originally rounded log probabilities to 10 decimal places,
including at a weight of one. Temperature scaling changes the effective tie
width. Those policies can disagree even though both underlying transforms are
monotone.

For distances `[1, 1 + 4.9e-13, 1 + 2e-12]`, B0 scores `[0, 1, 2]`, and identities
`[a, b, c]`, M5's order is **b, a, c**. The first two distances tie on M5's grid;
the third does not. The original fusion endpoint fails this check at each of
four temperatures, including the frozen geometry temperature, and under an
input permutation. Random inputs and the 400 public-demo queries did not expose
this defect.

The corrected policy is `gn-logmix-decimal10-exact-endpoints-v2`:

- At `w_G = 0`, use the exact B0 score/identity order.
- At `w_G = 1`, delegate to `m5_submission.rank`, including its distance grid and
  tie breakers.
- At an interior weight, retain the registered log-space probability mixture.
- If G is absent, retain the B0 fallback. `None`, an empty distance vector, or
  an aligned all-NaN vector represents absence. Partially nonfinite vectors,
  misaligned scores, and invalid parameters are refused rather than silently
  turning corruption into missing evidence.

The returned Boolean still reports **availability of G**, not whether its
weight is nonzero. The policy version changed so an old frozen parameter file
cannot silently be interpreted as the corrected policy. No deployment parameter
file or Kaggle bundle was generated in this audit.

The added tests failed on the original implementation, then passed after the
fix. All 11 fusion unit tests pass. Four executed source-removal controls fail
by assertion: removing the M5 endpoint, removing the B0 endpoint, removing
parameter validation, and removing geometry from the interior mixture. The
interior test uses a separately computed, linear-space probability mixture.
The endpoint-routing test also fails if either endpoint evaluates the mixture.
All 17 notebook/export/tie tests also pass, including actual CSV export of both
fusion endpoints and refusal to publish with an infinite temperature or an old
policy identifier. Expensive inference is mocked in those export tests; they
are not another encoder or chemistry run.

There is a deliberate numerical distinction between an exact endpoint and a
weight arbitrarily close to it: the original component policies use different
tie grids. This is a convention at numerical ties, not a scientific change in
the evidence.

## 2. Saved-score replay passes, with one disclosed tail difference

I replayed the saved Windows and Kaggle public-demo arrays: **400 queries,
57,962 candidates, 391 queries with geometry**. Candidate identities, pool IDs,
offsets and query IDs agree exactly across the two exports. Each corrected
endpoint matches its component's **complete order** on both exports, including
fallbacks: zero endpoint mismatches in 800 query/export checks per component.

| Diagnostic weight | Cross-platform top-25 mismatches | Top choice changed from B0 on Windows |
|---|---:|---:|
| 0 | 0 | 0 / 400 |
| 0.5 | 0 | 17 / 400 |
| 1 | 0 | 200 / 400 |

At weight zero, one query differs in the full-order tail across platforms.
That difference is already present in the saved B0 scores and does not affect
the exported top 25. We retain exact B0 behavior rather than changing it to hide
the difference. Interior weight 0.5 and weight one have identical complete
orders across these saved exports.

These are label-free influence and numerical checks. They say nothing about
which changed rankings are right. Weight 0.5 is a diagnostic, not a newly chosen
submission weight. This was a replay of existing scores, not a new notebook run
or an X6 check of an actual fusion notebook export.

## 3. Single-head calibration does not validate the five-head ensemble

`gn_fusion_dev.load` scores a development query using its held-out B0 fold head.
The notebook uses the arithmetic mean of all five heads' scores. I compared
every deployed head's coefficients, scales and beta with its archived external
head: all five match exactly. This is a scorer mismatch between calibration
and deployment, not a corrupted head export.

The archived neural temperature is 1.0216900642. Its reported out-of-fold NLL is
**860.274656**, against **857.827156** at temperature one: worse by 2.447500 in
total, or about 0.00193 per eligible query. X5 already reports `improves: false`.
The geometry temperature, 0.0194027322, improves that archived NLL comparison
from 5038.742197 to 2289.757502. Those are existing results; I did not refit or
recompute them from labels during this audit.

The softmax of an average score is generally different from the average of
softmax distributions. Calibrating single heads therefore does not certify the
confidence scale of the ensemble. This audit does not prove the ensemble is
miscalibrated or quantify its performance loss; it establishes that the
current calibration evidence does not evaluate the deployed scorer. The frozen
B0 package itself already discloses that its ensemble accuracy was not
evaluated by its OOF result.

Geometry also changes from fold-trained models to the all-development refit
at deployment. This is a normal deployment step, but its probability calibration
transfer is still an assumption, not a demonstrated property.

## 4. The calibration evaluation is not fully nested

Every outer fold contains 256 queries and its score model declares 1,024
training queries. The held-out query's own score model excludes its fold.
That part is correct.

However, for evaluating fold k, the temperature is fitted on the other four
folds' already-cached OOF predictions. Each model supplying those other-fold
predictions declared all 256 members of fold k in its training set. The measured
overlap matrix, with evaluated fold on rows and cached-score model on columns,
is:

```text
  0 256 256 256 256
256   0 256 256 256
256 256   0 256 256
256 256 256   0 256
256 256 256 256   0
```

The temperature-fitting loop excludes fold k's rows, but its inputs can still
depend on fold k's training labels through those other models. Consequently,
the grid and NLL summaries are development diagnostics, not an end-to-end nested
estimate of generalization. This does **not** mean each individual OOF score
used its own query's label, or that the remaining sealed holdout was opened.
It does not determine the size or direction of any evaluation bias.

The matrix counts **declared** training membership, not effective labeled
examples after eligibility filters. For B0, archived fit/prediction identities
and the exact deployed coefficients were checked. For G, `likely_frag.fit`
uses these outer training sets and `confirm_h3` selects the corresponding fold
model for development. `lf-models.json` does not preserve effective per-model
training identity hashes, so I cannot independently authenticate every G fit
from that file alone. No refit was attempted.

## 5. What these checks permit us to say

The endpoint implementation is corrected and the saved exports agree at the
submission cutoff. The previous development grid is still descriptive: its
best displayed result, 0.858654 at weight 0.3 versus B0's 0.855371, is not a
validated gain or a weight-selection recommendation. The grid was inspected
after running it, and the calibration evaluation has the limitations above.

The registered public-score ratio remains a heuristic; MRR is not a calibrated
probability or an estimate of independent evidence quality. I have not changed
that rule, selected new temperatures, or turned X5 into a different gate after
seeing its result. The old X3 compares duplicated **probabilities under the same
probability-ordering policy**; it did not establish exact recovery of M5's
distance-grid tie policy. The new endpoint tests cover that separately.

Before claiming validated fusion, I need a protocol amendment that evaluates
the actual deployment scoring rule and its calibration together. One defensible
route is an outer development split with all ensemble training and calibration
confined to its training side; an internal calibration split must be excluded
from every head used to score it. Existing eligible nested artifacts could be
reused if their provenance demonstrates those exclusions. Otherwise new
small-head fits would be needed, not necessarily another encoder run. Simply
averaging the current five heads on their own training molecules would not fix
this audit finding. None of that work was started here.

## Reproduce this audit

From the repository root, using the existing pinned Python environment:

```powershell
$py = 'C:/Users/nurdm/AppData/Local/DavisGeometric/casmi-m5-preflight-20261210/venv/Scripts/python.exe'
$root = 'C:/Users/nurdm/AppData/Local/DavisGeometric/casmi-m5-preflight-20261210'
& $py -m unittest discover -s research/geometric_ranker_20261208 -p test_gn_fusion.py -v
$env:CASMI_BASELINE_PACKAGE = "$root/baseline-package"
& $py -m unittest discover -s research/geometric_ranker_20261208 -p 'test_m5_*.py' -v
& $py research/geometric_ranker_20261208/check_gn_controls.py
& $py research/geometric_ranker_20261208/audit_gn_calibration.py `
  --folds C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/evidence/ranking-development-v2 `
  --heads "$root/baseline-package/baseline_heads.json" `
  --windows "$root/demo-ties/m5-score-audit.npz" `
  --kaggle "$root/kaggle-private-v2/run-v2/m5-score-audit.npz" `
  --out research/geometric_ranker_20261208/gn-calibration-audit.json
```

Other machines can substitute paths to these existing artifacts. The script
does not download data or regenerate scores. The unit suite's pre-existing
temperature test fits artificial samples only, not chemical observations.

Code and receipts:

- [Fusion implementation](../../../research/geometric_ranker_20261208/gn_fusion.py)
- [Unit tests](../../../research/geometric_ranker_20261208/test_gn_fusion.py)
- [Executed removal controls](../../../research/geometric_ranker_20261208/gn-controls.json)
- [Read-only audit script](../../../research/geometric_ranker_20261208/audit_gn_calibration.py)
- [Calibration and saved-score audit receipt](../../../research/geometric_ranker_20261208/gn-calibration-audit.json)
- [Original development receipt, unchanged](../../../research/geometric_ranker_20261208/gn-fusion-dev.json)
- [Original registration](REGISTRATION-GN-FUSION.md)
