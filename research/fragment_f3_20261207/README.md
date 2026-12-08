# Spectrum-resolved fragment ranking

Bee Rosa Davis — 7 December 2026

This experiment tests whether preserving relationships within individual spectra,
variation between spectra, and measured collision-energy dependence improves
molecule ranking. Greedy, Voracity and the strict MILP receive the same candidate
graphs and feature definitions. The fresh local holdout remains sealed.

## Audited result

The richer representation gives a small development signal, clearest for MILP,
but does not establish a Voracity advantage. All entries below use the same
1,280 opened molecules; these are not Kaggle leaderboard scores.

| Pipeline | MRR@25 | Correct first choices |
|---|---:|---:|
| Strong saved baseline | 0.855371 | 994 |
| Rich nonrelational B1 | 0.861567 | 1,008 |
| Rich greedy | 0.864697 | 1,016 |
| Rich Voracity | 0.863511 | 1,013 |
| Rich strict MILP | 0.864902 | 1,017 |
| Rich parent-links-removed control | 0.864839 | 1,016 |

Voracity minus greedy is -0.001187 MRR, with conditional descriptive 95% interval
[-0.003512, +0.001243]. Voracity's own rich-versus-mean increment is +0.002282,
with interval [-0.001045, +0.005959]; neither comparison establishes a gain.

MILP passes the declared representation and energy gates: rich versus its own
means is +0.003673 [0.000407, 0.007223], and rich versus its energy-removed fit
is +0.002186 [0.000011, 0.004600]. The latter barely clears zero. These intervals
condition on the fitted development models and are unadjusted for the multiple
comparisons. They are exploratory evidence, not fresh confirmation.

The parent-link-removed control nearly ties MILP: MILP minus that control is only
+0.000063 [-0.002869, +0.003066]. The observed ranking gain therefore cannot be
attributed specifically to the parent links. Passing the planted source-removal
tests establishes a functioning mechanism; it does not establish that the real
data benefit depends on that mechanism.

The independent ranking audit replayed all 300 score vectors exactly, checked
75 selections, recomputed 299 numerical stationarity certificates and all 24
paired intervals, and verified the thirteen original partial models unchanged.
All 42 synthetic tests passed; all 21 isolated source-removal controls failed
their intended assertions. The fresh measurements remain sealed.

See [all results and intervals](RESULTS.md), the
[audited numerical results](energy-v2/evidence-replay-v2/results.json), and the
[independent audit](energy-v2/evidence-replay-v2/audit.json).
The fixed comparisons are also shown in the [uncertainty plot](plots/development-comparisons.svg).

