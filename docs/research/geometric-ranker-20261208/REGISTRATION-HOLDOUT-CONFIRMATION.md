# Registration: confirming H3 on the sealed fresh test set

Bee Rosa Davis · 9 December 2026 · **Registered before any reserved spectrum, candidate list or answer is read.**

H3 (likely-fragment weighting) was supported on development, with MRR 0.401 → 0.487
([`RESULT-LIKELY-FRAGMENTS.md`](RESULT-LIKELY-FRAGMENTS.md)). This registration confirms it, once, on data no part
of the method has seen.

## The confirmation set

**The fresh test reservation.** These are the 4,096 identities with role `test` in
`casmi/evidence/bit-holdout/reservation.csv` (SHA-256 `a875859b…e34e9d`, seed 2026120601). Their measurements have
never been read in this project. The 2,048 fresh validation identities stay sealed for later work. The 47,357-identity
train pool is not used.

## The frozen method

Code is frozen at the commit that adds the pipeline below and passes its gates. Nothing in the scorer changes.

1. **Spectra.**
   - All of a molecule's rows in the competition's `train.parquet` are taken in source order, and the frozen
     eight-per-ionisation-mode rule is applied (`fragment_graph.baseline_rows`).
   - Only `[M+H]+` and `[M-H]-` rows are kept. Peaks are `fpnet.prep_peaks` output.
   - The precursor is each row's own m/z.
   - This replaces development's F2 "common spectra" mask, which depended on the retired graph builder's limits for
     every candidate.
2. **Candidates.** The repository's own rule (`scripts/candidate_features.calculate`):
   - pool molecules within 10 ppm of any selected row's neutral mass (`chem.neutral_mass`, `ranking.mass_candidates`);
   - de-duplicated by identity (`ranking.canonical_identity`), keeping the first in pool order.
   - The truth is the candidate whose identity equals the query key.
3. **The score.** M5 is exact transport (`tlb_arm.score`, $\alpha=0$) with likely-fragment class weights and
   $\gamma=0.5$, the value chosen on all five development folds. M0 is the same score with uniform weights.
4. **The fragment model.** The declared logistic model of H3, refitted once on all 1,280 development identities' true
   molecules, by the same features, labels, penalty and optimiser. Its spectra come from step 1. The coefficients are
   committed before any reserved spectrum is read.

## Gates before opening

- **C1, candidate parity.** On the 1,280 development queries, step 2 must reproduce the frozen `groups.json` pids and
  candidate keys exactly.
- **C2, peak parity.** On every development spectrum that F3 used, step 1 must reproduce its prepared peaks exactly.
- **C3, development replay (reported, not a gate on H3).** M0 and M5, with $\gamma=0.5$ and the five fold models of
  H3, are recomputed on development with step 1's spectra. This reports how much the input change moves the
  development result.
- **C4, sealing.** The builder reads reserved rows only after C1 and C2 pass and the fitted coefficients are
  committed. Validation-role identities are never read.

## The test (one look)

**H3-confirm.** $\mathrm{MRR}@25(\mathrm{M5})>\mathrm{MRR}@25(\mathrm{M0})$ on the fresh test set, using a paired
query bootstrap (10,000 resamples, seed 20261209). It is **supported** only if the one-sided 97.5% bound is above 0
**and** improved queries outnumber worsened ones.

Reported regardless:
- both MRRs, the counts, the queries without spectra or without the true molecule, and the size-bias control;
- MRR on the queries with at least one usable spectrum (descriptive).

**One look.** The confirmation set is scored once. If a bug is found after scoring, the corrected run is reported
beside the original, never in place of it.
