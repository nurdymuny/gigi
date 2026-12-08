# Ranking-aware Voracity: implementation and verification

Implemented in the Python reference harness. It is not deployed to GIGI's Rust
engine and does not change the existing native least-squares endpoint. This is
the new ranking-objective search described by the bottleneck audit, not a rename
of the older LS implementation or an inherited exact-recovery claim.

## What changed

- **One objective throughout:** single additions, backward deletion, group
  proposals, swaps and final support refits all use the same regularized
  listwise loss. Curvature depends on current candidate probabilities. Quadratic
  estimates only propose moves; actual loss decides acceptance.
- **Stronger zero-change baseline:** the eight-feature evidence model is fitted
  with training-only penalty selection. Three-fold cross-fitting supplies
  correction-training offsets. Separate training-only fits predict external
  development queries. Zero correction preserves those scores exactly.
- **Contrasts before screening:** discover candidate pairs across all 10226
  columns before constructing bounded windows. Retain shared and contrast
  coordinates, all unpaired columns, feature identities and raw-bit footprints.
  Every coordinate remains in the block schedule. Pair discovery is approximate
  and sampled; it does not certify chemical usefulness or all possible pairs.
- **Honest work limits:** record unvisited coordinates, incomplete searches and
  per-window fit counts. The whole-catalog greedy reference is retained and its
  work is charged against V2's allowance. This safeguards completed-reference
  training loss, not external ranking accuracy or a global optimum.

The model mathematics, fixed engineering configuration and limits are in
[the protocol](RANKING_AWARE_PROTOCOL.md) and
[the whole-catalog retention amendment](RANKING_CATALOG_GUARD.md).

## Verification

The repository suite passes **53 tests**, including 14 new ranking contracts.
The source-removal runner records **19 failing checks**, followed by a passing
restored suite. Contrast erasure is checked twice: reconstruction and actual
ranking recovery; these are two gates for the same source mutation.

The checks remove or corrupt the actual implementations of:

- listwise selection (restoring the old squared-margin objective);
- probability-dependent curvature and conditional group geometry;
- group proposals, backward search, swaps and both retention guards;
- actual-loss acceptance rather than trusting a proposal's claimed loss;
- pre-screen pair discovery, retained contrasts and the full catalog;
- feature identity, training-only geometry and cross-fitting;
- baseline offsets, provenance checking and partial-coverage disclosure.

A complementary ranking fixture is a strict local minimum for forward plus
single swaps; group search and backward search recover its planted pair. A
separate fixture folds an anti-correlated pair split across original block
boundaries into a useful single contrast coordinate; the bounded catalog search
recovers its ranking, and erasing the contrast fails the gate. Null, refusal,
finite-difference and worse-proposal controls prevent always-accept/always-refuse
implementations from passing.

Logs, initial red run and source hashes are in `evidence/rank-controls/`.
The initial red run records the missing implementation; the subsequent mutation
logs establish mechanism sensitivity through assertion failures, not import errors.

## Bounded real-data integration check

Used 128 already-opened training molecules and 32 already-opened external
development molecules from the existing split. All 10226 bits entered the
catalog, with **94 pairs** discovered before blocks. All columns remain
scheduled in **1024 blocks** under this deliberately narrow configuration.
Only **two blocks / 20 coordinates** were visited; **10206 remain unvisited**.
This is a software integration check, not the next full accuracy experiment.

The methods share the same baseline, candidates, catalog, first two blocks,
lambda=0.1, sparse budget=2, and maximum 192 fits per window. Dense uses the
same 20 visited coordinates with explicitly greater capacity.

| Method | Engineering MRR@25 on 32 opened queries | Capacity |
|---|---:|---:|
| Stronger eight-feature baseline | 0.906250 | baseline only |
| Ranking-aware forward | 0.890625 | 2 correction coefficients |
| Ranking-aware forward + swaps | 0.890625 | 2 correction coefficients |
| Ranking-aware Voracity | 0.890625 | 2 correction coefficients |
| Dense listwise reference | 0.852604 | 20 correction coefficients |

**No ranking gain was observed in this check.** It has neither the size nor the
coverage to establish comparative accuracy. Corrections were fixed by protocol;
no correction penalty/budget or zero-correction validation choice was tuned on
these 32 external queries. Future full evaluation needs nested correction
selection, including the zero-change baseline, and separate objective,
representation and search comparisons. Do not turn this small score table into
a winner claim or tune the method against its outcomes.

Shared access does not make a truncated, gradient-ordered block schedule
selector-neutral. A full accuracy protocol should also declare an alternative
ordering and compare coverage versus work; otherwise early-block effects can be
mistaken for a search advantage.

The amended V2 executes backward/group/swap routes in the engineering check,
but its retained final support equals forward. Its two windows use 63 and 94
fits including the 20 and 24 fits charged for the complete scheduled greedy
reference; both are below the common 192-fit allowance.

Independent replay without model refitting reproduces every saved external
reciprocal rank and all four model objectives exactly at stored precision.
It verifies cross-fit/tuning membership, source and input hashes, global
feature coverage, common visited coordinates, work accounting and whole-catalog
retention. Reconstruction checks on all visited training coordinates and eight
training rows across the remaining catalog have maximum standardized error
1.42e-14. These are numerical contracts, not evidence of chemical accuracy.

The initial integration run and exact source snapshots remain in
`evidence/rank-integration/`. The final run and independent audit are in
`evidence/rank-integration-v1/`. The second run adds the whole-catalog safeguard;
its cohort and model settings are unchanged. Both score tables are retained.

## Reproduce

Use the repository's existing pinned virtual environment and opened-cohort bit
caches from [the bit-level setup](BIT_LEVEL_REPRODUCTION.md). No new encoder
inference, downloads or fresh-reservation data are needed.

```powershell
./.venv/Scripts/python.exe -m unittest discover -s tests -v
./.venv/Scripts/python.exe scripts/check_rank_controls.py
./.venv/Scripts/python.exe scripts/audit_rank_integration.py
```

`scripts/check_rank_integration.py` runs the frozen engineering check when its
final output does not already exist. It refuses to overwrite completed evidence
or resume with changed source/input hashes. To recompute, use a separate copy of
the repository and archive its integration evidence first; do not delete or
overwrite the original. The independent audit above replays the saved outputs
on the current checkout without fitting new models.

## Source map and readiness

- `casmi/rank_voracity.py`: objective, derivatives, exact support fits and search.
- `casmi/strong_baseline.py`: nested baseline selection, cross-fitting, provenance.
- `casmi/rank_bank.py`: full-feature pair discovery, reversible catalog and blocks.
- `casmi/rank_pipeline.py`: sequential windows, shared budgets and global retention.
- `tests/test_rank_voracity.py`: planted ranking, access, null and leakage gates.
- `scripts/check_rank_controls.py`: disposable source-removal runs.
- `scripts/check_rank_integration.py`: frozen real-data engineering check.
- `scripts/audit_rank_integration.py`: independent score/objective replay.

The new reference capability is implemented and verified. A native port,
deployment, full development CV and confirmatory evaluation are not performed
by this work. The fresh 4096-test and 2048-validation identities remain sealed.
