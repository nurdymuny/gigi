# AN1 amendment 1: restore the registered semantics

Bee Rosa Davis · 11 December 2026

Recorded before correction code or corrected scores, following the [Windows preflight](AN1-WINDOWS-PREFLIGHT.md). The [original registration](REGISTRATION-ANALOG-AN1.md), run 1–3 receipts, private notebook package and preflight remain unchanged. B0 at 0.295 is the standing final submission. The sealed holdout remains closed.

Only three semantics are restored:

1. Parent selection uses the mean of merged-view logits, cast to float64 before averaging, exactly as R1 `run.py` lines 137–148 on `feat/blind-relative-retrieval`. Single views are not substituted.
2. Analog-generation masses use R1 `neutral_masses`, including unknown-adduct, unknown-polarity, polarity-mismatch and invalid-mass exclusions and their counts. Charge and multiplicity follow the same adduct table. B0's own baseline evidence path is unchanged.
3. Each arm generates independently: arm (i) against base minus truth, arm (ii) against the full base. Each applies the 50-product cap to its own eligible sequence; a capped product list is never reused across arms. The shared generator has no truth argument.

The seven operations/SMARTS, top five parents per operation, parent/operation/site ordering, inclusive 10 ppm rule, 50-product cap, all 250 Tier 0 queries, library `src == 1` minus the entire NP fold, frozen encoder and unchanged five-head B0 ranking remain fixed. No tuning is permitted.

The decision thresholds remain generation recall >= 5%, arm (i) MRR@25 >= 0.02, and arm (i) MRR > absolute arm (ii) MRR change. C0 must reproduce `0.5550056171279701` (absolute numerical tolerance `1e-12`) and the cached per-query B0 ranks. The 10,000 query-bootstrap draws, seed 20261210, and 95% percentile intervals retain the original evaluator's sequential draw order: all arm-(i) draws, then all arm-(ii) difference draws.

Commit a shared generator, evaluator/notebook adapters and planted tests before real scoring. Mutation tests must fail by assertion when merged-view selection, polarity rejection, or independent arm generation is removed. Preserve every run in a new output directory and refuse overwrites. The chosen encoder export is the verified `np_encoder.npz` with SHA-256 beginning `7043bd60`; record its full hash before scoring. No encoder fitting or new inference is needed for the development replay.

Only if the corrected gate passes, compare every query's evaluator arm (ii) with notebook output on the same cached inputs. Ordered product identities and final candidate identities must match exactly before numerical comparisons. Compare raw eight features, standardized eight features, baseline offsets and final scores with `rtol=1e-10, atol=1e-10`, no NaN equality; rankings must match exactly. This tolerance is declared before comparison and cannot be relaxed to pass. A mismatch stops progression, not triggers a parameter search.

Only after both gate and parity pass, build a new private notebook with the shared module and private 265-key exclusion file. Record hashes; keep all nine B0 files byte-identical. Run privately with GPU on, internet off and B0's four datasets. Validate the completed output and submit exactly one AN1 probe. A public score above 0.295 is required to replace B0 as final; otherwise B0 remains final. No identities, spectra, labels or per-query results go into public git.

The corrected result will be recorded in `ANALOG-AN1-CORRECTED-RESULTS.md` whichever way the gate goes. The previously opened NP cohort provides development evidence, not fresh confirmation.
