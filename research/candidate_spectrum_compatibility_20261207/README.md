# Candidate–spectrum compatibility: preserve partial measurements

Bee Rosa Davis — 7 December 2026

The old fragment pipeline could discard an entire spectrum because one candidate
failed its precursor check. This implementation keeps the usable candidate–spectrum
pairs and records the others as unknown. It does not reward a molecule for having
less evidence.

On the already-opened development cohort, this preserves **220,896 additional
metadata-eligible pairs**, with the same candidates and the same mass tolerance.
A fixed six-pair pilot successfully built and scored all six graphs. Greedy,
Voracity and certified MILP tied on each graph; none contained parent–child edges.
That is an availability and execution result. It is **not a molecule-ranking
improvement**. The submitted B0 baseline and its reported Kaggle score of **0.295**
are unchanged. That submission did not contain the fragment augmentation, so
these fragment-availability findings do not explain its entire score gap.

## What changed

[compatibility.py](compatibility.py) retains the original candidate and spectrum
axes. Each cell separates annotation-conditioned mass compatibility, whether the
graph model supports the annotation, execution state, and an optional score.
The supported graph annotations remain `[M+H]+` and `[M-H]-`. Unsupported adducts,
polarity conflicts, outside-window cells, and uncomputed graphs do not become
measured zeroes or perfect explanations. No charge alternatives are introduced.

The mass predicate is the original F2 expression:

```text
abs(candidate_mass - annotated_neutral_mass) / annotated_neutral_mass * 1e6 <= 10
```

Missingness uses a fixed set of observations and weights. For known normalized
algorithm outputs q in [0,1], unknown cells contribute the range [0,1]:

```text
lower = sum(weight * known_score)
upper = lower + sum(weight for unknown cells)
```

Only disjoint bounds permit a strict preference on this output scale. For
example, `[0.9, unknown]` gives `[0.45, 0.95]`, which cannot be ordered against
`[0.7, 0.7]`. Averaging only available measurements would falsely favor the first
candidate. Observation IDs, order, normalized weights and objective definition
are checked before comparisons. Masking evidence can widen the bounds, never
create a new strict preference.

These bounds are neither confidence intervals nor probabilities of molecular
identity. A known heuristic score is its achieved output, not an optimality
certificate. The [protocol](PROTOCOL.md) was frozen before the census and pilot;
the [method review](REVIEW.md) explains these distinctions.

## Real metadata census

The census uses 1,280 opened development queries, 165,444 original candidate–query
entries and 8,074 retained measured spectra. The complete rectangular ledger has
1,085,229 cells. It does not add merged encoder views as measurements.

| Metadata measure | Old all-candidate rule | Per-cell rule |
|---|---:|---:|
| Eligible candidate–spectrum cells | 451,974 | 672,870 |
| Spectra with any admitted cells | 3,956 | 5,629 |
| Queries with any admitted cells | 940 | 1,194 |

The **220,896 added cells** are relative to the old metadata rule. The old scored
bank actually contained 451,872 cells over 3,951 spectra: five historical graph
refusals account for the difference of 102 cells. Metadata eligibility does not
make those refusals disappear. All previously scored cells remain eligible.

There are 1,673 partial spectra, compatible with some but not all candidates.
The earlier audit counted 1,677 before explicitly checking polarity; four
`[M-H]-` spectra labeled positive account for the difference. No old common cells
are lost. Five zero-candidate queries admit nothing; an empty `all()` reduction
cannot manufacture availability. There are still 13,498 candidate–query entries
with no eligible spectrum.

These are **possible graph attempts**, not completed explanations. All census
scores remain unknown. The later six-cell pilot stores its method-specific
outputs separately. See [census-results.json](census-results.json) and the
[independent array audit](census-independent-audit.json), which reconstructs the
eligibility arithmetic without calling `build_ledger`.

## Fixed real graph pilot

The rule, declared before scoring, selected the first three qualifying queries
in frozen order, the lowest source-row ID with proper partial support, and the
first two compatible candidates in their original order. Selection was saved
before reading the scoped peak arrays. No answer identity, score, or successful
graph outcome determined selection; refused cases would not be replaced.

| Query / spectrum row | Candidate IDs | Compatible / all candidates | Scores, identical across all three methods |
|---|---|---:|---|
| dev-0001 / 1156496 | 596855, 596856 | 5 / 6 | 0.021193, 0.127029 |
| dev-0003 / 4336 | 145505, 145506 | 45 / 46 | 0.051525, 0.051525 |
| dev-0005 / 5018 | 261540, 261541 | 123 / 124 | 0.145204, 0.117514 |

All six graphs built, with exact cached-fragment mass parity and exact per-peak
coverage-mask parity against the existing baseline. All 18 method runs returned
outputs; MILP certified all six optima. **All six graphs had zero parent edges.**
These cases cannot establish a relationship mechanism advantage, and the first
three qualifying queries are not a representative quality sample.

Every method receives the same graph and objective, with kappa=0.5 and
lambda_m=0.5. Greedy and Voracity each get 100,000 assignment evaluations; MILP
gets 100,000 branch-and-bound nodes and 60 seconds. These are different work
units, not equal CPU budgets. Timings are receipts, not a speed benchmark.

[pilot-results.json](pilot-results.json) contains the results. Its top-level cell
`score_state: unknown` is inherited from the frozen selection; known outputs are
explicitly under `methods.<method>.score_state`. There is no single
method-independent cell score or newly fitted ranking model.

## Tests that detect mechanism removal

