# Bit-level Voracity: development results

**This is development evidence, not a fresh test or a Kaggle result.**

The dense bit-level gate is **not passed**. The criterion requires a positive paired descriptive lower bound against both the eight-feature and 32-feature listwise baselines.

Fresh identities were reserved first: **4096 test, 2048 validation and 47357 eligible training identities**. None of their measurements or outcomes was used. The current runs use only the 1280 previously opened molecules.

## Does the bit representation improve the development ranking?

Four repetitions of five-fold CV; each outer fold has training-only inner selection of penalties. Bit, eight-feature and 32-feature corrections use the same full-candidate listwise objective, baseline offset and penalty grid.

| Representation/model | Out-of-fold MRR@25 |
|---|---:|
| fpnet_merged | 0.829884 |
| bits | 0.811226 |
| base8 | 0.856219 |
| context32 | 0.854447 |

| Dense bits minus comparator | MRR difference | Paired descriptive 95% interval |
|---|---:|---|
| fpnet_merged | -0.018658 | [-0.025245, -0.012173] |
| base8 | -0.044993 | [-0.054803, -0.035533] |
| context32 | -0.043221 | [-0.052651, -0.034210] |

Dense-bit selected-penalty counts: `{"0.1": 1, "1.0": 19}`. Selection at the largest tested penalty is a tuning-boundary warning: the grid does not establish an optimal regularization strength. Zero correction was reported as the unchanged baseline, not offered as an infinite-penalty candidate inside this fixed grid. These limits prevent interpreting the gate as proof that bit information is exhausted.


This does not establish a ceiling. The comparison tests this bit representation, training objective, sample size and regularization grid. A negative gate does not prove that a sparse model or a different representation cannot improve. The feature families are not nested: the bit model uses merged fingerprint logits, while the eight/32-feature models also contain single-spectrum summaries, element, precursor and fragment evidence. This gate does not test adding bits to an already fitted eight-feature model. Within each working-set comparison all selectors do receive identical inputs.

## Does actual native Voracity improve selection?

Every sparse method gets the same working-set columns and budget grid 1/2/4. Budgets and refit penalties are selected on inner validation. Native least-squares supports are refitted under listwise loss. The backward route is actually called and every result is compared against the pinned Python reference. This is a bounded 64-bit comparison, not an exhaustive 10226-bit search.

Dense64, ridge and elastic net use the same working-set inputs but have larger capacity. Ridge and elastic net fit the declared pairwise squared-loss surrogate rather than listwise loss.

| Method | Variance screen MRR | Hash screen MRR |
|---|---:|---:|
| forward | 0.829447 | 0.829378 |
| forward_swap | 0.829447 | 0.829361 |
| backward | 0.828790 | 0.829257 |
| hybrid | 0.829452 | 0.829361 |
| v2 | 0.829452 | 0.829361 |
| listwise_dense64 | 0.825349 | 0.828695 |
| ridge_pair | 0.828616 | 0.827852 |
| elastic_pair | 0.829014 | 0.829389 |
| fpnet_merged | 0.829884 | 0.829884 |

### variance screen: Voracity comparisons

| Comparator | MRR difference | Paired descriptive 95% interval |
|---|---:|---|
| forward | +0.000005 | [+0.000000, +0.000015] |
| forward_swap | +0.000005 | [+0.000000, +0.000015] |
| backward | +0.000662 | [+0.000190, +0.001212] |
| hybrid | +0.000000 | [+0.000000, +0.000000] |
| listwise_dense64 | +0.004103 | [+0.001924, +0.006728] |
| ridge_pair | +0.000836 | [-0.001035, +0.002854] |
| elastic_pair | +0.000438 | [-0.000668, +0.001580] |
| fpnet_merged | -0.000433 | [-0.001187, +0.000166] |

Native statuses at the validation-selected V2 budgets: `{"backward_status_counts": {"eligible_completed": 20}, "folds_accepting_swaps": 0, "max_compact_rows": 65, "selected_branches": {"forward": 20}, "selected_budget_counts": {"1": 10, "2": 6, "4": 4}, "source_pair_rows": [7793, 7870]}`.


### hash screen: Voracity comparisons

| Comparator | MRR difference | Paired descriptive 95% interval |
|---|---:|---|
| forward | -0.000017 | [-0.000417, +0.000370] |
| forward_swap | +0.000000 | [+0.000000, +0.000000] |
| backward | +0.000104 | [-0.000067, +0.000356] |
| hybrid | +0.000000 | [+0.000000, +0.000000] |
| listwise_dense64 | +0.000666 | [-0.002115, +0.003545] |
| ridge_pair | +0.001509 | [-0.001148, +0.004261] |
| elastic_pair | -0.000028 | [-0.001424, +0.001475] |
| fpnet_merged | -0.000524 | [-0.001746, +0.000794] |

Native statuses at the validation-selected V2 budgets: `{"backward_status_counts": {"eligible_completed": 20}, "folds_accepting_swaps": 0, "max_compact_rows": 65, "selected_branches": {"forward": 20}, "selected_budget_counts": {"1": 9, "2": 3, "4": 8}, "source_pair_rows": [7793, 7870]}`.

## Controls, uncertainty and scope

- The complete 28-test suite passes. The final membership audit verifies all 60 outer fold reports, four predictions per development molecule, zero reserved-identity overlap, one native binary hash and 120 forward-retention inequalities.
- 9 Python source mutations each trigger an assertion; intact and restored suites pass.
- 14 production Rust mutations compile and trigger assertions; intact and restored suites pass.
- Three live route ablations use more than 4096 source rows and match direct full-data fits after augmented QR compression.
- The source suite separately removes dual normalization, backward search, swaps and both forward-retention guards. These are not inferred from the weaker backward-only API ablation.
- All methods retain candidate misses in their scoring denominator. All fresh reserved identities are excluded from every development fit.
- Exact bit contributions reproduce the old merged scores; source/cache hashes and view alignment are archived.
- The exact row-count correction for compressed elastic-net fitting has a source-removal test.

Intervals first average four out-of-fold reciprocal ranks per molecule, then bootstrap 1280 molecules. They condition on fitted models; overlapping CV training sets and model-selection uncertainty are not fully resampled. The 20 folds are not 20 independent experiments, and 5120 predictions are not 5120 independent molecules. Multiple sparse/reference comparisons are descriptive, without multiplicity correction.

The encoder remains the published fold-excluded component, not the full Fox ensemble. The catalog was exposed to upstream training as possible negatives; historical training was not independently reconstructed. This does not establish unseen-structure discovery or a new leaderboard result.

## Reproduce and review

See [complete commands and inputs](BIT_LEVEL_REPRODUCTION.md), [the original bit protocol](BIT_LEVEL_PROTOCOL.md), and [the working-set details](BIT_WORKING_SET_PROTOCOL.md). Exact fold IDs, penalties, working-set bits, native supports/refusals, coefficients and per-molecule scores are under `evidence/bit-*`. Full real native receipts and dense coefficients remain in the ignored local cache, bound by hashes in those reports.

The original pilot remains archived. The fresh reservation is still sealed. Any further change is a new development amendment; a confirmatory claim requires a separately locked model and the one-time fresh test.
