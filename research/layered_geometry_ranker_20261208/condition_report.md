# Condition-safe frozen encoder preparation

8 December 2026. This stage processes only the previously opened 1,280 development queries. No fresh holdout spectra, embeddings or answers were loaded. The original checkpoint, public pool, candidate identities and prior results remain unchanged.

## What changed

The old adapter merged spectra by polarity, passed the first row's precursor/adduct, and averaged energies. The replacement creates explicit condition records and validates their consistency before creating encoder views.

- Known adduct must agree with recorded polarity. Explicit charge, when present, must agree with adduct charge. Unknown polarity/adduct and invalid precursor/energy are refused with a reason. Actual input has no separate charge column, so charge here is the known adduct's charge, not a newly measured field.
- Instrument and source labels are stripped and case-folded for comparison. Unknown labels remain unknown; two unknown labels do not establish comparable conditions.
- Raw collision-energy vectors are retained. Exactly one distinct finite nonnegative value supplies `ce_known=1`. Mixed and missing energies have `ce_known=0`; they are never replaced by their mean. The actual known-zero value remains distinguishable from missing energy.
- Valid individual spectra remain individual views. Replicate merging requires the same adduct, charge, polarity, known instrument, known source and exact scalar energy. Every precursor in a merge cluster must be within the declared complete-cluster 10 ppm spread. The merged precursor is their arithmetic mean; no cross-adduct neutral-mass transformation is invented.
- The pooled fingerprint channel uses one merged view for a replicate cluster, plus all singles not in a merge. It does not count both a replicate's singles and its merged copy in that channel. Individual-view channels continue to use every valid single.
- Original source-order selection remains first eight rows per literal polarity. This stage changes condition handling, not acquisition coverage or candidate generation.

Core functions are `validate_condition`, `merge_key`, `plan_views`, `model_metadata` and `item` in [condition_views.py](condition_views.py). The raw plan and rejected-row witnesses are in [condition-view-plan.json](condition-view-plan.json). None of these operations constitutes a newly learned geometric encoder; this is a correction to the inputs of the unchanged FPNet checkpoint.

## Executed data flow

| Quantity | Result |
|---|---:|
| Opened queries / candidate entries | 1,280 / 165,444 |
| Original selected spectra | 8,074 |
| Valid singles retained | 8,066 |
| Rejected polarity/adduct contradictions | 8 |
| Safe replicate merges | 325, combining 668 rows |
| Encoder views | 8,391 |
| Known / mixed / missing energies among valid singles | 5,156 / 1,958 / 952 |
| Singles with unknown instrument or source | 50; retained individually |
| Queries without valid singles | 2, both already have zero candidates |

The two unavailable queries are index 171 (`DAAGOCSHXCDWDY`) and 294 (`GFRLHYDLHJNYMU`). No nonempty candidate list loses all usable single views in this cohort. The general contract still returns `available=False`, rather than pretending zero features are measured evidence; downstream ranking must use its declared baseline fallback for such queries.

The eight rejected source rows exactly match the audit's witnesses: 1489290; 2335962–2335965; 1551566–1551568. The adapter does not guess which contradictory source field is correct. All retained/removed row IDs remain explicit and the full query/candidate universe remains unchanged.

The frozen FPNet forward pass used CUDA, bfloat16 autocast, batch size 16 and seed 628431. All 8,391 views were freshly encoded, producing `(8391,10226)` fingerprint logits and `(8391,10)` element outputs. Forward inference took about ten seconds; validation, compression and artifact creation took 81.94 seconds in total. Candidate features took another 95.70 seconds. No model fitting occurred in this stage.

The new `condition-features.npz` contains:

| Key | Shape / semantics |
|---|---|
| `raw8` | `(165444,8)`, original eight feature formulas with corrected individual/pooled views and valid conditions |
| `base8` | `(165444,8)`, within-query centered and standardized features; use CSR conversion for the existing baseline fitter |
| `baseline` | `(165444,)`, raw condition-pool fingerprint score divided by its within-query standard deviation, without centering |
| `lengths` | `(1280,)`, exact original candidate counts |
| `available` | `(1280,)`, explicit boolean valid-single availability |

