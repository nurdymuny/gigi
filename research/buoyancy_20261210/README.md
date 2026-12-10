# Buoyancy: a candidate prior plus fingerprint interactions

This is the second diagnostic from the needle-in-the-haystack note. It tests
uniformly computed natural-product likeness and Tanimoto interactions on top
of the existing B0 evidence, with each contribution reported separately.

Read [the frozen registration](../../docs/research/geometric-ranker-20261208/REGISTRATION-BUOYANCY-D0.md)
for mathematics, data roles, parameter grid, gates and limitations. This is
Python research code in GIGI, not an engine endpoint or a submission notebook.

## Model

For B0 scores s, centered NP descriptor phi, and the candidate Tanimoto matrix K,
the equilibrium is p=softmax(s+beta*phi-lambda*Kp). Ranking uses the logits
s+beta*phi-lambda*Kp directly. NP likeness is not claimed to be a calibrated log
prior. Positive lambda repels; negative lambda attracts. The unit diagonal is
retained. No count-dependent normalization suppresses the interaction strength.

The fixed grid is beta in {0,-.5,.5,-1,1}, lambda in {0,-.75,.75,-1.5,1.5}.
On the simplex, the iteration is a contraction for |lambda|<2. It must converge
to 1e-11 residual within 500 iterations or refuse. Tests compare with independent
constrained optimization and demonstrate separate attraction/repulsion fixtures.

Zero beta and lambda exactly reproduce B0 scores. A shuffled-kernel arm permutes
the fingerprint-to-candidate assignment while keeping the prior, scores, spectrum
evidence, eigenvalues, candidate list and parameter-search budget unchanged.

## Leakage control

Use the previous nested B0 run: five heads per 256-query block, all trained
outside that block. Within the block, calibrate this diagnostic's coefficients
on one fixed 128-query half, evaluate on the other, then reverse. This uses all
1,280 already-opened development queries without new encoder inference.

Selection uses listwise NLL, only on calibration queries with listed truths.
Evaluate B0, NP-only, B0+prior, B0+interactions, full, and shuffled-full separately.
The primary gates ask whether the prior improves B0 and whether the full model
improves both the prior-only and shuffled-full arms. A positive full-vs-B0 result
alone cannot establish that relationships help.

Existing partial NP metadata is ignored. The installed, hash-pinned RDKit NP_Score
model is applied uniformly to each candidate SMILES. No pool source IDs, train
identifiers or metadata-availability flags enter the model. The NP model is
externally pretrained; disjointness from its historical chemical corpus is not
established. LOTUS organism-occurrence priors are not tested here.

## Run

Python 3.12; NumPy, SciPy, pandas, pyarrow and RDKit (including NP_Score).
Input files, descriptor code/model, B0 score receipts and fold bindings are
hash-checked. No GPU, raw train.parquet, fresh holdout or public-notebook execution.

```powershell
python -m unittest discover -s . -v
python check_controls.py controls.json
python run_buoyancy.py --workspace C:\casmi-prepared-workspace --nested C:\saved-gn-nested-run --out C:\buoyancy-d0-new --workers 4
```

The workspace is the restored private prepared release. The nested directory
is the existing GN nested run containing all five block model/score files,
configuration.json and results.json. A full-development fitted head is not a
substitute. Output must be new; unverified resume is refused.

All candidate structures, descriptors, kernels, grid scores, identities, detailed
receipts and query-level metrics stay in that private output directory. Only code,
synthetic tests and aggregate results belong in the public repository. Source is
committed before descriptor computation and empirical scoring. No automatic
training, new cohort or submission follows a result.

This model is explicitly candidate-list dependent: adding distinct structures
with identical fingerprints can change its answer. Exact duplicate identities
are refused; the list-sensitivity fixture records the remaining limitation.

## Audit and execution record

After completion, run `python verify_buoyancy.py C:\buoyancy-d0-new`. It checks
all input/output hashes, independently reconstructs the 7,680 query/method ranks,
checks the 40 coefficient selections against calibration-only losses, verifies
the exact B0 endpoint, and uses an independent root solver on small real lists.

The first run, from `7ca7c2c7`, stopped when an empty candidate list reached the
kernel constructor. No aggregate ranking result was produced or used to revise
the method. A new regression test reproduced that failure; `ff5dd161` adds the
registered zero-MRR handling for empty lists and a removal control that fails
when the handling is deleted. The corrected run uses a new output directory;
partial scores from the failed run are not reused. The grid, data membership,
priors, kernel, objective and claim gates are unchanged.

## Completed result

Both gates fail. B0 MRR@25 is 0.85531; prior-only 0.85450; interactions-only
0.85489; full buoyancy 0.85412; shuffled-full 0.85397. Full minus B0 is -0.00119,
with paired 95% interval [-0.00447,+0.00209]. No submission or new tuning follows.
[Full results and interpretation](../../docs/research/geometric-ranker-20261208/BUOYANCY-D0-RESULTS.md).
