# Circle D0: a direct geometric ranking diagnostic

This tests a mass-defect-circle representation on a fixed, already-opened
256-query development fold. Circle distance itself orders the candidates.
There is no neural residual, greedy selector, Voracity search, training or fusion.
The saved B0 ensemble is reported separately. This is a Python research
instrument, not a deployed GIGI endpoint or a Kaggle submission.

Read [the frozen registration](../../docs/research/geometric-ranker-20261208/REGISTRATION-CIRCLE-D0.md)
first. It specifies the sample, comparisons, nulls, multiplicity adjustment,
unavailable-data handling, and failure criteria. The original idea is in
[the research note](../../docs/research/geometric-ranker-20261208/needle-in-the-haystack-2026-12-10.md).

## Mathematics

For period P=14.01565006446/14 Da, map each ion mass to x=frac(m/P).
Each observed spectrum uses normalized sqrt-intensity weights. A candidate's
existing fragment catalog, expanded with the frozen adduct and +/-2H rules,
has uniform weights over generated ions (duplicates retain multiplicity).

On the line, W1 is the integral of the absolute CDF difference. On the circle,
W1 is the minimum over a constant c of the integral of |Fq-Fc-c|. The minimizer
is a weighted median of the CDF difference, weighted by interval length.
This is not rotation optimization: it accounts for flow across the circle seam.
The independent LP gate uses cost min(|x-y|,1-|x-y|) and marginal constraints.

The quotient loses absolute mass. It identifies translations by P, including
but not limited to CH2. The mass+circle arm retains both marginal distributions
with the fixed distance .5*W1_line/1000 + W1_circle. No weight is fitted.
Neither the circle nor a sum of marginal distances establishes molecular identity.

Every spectrum is compared separately under its own adduct; scores are equally
averaged across usable spectra. This does not model collision-energy response.
No pairwise fragment graph is used in this stage.

## Reproduce

Python 3.12 with NumPy, SciPy, pandas and numba is sufficient for this runner;
the restored workspace also contains the frozen upstream helpers. No network,
GPU or encoder inference is needed. Input hashes are verified before scoring.

From this directory:

```powershell
python -m unittest test_circle -v
python check_controls.py controls.json
python run_circle.py --workspace C:\casmi-prepared-workspace --nested C:\saved-gn-nested-run --out C:\circle-d0-new --workers 4
```

`--workspace` is the existing restored prepared release, not an arbitrary raw
workbench. It must contain the paths pinned in `run_circle.py`: development
groups/fold membership, reservation identities for exclusion only, F3 header
spectra, cached fragment mass/offset arrays, and frozen helper source files.
It never reads raw train.parquet or any held-out spectra.

`--nested` is the previously completed nested calibration run; required files
are block-0-model.json, block-0-scores.npz and configuration.json. The five heads'
fit and tuning IDs must exclude all 256 evaluated queries. Scores are hash-bound
to that receipt. Do not substitute final full-development heads.

`--out` must not already exist. No unverified resume is allowed. Per-query files,
scores, candidate identities and spectrum-derived material remain private in
this directory; do not add them to the public repository. New constants or a
changed registration require a new experiment, not overwriting this run.

Outputs: preflight.json (source/input hashes), progress.json, queries/*.npz
(all candidate scores and representation signatures), queries/*.json (coverage
parity/exclusions/timings), query-metrics.json, output-hashes.json and results.json.
There is no checkpoint upload or Kaggle action.

## Tests and controls

Tests were written first: the initial run failed because circle.py did not exist.
`check_controls.py` then executes substantive source mutants in temporary copies.
A mutant is killed only by the targeted assertion, not by an import/syntax error.
The end-to-end fixture checks that removing angles changes the actual stored
candidate-distance result. Coverage parity is checked on every measured peak
against the old match-mask implementation, then against upstream mean coverage.

The source is committed before empirical scoring. `controls.json` is a synthetic
receipt; `results.json`, when present here, is aggregate development evidence only.
No Rust or live-engine test claim is made.

## Completed diagnostic

The registered gate failed: on the same 182 available queries, circle MRR@25 was
0.1360, coverage 0.6656 and the saved B0 reference 0.8757. Circle beats the line
distance and scrambled controls but is not competitive with coverage.
[Full results and limitations](../../docs/research/geometric-ranker-20261208/CIRCLE-D0-RESULTS.md).

The independent, read-only post-run audit can be repeated with:

```powershell
python verify_circle.py C:\circle-d0-new
```

It checks input/output hashes, reconstructs every rank independently, and compares
twelve real spectrum/candidate measures against an independent transport LP.