Candidate rows are in the unchanged `pilot-v1/groups.json` order, with every original PID and identity retained. A candidate no longer compatible with a retained precursor is not silently removed; it receives its actual precursor-error feature. This preserves equal ranking universes.

## Binding and reproduction

The view plan pins raw opened spectrum bytes, original groups, reservation identities, checkpoint, encoder/helper source, fingerprint-bit ordering, this producer's source and configuration. The encoder manifest binds that plan to the prediction bytes and dimensions. The feature manifest binds its outputs back to the plan and encoder manifest. Existing encoder cache reuse fails closed if any expected binding differs or the pair of cache/manifest files is incomplete.

Final feature manifest SHA-256:

`3528a700cc1f8e4da9b714dd64d9b51aec25c61d8bfefcf65fcbe2bf034c5214`

Final feature NPZ SHA-256:

`a7ab2c8cb6cb27f507f52a260ddf9fde01620e502945470e499d7408feba7f47`

Use the existing local environment and an isolated Numba cache:

```powershell
Set-Location 'C:/Users/nurdm/OneDrive/Documents/gigi/research/layered_geometry_ranker_20261208'
$conditionPython = 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe'
$env:NUMBA_CACHE_DIR = 'C:/Users/nurdm/OneDrive/Documents/gigi/research/layered_geometry_ranker_20261208/local-work/condition-numba-cache'
& $conditionPython -B condition_controls.py
& $conditionPython -B condition_views.py plan
& $conditionPython -B condition_views.py infer
& $conditionPython -B condition_views.py features
& $conditionPython -B condition_diagnostics.py
```

Wait for each command to exit successfully before starting its dependent command. Encoder reuse verifies its complete binding; `features` recomputes the same deterministic feature algebra and writes its local output. The public helper's compiled Numba cache can refer to the package name used by an earlier process. A fresh `NUMBA_CACHE_DIR` avoids that unrelated namespace dependency while preserving the public source and numerical functions.

## Tests and independent checks

Tests were written before the implementation; the initial missing-module failure is retained in `condition-initial-red.txt`. The completed suite has 18 planted tests and 11 isolated source-removal mutants. Controls actually remove polarity/charge checks, each merge condition, unknown-condition refusal, precursor compatibility, the no-mean energy rule, encoder condition-field propagation and cache binding. Each removal must make its targeted assertion fail, and the restored implementation must pass. The cross-adduct fixture deliberately uses identical precursor m/z, so an unrelated precursor check cannot conceal a removed adduct guard.

[condition-diagnostics.json](condition-diagnostics.json) independently checks every real merge directly against original source metadata: identity, adduct, polarity, instrument, source, raw energy and precursor spread. It checks the complete partition of retained/rejected rows, exact rejected-row identities, query/candidate layout, within-query feature standardization and baseline construction. All checks pass.

The standardized features change on 1,209 of the 1,280 queries. That is a propagation observation, **not a ranking result**. Fresh inference also changes batch composition relative to the historical cache; finite-precision effects are not automatically evidence of additional chemical information. Corrected inputs must be used to fit the baseline on the original training folds. Applying previously fitted coefficients and calling the result a fair new baseline would be incorrect.

Two development execution failures are preserved separately: an early dependent feature launch correctly refused because the encoder manifest had not yet been written, and the first public fragment-coverage call encountered the preexisting Numba package-namespace cache. The successful execution waited for producer completion and used the isolated cache. Neither failure changed frozen data or was counted as a successful run.

## Limits

This fixes the observed merging and condition-consistency rules; it does not establish that every source metadata value is physically accurate. Unknown or mixed energies remain unresolved. The source's 160-peak cap, intensity preprocessing, fixed checkpoint, candidate pool and first-eight selection remain the declared baseline conventions. The condition-safe eight-score baseline is an input/control for the layered ranker, not a substitute for passing the complete layered evidence into that ranker.