The [private Kaggle notebook](https://www.kaggle.com/code/missgigi/voracity-casmi-spectrum-relationships/edit)
contains the separately approved code-only inference scaffold. It is private,
offline, and attached to the official competition input. Its saved source was
downloaded and verified against the local scaffold. It has not generated or
submitted predictions. The experiment in this folder runs locally on already
opened development measurements; it is not a runnable Kaggle inference package.

## Frozen experiment and the energy correction

Read [PROTOCOL.md](PROTOCOL.md), then [ENERGY_AMENDMENT.md](ENERGY_AMENDMENT.md).
The amendment fixes a real input-format defect found before any F3 ranking fit:
collision energy is array-valued, while the first builder expected a scalar.
The initial solver bank is retained for provenance, but its energy aggregates
are rejected. The corrected `energy-v2` bank is the only admissible ranking input.
No graph search is repeated to repair energy metadata.

[REPLAY_AMENDMENT.md](REPLAY_AMENDMENT.md) records a later replay-only correction.
The first ranking run stopped after thirteen completed fold-0 pipelines because
the replay copied Fortran-contiguous arrays into C order. The fitter's models and
reciprocal ranks were unchanged, but numerical reduction rounding broke the
strict byte check. The corrected replay retains the fitter's memory order.
Original partial results remain in `energy-v2/evidence`; admitted complete results
use `energy-v2/evidence-replay-v2`. The original base protocol and all thirteen
completed models must match exactly. This correction occurred after partial
fold-0 results, unlike the pre-fit energy amendment.

The correction preserves raw energy lists. A single distinct finite nonnegative
energy can supply a scalar regression coordinate. Multiple distinct energies are
retained as a mixed exposure, not replaced by an average. Unknown instruments
and sources cannot manufacture matched conditions.

The metadata-only census contains 3,951 common spectra: 2,542 single-energy
measurements, 961 mixed-energy measurements and 448 missing energies. Within
fully known matching strata, 2,458 rows across 734 queries can contribute to a
collision-energy slope. Mixed and missing energies remain in mean/variability
summaries. These counts do not say whether the energy features improve ranking.

## What is measured

For each candidate and common spectrum, the cache retains twelve measurements:
the eight original F2 quantities plus root-selected weight, parent-supported
nonroot weight, root-reachable nonroot weight, and weighted shortest rooted depth.
The hypothesis graph and each method's selected assignments are retained in
compressed local traces. Parent support and root reachability are separate: an
orphan parent can support a selected child without connecting it to a selected
root. Roots have depth zero; unreachable nodes do not receive an invented depth.

The ranking vector has 38 coordinates: twelve means, twelve population standard
deviations, twelve within-stratum slopes against actual eV, and two availability
fractions. Strata match adduct, ionization mode, instrument and source. These are
observational patterns, not causal reaction trajectories. Mean assignment score
is still exactly reconstructible mathematically as mean U plus mean (S minus U).

```mermaid
flowchart LR
    A[Opened spectra and fixed candidates] --> B[Shared graph and exact coverage mask]
    B --> C[Greedy / Voracity / strict MILP]
    C --> D[Per-spectrum assignments and 12 measurements]
    E[Raw energy lists and measurement strata] --> F[38-feature aggregation]
    D --> F
    F --> G[Training-only scaling and listwise correction]
    H[Saved strong baseline offsets] --> G
    G --> I[Same five development folds and full candidate lists]
```

The eight-mean and energy-removed variants are fitted separately under identical
rules. A nonrelational B1 control receives its corresponding means, variability
and energy features (14 columns). A no-edges control preserves matches and root
flags, removes hypothesized parent links, and resolves the assignments. All methods
use kappa 0.5; the mean comparators are refitted at this same kappa.

The heuristic allowance remains 100,000 distinct assignment evaluations per graph.
MILP uses 60 seconds/100,000 nodes with the strict F2 numerical settings. These are
different measures of work, and runtime comparisons must disclose that distinction.

## Reproduction

Use the existing CASMI environment and authorized opened-data cache described in
the earlier [F2 reproduction packet](../../docs/research/evidence/fragment-f2-20261207/REPRODUCTION.md).
No fresh holdout measurement file is required. The reservation CSV is used only
to reject identity overlap. The scripts refuse changed source/input hashes,
changed common spectra or stale checkpoints.

From the GIGI repository root in PowerShell, define:

```powershell
$casmiPython = 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe'
$study = 'research/fragment_f3_20261207'
```

Run the synthetic checks and controls first:

The following full reproduction sequence is for a fresh study copy. In this
completed study directory, run test discovery and the read-only audits; do not
overwrite existing control receipts. Their exact bytes are bound into the bank
freeze, and a new mutation run produces different temporary-path log text.

```powershell
& $casmiPython -B -m unittest discover -s $study -p 'test_*.py' -v
& $casmiPython -B "$study/controls.py"
& $casmiPython -B "$study/check_ranking_controls.py"
& $casmiPython -B "$study/controls_v2.py"
& $casmiPython -B "$study/check_pipeline_controls.py"
& $casmiPython -B "$study/check_replay_controls.py"
```

The feature, ranking and amended-energy controls use isolated source copies.
They require specific assertion failures when mechanisms are removed, plus
passing intact/restored tests. They do not open competition measurements.

Reconstruct the graph bank and corrected aggregates:

```powershell
& $casmiPython -B "$study/build_bank.py" --smoke-count 8 --workers 8
& $casmiPython -B "$study/build_bank.py" --full --workers 8
& $casmiPython -B "$study/reaggregate.py" --source-mode full --output "$study/energy-v2"
```

The full graph replay is expensive. It checkpoints completed queries, with
source/input hashes bound to each checkpoint. Keep the original bank: corrected
records reference its retained graph traces. Never replace the original files
with corrected aggregates or reuse checkpoints after changing frozen sources.

The corrected ranking wrapper also requires the retained initial
`energy-v2/evidence/ranking-freeze.json`, its partial `fold-0.json`, and
`ranking-run.log`. These are provenance witnesses, not additional training data.
Keep them with the study. A completely new bank has new provenance hashes; its
own initial run and replay diagnosis must be recorded before using the amendment
wrapper. Do not splice new bank hashes into the archived receipts.

Audit the original solver bank, then the corrected energy bank, before fitting:

```powershell
& $casmiPython -B "$study/audit_bank.py"
& $casmiPython -B "$study/audit_energy_bank.py" --bank "$study/energy-v2"
& $casmiPython -B "$study/run_replay_ranking.py" --bank "$study/energy-v2" --output "$study/energy-v2/evidence-replay-v2"
& $casmiPython -B "$study/audit_ranking.py" --bank "$study/energy-v2" --output "$study/energy-v2/evidence-replay-v2"
& $casmiPython -B "$study/write_report.py" --verified-test-count 42
& $casmiPython -B "$study/plot_results.py"
```

The admission wrapper rejects the original zero-energy bank and requires matching
audit receipts before importing the fitter. The runner freezes the ranking inputs,
uses the same saved outer and inner folds,
tests L2 values 0.1, 1 and 10 plus zero correction, and replays every saved
prediction hash. Unavailable queries retain exact baseline scores. All 1,280
molecules remain in the metric denominator. No method is selected by opening the
fresh holdout or probing Kaggle's leaderboard.

To refit every ranking model from the same audited measurements, use a new,
previously unused output directory. Existing output checkpoints are replayed
rather than fitted again:

```powershell
$refitOutput = "$study/energy-v2/independent-refit"
& $casmiPython -B "$study/run_replay_ranking.py" --bank "$study/energy-v2" --output $refitOutput
& $casmiPython -B "$study/audit_ranking.py" --bank "$study/energy-v2" --output $refitOutput
```

This keeps the archived run intact and uses no fresh holdout measurements. The
report and plot commands above render the archived corrected run; the new fit's
own `results.json` and `audit.json` are the reproduction outputs.

The report writer reads only completed audit receipts and refuses stale or
incomplete results. Its test-count argument records the separately completed
synthetic suite; it does not execute tests. The completed run passed 42 tests.
The 21 source-removal outcomes are verified from their hash-bound receipts.
Do not overwrite frozen control receipts when rerunning a check on an existing
bank: reproduce in an isolated source copy or a new study directory instead.

## Files and checks

| File | Purpose |
|---|---|
| `features.py` | Original per-spectrum measurements and fixed 38-column layout |
| `features_v2.py` | Correct array-valued energy decoding and strict strata |
| `build_bank.py` | Shared-graph replay, assignments, masks and F2 mean parity |
| `reaggregate.py` | Corrected energy bank from unchanged per-spectrum measurements |
| `run_energy_ranking.py` | Admission of the audited corrected bank before any fit |
| `run_replay_ranking.py` | Same frozen ranking protocol with exact memory-order replay |
| `replay_layout.py` | Corrected replay copy semantics; fitting remains unchanged |
| `run_ranking.py` | Fair five-fold ranking comparison and fitted prediction replay |
| `audit_ranking.py` | Independent choices, scales, certificates, scores and interval checks |
| `write_report.py` | Complete result tables from verified receipts, with no new fitting |
| `feature-controls.json` | Original feature source-removal controls |
| `ranking-controls.json` | Ranking and split-guard source-removal controls |
| `feature-controls-v2.json` | Actual array-format and measurement refusal controls |
| `pipeline-controls.json` | Graph-to-energy-features-to-fitted-ranker mechanism controls |
| `replay-controls.json` | Source-removal control for exact memory-order replay |
| `metadata-audit.json` | Preserved receipt exposing the initial ingestion defect |
| `energy-shape-audit.json` | Label-blind raw-energy and eligibility census |

Raw graph traces and per-spectrum caches are ignored by Git. They contain
competition-derived records and must not be published with a source review packet.
The scaffold upload authorization does not authorize uploading these caches.

All results remain development evidence after repeated work on this cohort.
Report the complete prespecified comparison, including negative results and
controls. A numerical improvement alone is not fresh confirmation or a
Voracity-specific advantage.

## What this comparison can establish

The full graph and per-spectrum measurements are retained, but the fitted ranker
receives 38 summaries, not a complete graph representation. A rich-versus-mean
gain combines four new topology means, variability and energy slopes; it cannot
by itself isolate averaging as the previous bottleneck. The independently fitted
no-energy variant tests whether adding the slope block improves the whole ranking
pipeline. It does not estimate a causal effect of changing collision energy.

The two energy-availability fractions are constant across a query's candidates
and cancel under candidate centering. They document missingness but do not teach
the ranker a missingness-dependent rule. Missingness interactions, nonlinear
energy dependence and the shapes of mixed-energy exposures are not modeled.

Candidate centering uses each query's own unlabeled candidate set, including at
inference. Only the RMS scale factors are learned from training queries. This
clarifies the frozen protocol's shorthand about training-only centering/scaling;
no external answer labels enter either operation.

Greedy, Voracity and MILP still solve each spectrum separately, without using
collision energy in their search objective. Energy-dependent information reaches
the ranking head after assignment. A win here would support this richer evidence
pipeline; it would not demonstrate a new energy-aware Voracity search algorithm.
The no-edges comparison changes both assignments and their derived features.
Although it retains the 38-column interface, some columns become identically
zero, so it does not preserve the same effective model capacity.

The synthetic gates establish that the implemented mechanisms can carry a
planted signal and that removing them breaks that signal. They do not establish
that these candidate graphs describe real reaction pathways, or that a real-data
ranking gain must depend on those mechanisms.
