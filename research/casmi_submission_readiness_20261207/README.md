# CASMI notebook readiness — 7 December 2026

**Implementation update:** [baseline-v1](baseline-v1/README.md) now contains the
unlabeled adapter, frozen five-head B0 package, exact development replay and
offline Kaggle runtime checks. Local and Kaggle CPU runs produced byte-identical
rankings for all 400 public-demo molecules. Kaggle version 5 completed in 634.92
seconds and was submitted as 59522055; see the newer package's
[execution results](baseline-v1/EXECUTION_RESULTS.md) and
[official status receipt](baseline-v1/submission-status.json). The original
scaffold record below is historical.
No local development number is an official Kaggle score.

This folder is submission-preparation work. With explicit owner approval, its
code-only scaffold is now saved in the private [Kaggle notebook](https://www.kaggle.com/code/missgigi/voracity-casmi-spectrum-relationships/edit).
The notebook has internet disabled and the official competition input attached.
Version 1 was quick-saved; its code cells have not been executed. It contains **no trained
inference adapter, no new predictions and no Kaggle submission**. The research
pipeline has not yet been ported or timed in a Kaggle runtime. No competition
test rows, sealed validation/test measurements or full training archive were
read to build these files.

[OFFICIAL_REQUIREMENTS.md](OFFICIAL_REQUIREMENTS.md) records the rules review.
No licenses were changed, new terms accepted, code publicly published, or
predictions submitted. No local spectra, labels, checkpoints or fresh holdout
files were uploaded. Only the approved scaffold was sent to the private notebook.

`verify_notebook_readback.py` downloaded-source checks confirmed exact equality
of all three code cells, successful syntax compilation, unexecuted cells, private
visibility, internet off and the official competition mount. See
`notebook-readback-verification.json`; this is upload verification, not inference
validation.

## What is ready

- `casmi_inference_scaffold.ipynb`: a valid notebook layout with its strict CSV
  contract embedded. It deliberately raises `INCOMPLETE` before opening any
  spectra. It specifies the missing adapter interface and measured-column
  allowlist; it does not pretend to implement them.
- `submission_contract.py`: output validation and atomic CSV writing. Exact
  columns `molecule_id,smiles`; exact input molecule-ID coverage; no duplicates;
  1–25 ordered, semicolon-separated, parseable guesses. It rejects duplicate
  canonical identities instead of silently changing the ranking.
- `test_submission_contract.py`: synthetic-only checks, including the notebook's
  fail-closed gate. Its small fake canonicalizer tests plumbing, not RDKit.
- `check_contract_controls.py`: removes four guards in isolated source copies
  and requires the relevant assertions to fail. It never alters the production
  source or reads research data.

Run from this folder using Python 3:

```powershell
python build_scaffold.py
python -m unittest discover -s . -p "test_*.py" -v
python check_contract_controls.py
```

On this computer, the tested interpreter is
`C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe`;
use `& 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe'`
in place of `python` in PowerShell if Python is not on PATH. The completed local
check passed **10/10 synthetic tests** and **killed 4/4 isolated source mutants**.
`contract-controls.json` records the expected assertion failures. Code cells
were compiled, the notebook JSON passed `nbformat.validate`, and the notebook was exercised through its intended refusal
before any model/data access; this is not a complete Kaggle inference run.

The CSV contract is deliberately stricter than the official metric. The metric
scores absent molecules zero and merely logs unknown IDs; a shipping pipeline
should catch these mistakes. It also accepts invalid guesses as non-matches and
repeated guesses that waste ranks; our preflight rejects both. Canonicalization
must be the official RDKit 2026.03.3 procedure, including stereochemistry removal
before tautomer canonicalization. `write_submission` takes already ranked rows;
the eventual adapter must separately refuse nonfinite candidate scores and
prove deterministic tie handling.

## What needs building before a submission run

1. **An unlabeled adapter.** The current scripts are research harnesses. Replace
   implicit Windows `LOCALAPPDATA` roots with explicit Kaggle mounts. Give the
   candidate feature code spectrum arrays and encoder outputs directly. Do not
   copy the loader that opens the full training archive, identity caches or
   truth-bearing research `groups.json`. Group inference rows by `molecule_id`,
   not an unavailable answer identity; retain stable source-row order.
2. **A frozen model package.** Existing F2 results are five separate cross-fitted
   experiments with different selected penalties/kappas. They are not one final
   trained submission head. Declare either a frozen fold-head ensemble or a
   development-only final fit, including baseline offset coefficients, all
   scalers, feature order, candidate policy, kappa, method and budget. Archive
   exact hashes and training identities. Do not tune against Kaggle outputs or
   the sealed local holdout. No such final package has been exported here.
3. **End-to-end parity on opened development data.** Replay candidate IDs,
   canonical identities, measured views, base features, fragment match masks,
   common-spectrum eligibility, scores, and rankings. Preserve the baseline
   fallback exactly on unavailable cases. Include empty/missing candidates,
   unsupported adducts and different row orders. Never silently replace failure
   with sample-submission guesses.
4. **Offline Linux dependency/runtime proof.** Pin and attach authorized assets
   and Linux wheels before running with internet off. The local environment is
   Windows/Python 3.12.10, including PyTorch
   `2.11.0.dev20260108+cu128`, RDKit `2026.3.3`, NumPy `2.4.0`, SciPy `1.16.3`,
   Numba `0.68.1`, llvmlite `0.50.0`. CPU/CUDA/Numba/BLAS differences need measured
   parity and timing, not assumed compatibility. The official metric's RDKit
   version check must remain in place.
5. **License review before distribution.** See below. Neither a successful local
   notebook nor a third-party notebook's public status proves eligibility.

## Existing code that must be translated, not simply pasted into cells

All paths below are relative to `../voracity-casmi26` from the Documents folder:

| Source | Relevant behavior |
|---|---|
| `scripts/build_rank_features.py:25` | Windows cache roots |
| `scripts/build_rank_features.py:121` | Research loader, frozen fold-0 FPNet, single/merged spectral views |
| `scripts/candidate_features.py:12` | Candidate pool and cached-identity/encoder dependencies |
| `scripts/candidate_features.py:31` | Eight evidence features and canonical candidate deduplication |
| `casmi/ranking.py:93` | Finite-score checks and deterministic rank ties |
| `scripts/build_fragment_f2.py:45` | Common-spectrum checks and relation graph parity |
| `scripts/build_fragment_f2.py:86` | All-method/all-kappa research evaluation loop |
| `casmi/f2_fragment_rank.py:7` | Four non-relational and four relational features |
| `casmi/f2_fragment_rank.py:24` | Candidate centering and training-only scaling |
| `casmi/f2_fragment_rank.py:38` | Label-dependent fit; exact baseline fallback |
| `scripts/run_fragment_f2.py:76` | Five-fold research evaluation, not production inference |
| `evidence/fragment-f2/fold-0.json` through `fold-4.json` | Existing fitted cross-validation heads |
| `outputs/public-baseline/metric/casmi-mean-reciprocal-rank.source.py:174` | Cached official submission metric |

The cached metric source hash is
`fc59be0b4ecf7c0c0b5589998710536506f61bf54c5fa5b241dcc6b7929a6069`.
The historical receipt `evidence/metric-parity/results.json` has 10 passing
official doctests and seven local/official comparisons. It was not rerun during
this packaging audit. Current competition requirements were checked separately
in the live browser.

## Runtime evidence and what it does not establish

`evidence/fragment-f2/diagnostics.json` records 79,313.7 aggregate worker seconds
for the development feature study. Solver totals were 4,321.4 seconds for greedy,
4,732.3 for greedy+swap, 42,842.7 for Voracity, 11,367.6 for MILP and 4,422.5 for
the no-edge control. Voracity exhausted its work budget 32,971 times.

These totals span 1,280 development molecules, three kappa values and multiple
methods. They are not end-to-end notebook wall time. A submission should execute
only the frozen deployed method/kappa or declared ensemble, omitting mutation
tests, cross-validation and bootstrapping. Graph construction/asset loading,
encoder inference, canonicalization, serialization and the cold Numba compile
must all be included in the eventual timing. Do not assume hidden evaluation
has the downloadable example's 400 molecules, and do not extrapolate exact
runtime from Windows hardware. The competition's nine-hour limit must be tested
with a conservative runtime margin in the intended offline Linux environment.

## Concrete dependency/license boundaries

The full local Fox notebook is a useful submission-format reference, but our
experiment used its fold-safe FPNet component, **not** that full ensemble.
Copying the full Fox notebook would change the method and its training-overlap
properties and introduce many more assets.

| Component | Local evidence | Status for submission preparation |
|---|---|---|
| GIGI engine | `gigi/LICENSE`: PolyForm Noncommercial 1.0.0; README reserves commercial use | Cannot describe this as OSI/MIT code under its existing license; no engine is copied into scaffold |
| CASMI workbench | No root `LICENSE`; `THIRD_PARTY_NOTICES.md` exists | Owner's distribution-license decision and dependency review remain necessary |
| Candidate/FPNet mirror | `outputs/public-baseline/assets-docs/README.md`: CC BY-NC-SA 4.0 aggregate, component-specific terms | Attach authorized original assets only after rule-specific review; no blanket relicensing |
| Fold-safe checkpoint | `outputs/public-baseline/fold-safe/README.md`: competition-derived noncommercial terms; added helpers Apache 2.0 | Code, checkpoint and data terms must be reviewed separately |
| Original FPNet/code bits | Workbench notices attribute Ahmed Berat Ozer and original sources | Preserve notices and exact provenance |
| Cached Fox source | Notebook credits 36 v214 code cells as Apache 2.0; own guard plus numerous attached assets | Credits are not a blanket license for every dependency; verify current source license before copying |
| Notebook scaffold in this folder | Newly written local preparation material, no new license grant | Uploaded privately with owner approval; no relicense of GIGI or dependencies implied |

The live browser check separately confirmed that Fox current version 9/9
(`scriptVersionId=372747528`) and Ahmed Berat Ozer's v4g inference current
version 2/2 (`scriptVersionId=352984758`) show Apache 2.0. This is a notebook-code
license finding, not a blanket grant for attached weights/data and not proof
that the cached bytes correspond to those precise live versions.

The current competition requirements concerning public code and winner licensing
are recorded in `OFFICIAL_REQUIREMENTS.md`. An owner can make licensing decisions
for code they own; third-party rights do not disappear with that decision.
The approved scaffold was uploaded privately; no research dataset or model bundle
was shared. The scaffold's readiness flag and hash checks are development
preconditions, not a security boundary or proof of rule compliance. The eventual
model loader must verify the manifest and each dependency itself.