The final intact run passed **47 core/integration tests plus 3 pilot-selection
tests**. Isolated source mutations killed **18/18 core mutants and 6/6 bridge
mutants**, with intact suites green before and after. These are actual altered
implementations failing named assertions, not merely tests of a flag.

The planted relationship fixture uses the existing graph solvers: greedy scores
0.85 and Voracity/certified MILP score 0.90. Removing the parent relationship
makes all three score 0.85 and fails the mechanism-sensitive assertion. This is
synthetic graph evidence, not MRR. The bridge also verifies actual solver budget
arguments, graph identity and that ineligible cells never reach the solver.

Other mutants remove per-cell admission, polarity checks, unsupported-adduct
refusals, rectangular alignment, the fixed denominator, scope checks and
conservative preference logic. Zero/perfect imputation and midpoint/lower-only
ranking are explicitly caught. An initially inadequate midpoint-control target
is disclosed in [tdd.json](tdd.json); it was corrected before the final run.

Receipts: [controls.json](controls.json), [bridge-controls.json](bridge-controls.json),
[bridge-results.json](bridge-results.json), [verification-tests.txt](verification-tests.txt)
and [verification-pilot-selection.txt](verification-pilot-selection.txt).

## Reproduction

This is a local research integration with the existing `voracity-casmi26`
checkout, verified public baseline assets and already-opened cleaned cache.
It is not a standalone data distribution. Paths to that checkout/cache are
declared near the top of the runners. Do not substitute fresh measurements or
weaken hash checks when a prerequisite is missing. The prior
[precursor audit](../precursor_consistency_20261207/README.md) documents its cache
and reservation prerequisites.

Use the existing CASMI environment: Python 3.12.10, NumPy 2.4.0, pandas 3.0.1,
SciPy 1.16.3, RDKit 2026.03.3 and PyArrow 23.0.1. The real graph pilot also uses
PyTorch 2.11.0.dev20260108+cu128, Numba 0.68.1 and frozen public helper code. It does
not run encoder inference. From this directory:

```powershell
$py = 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe'
& $py -B -m unittest -v test_compatibility test_synthetic_bridge
& $py -B real_graph_pilot.py --self-test
```

To reproduce mutation evidence and planted solver outputs:

```powershell
& $py -B check_controls.py
& $py -B synthetic_bridge.py --controls
```

Those commands regenerate their named summary receipts. Preserve an audit copy
first if comparing original receipt hashes; durations and log hashes can differ.
The mutation runners edit isolated temporary copies and verify that the intact
sources remain unchanged.

To rebuild the metadata ledger, use a new output directory:

```powershell
& $py -B run_census.py --output local-work/census-replay
```

The runner refuses existing output directories. It checks the prior decisions,
source versions, unchanged baseline and the opened/reserved identity boundary,
then writes the complete aligned manifest and NumPy arrays. It also regenerates
`census-results.json`. The canonical run is `local-work/census-v1/`.

To independently check the saved arrays without invoking the compatibility core
or reading peak measurements:

```powershell
& $py -B audit_census.py
```

This defaults to the canonical bank, reproduces the evidence fields of
`census-independent-audit.json`, and exits nonzero on disagreement. Use
`--bank local-work/census-replay` for a rebuilt ledger or `--output NEW_PATH` to
save an additional receipt; existing receipt paths are refused.

The real pilot deliberately refuses to overwrite `pilot-results.json`. To rerun
without changing the original evidence, copy this package to a new sibling
directory under `research`, rename the copied `pilot-results.json` to
`pilot-results.archived.json`, and run there with a fresh output directory:

```powershell
& $py -B real_graph_pilot.py --manifest local-work/census-v1/manifest.json --output pilot-local-work/replay
```

Keep the copied canonical manifest and arrays available; the pilot verifies their
exact hashes. If rebuilding them, use the unchanged census source/environment
and check the manifest hash below. It verifies the cleaned cache membership
before reading only the three selected opened spectrum rows. It saves selection
and input hashes before graph construction. Graph artifacts, candidate IDs,
mask parity, solver outputs and certificates are retained locally.

Local working directories are ignored by Git, including graph artifacts that
contain prepared peak data. They are not uploaded or included in the notebook.

| Frozen artifact | SHA-256 |
|---|---|
| Protocol | `3ec85cc52a4f3568ba89bdbfbcebc48f7923cf42b14a61934ca8b20e79488443` |
| Compatibility core | `601b9d86241d83b8152413d60f505f5f6f57c58a581f795d11be637e65653ce5` |
| Census manifest | `c975d15483eeca22b7564ff2f5390dad016afb15a1539b1d1f7e5b288ff9fa66` |
| Census arrays | `44d464adbef38a8847642aa770742e16e9ad645922d10b84a51466662ca0bea1` |
| Pilot selection | `159a3c78b052eca76b00e9b2d60010672bbb8d2706276e7b3a5f55dd36157336` |
| Holdout reservation | `a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d` |

## Decision boundary

This stage finishes the compatibility implementation and its bounded feasibility
check. It preserves more potentially usable measurements and protects against
missingness-induced wins. It does not establish chemical validity, new correct
identities, or higher MRR. Historical cohort preparation was identity-aware;
only this stage's compatibility and pilot selection are independent of answer
comparisons. The fresh validation/test measurements remain sealed.

The next ranking experiment would still need a frozen way to use partial
evidence, the same information for all methods, explicit failures, and a strong
baseline. The six real graphs supply no evidence that deeper search helps.
Shadow Clone Jutsu's fingerprint/solver approach remains a deferred comparison
idea; its implementation and proposed manifold-distance interpretation have not
been investigated in this stage.
