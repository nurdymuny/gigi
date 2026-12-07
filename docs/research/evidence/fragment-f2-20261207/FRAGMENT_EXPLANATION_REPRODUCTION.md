# Fragment explanation: first gates

Bee Rosa Davis · 7 December 2026

This implements F0 baseline replay and F1 search-opportunity auditing from the
[GIGI specification](https://github.com/nurdymuny/gigi/blob/feat/reading-the-curve/docs/research/voracity-fragment-explanation-spec-2026-12-07.md),
with two pre-score amendments: peak-relative missing-parent penalties and
full-size MILP eligibility. It is a Python reference instrument. No native
GIGI deployment, fitted ranking comparison, or fresh-holdout evaluation occurs.

## Prerequisites and protected inputs

Use the existing Python 3.12 workbench environment and pinned `requirements.txt`.
The baseline package also uses the existing PyTorch installation for importing
its preprocessing module; no GPU inference or training runs here. SciPy 1.16.3
provides `milp` with bundled HiGHS 1.8.0, configured for one solver thread.

Obtain the authorized upstream assets using the workbench's existing setup
instructions. The local cache root is
`%LOCALAPPDATA%/DavisGeometric/voracity-casmi26`:

- `pilot-v1/groups.json`, `features.npz`, `spectra.parquet`: already opened cohort;
- `baseline/assets/casmi26-v2-pool/`: original candidate metadata and fragment tables;
- `baseline/assets/casmi26-v3-models/code/casmi/`: pinned upstream preprocessing,
  chemistry constants and coverage reference;
- repository `evidence/fold-holdout/cohort.csv` and
  `evidence/bit-holdout/reservation.csv`: identity boundaries, not fresh measurements.

The loader checks reserved identities before reading spectral arrays. It never
opens `data/raw/train.parquet`, competition test spectra, encoder predictions,
or fresh evaluation measurements. Candidate structures come only from the
original per-query candidate lists. Candidate catalog membership is distinct
from access to a reserved query's measurements.

Upstream source hashes are verified through the existing asset manifest. First
gates record input SHA-256 values, the reservation hash, code hashes and versions.
Keep cached spectra, fragment tables, and derived explanation graphs outside Git.
See `THIRD_PARTY_NOTICES.md`; the evidence is not permission to redistribute inputs.

## Run

From the workbench root, in PowerShell:

```powershell
& .venv/Scripts/python.exe -m unittest discover -s tests -v
& .venv/Scripts/python.exe scripts/check_fragment_controls.py
& .venv/Scripts/python.exe scripts/build_fragment_inputs.py
& .venv/Scripts/python.exe scripts/run_fragment_study.py
& .venv/Scripts/python.exe scripts/audit_fragment_study.py
```

`build_fragment_inputs.py` regenerates all distinct listed candidates' neutral
mass lists, checks exact masks against the pinned reference, and reconstructs
stored feature 8. Critically, baseline view selection sorts source rows and
retains the first eight spectra **per ionization mode**, before preprocessing
and averaging. It does not average every archived spectrum. Two queries have
no retained spectra and stay in the denominator with their existing zero feature.

Mass enumeration uses the upstream fast generator for the full candidate census.
The separate atom/cut enumerator is checked against it on planted molecules and
every sampled F1 candidate. Full population atom/cut graph construction is not
claimed. Per-graph overflow is refused rather than silently truncated.

The first replay accidentally included all archived spectra. Its exact masks
agreed but aggregate coverage did not. `rejected-loader-audit.json` retains that
failure. The corrected loader has a named regression test and a source-removal
control. It is a correction to reproduce the frozen baseline, not a tuned choice.

For graph preparation alone, without oracle or positive-penalty search scores:

```powershell
& .venv/Scripts/python.exe scripts/run_fragment_study.py --prepare-only
```

## Common objective and fair work accounting

For a matched explanation at observed peak i, `u = w_i (1 - 0.5 rho^2)`, where
weights are normalized square-root intensity and rho is error divided by the
legacy mass tolerance. An explanation with no root support or selected observed
parent pays `kappa * w_i`, with kappa in `{0.25, 0.5, 1.0}`. At most one
explanation can claim each peak. Zero mass and ancestry penalties reproduce
legacy coverage on the same usable spectrum.

Greedy, greedy-plus-swaps and the assignment Voracity adapter receive the same
immutable graph hash and each has 100,000 distinct full-assignment evaluations.
All initializations and rejected trials count. Cached evaluations are counted
separately. Exhaustion returns the best evaluated feasible assignment and an
explicit flag; it never masquerades as a completed search. The adapter uses
greedy retention, unary initialization, backward deletion, single reassignment
and joint pair proposals; it does not apply the old least-squares dual formula.

The independent MILP has 60 seconds and 100,000 branch-and-bound nodes per graph,
with one thread. All graphs within the declared resource limits are eligible.
Only direct enumeration is restricted to ten peaks, 24 nodes and one million
assignments. A timeout is unresolved unless a proper certificate is available;
a plausible incumbent is not called optimal.

F1 selects the first 200 eligible graphs in fixed hash order, inspecting at most
10,000 proposals. It does not select true candidates, baseline errors or observed
objective gaps. Admission checks ordinary singly charged protonation/deprotonation,
precursor consistency, provenance, exact matching, and resource limits. It audits
individual graphs. Full-query common-spectrum availability is an additional
obligation before F2; this sample does not establish it.

## Results and replay boundaries

Small receipts live in `evidence/fragment-explanation/`; derived graphs and
checkpoints live in the ignored local `fragment-explanation-v1` cache. F1 refuses
to score until F0 parity and the current mutation controls pass, then binds its
code and input manifest in `implementation-freeze.json`. Existing per-graph
results resume under that same freeze; changed code refuses a silent continuation.

The controls execute mutated source copies and require the named assertion to
fail. Import errors do not count. They distinguish pair-stage necessity from
whole-adapter necessity: another initialization can solve the tiny planted pair
even when the pair stage is removed. The immutable source remains intact.

The F1 continuation gate is at least ten certified distinct graphs with a greedy
gap above 1e-6 and at least five where Voracity closes some gap. Passing measures
search opportunity under a declared heuristic score, not better molecular
identification. Failing does not establish that all fragment relationships are
uninformative. Neither outcome authorizes opening the fresh holdout.

F2 cross-fitted ranking, graph permutations, full-query availability, and a native
engine endpoint remain outside this first-gate implementation. The saved strong
eight-feature ranker has not been changed or rescored by these scripts.
