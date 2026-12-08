# Where the measurements become unavailable

Bee Rosa Davis · 7 December 2026

The 340 F3 baseline fallbacks mostly reflect limits of the relationship model's eligibility rules, rather than absent spectra. Of the 1,280 opened development queries, 1,278 have surviving measured rows. The relationship feature bank uses 940 queries. The remaining 340 consist of 335 queries excluded by its adduct/precursor rules, three measured queries with no retrieved candidates, and two with no surviving measurements.

This is an additive metadata audit. It does not change candidate retrieval, the 10 ppm window, graph rules, rankings, the official notebook, or any frozen experiment. No peak arrays, original full-training measurements, previously excluded measurements, fresh holdout measurements, or Kaggle inference inputs were opened. The only fresh-holdout access was the existing reservation table, for its hash and identity-disjointness check.

The reproducible evidence is [availability-audit.json](availability-audit.json), produced by [availability_audit.py](availability_audit.py). It contains input/source hashes, all 1,280 opaque query-level availability records, metadata reconciliation, and the limits of each inference.

## The two zero-row cases

| Opened query | Public catalog `n_spec` | Surviving cached rows | Encoder views | Candidates |
|---|---:|---:|---:|---:|
| `dev-0171` | 5 | 0 | 0 | 0 |
| `dev-0294` | 6 | 0 | 0 | 0 |

Each has exactly one matching structure member in the saved cohort. Both had the legacy role `train`; those legacy roles describe the original experiment, and all 1,280 queries are now opened development data. They are not members of the fresh sealed reservation. They remain in the evaluation denominator.

The public structure catalog provides an additional count ledger. Its `sid` and raw identity match every saved cohort member. Summing its `n_spec` values across the cohort gives **10,728**, exactly the selected-row count in the original overlap audit. Subtracting surviving rows query by query produces no negative deficits; the deficits occur in 14 queries and total **50**, exactly the original removal count. The two zero-row queries account for 5 and 6 of these deficits.

That supports the interpretation that all five and all six measurements were removed by the overlap safeguard, conditional on the catalog counts describing the extraction source. It is **metadata reconciliation, not an independent replay of the missing row-level exclusion ledger**. The old receipt does not save per-query pre-exclusion counts, removed row IDs, conflicting peak hashes, or counterpart identities. We therefore cannot name the conflicting records or establish whether a particular conflict was against a pretraining record, another held-out identity, or an unmapped raw identity. The measurements should not be described simply as never having existed, and they should not be silently restored.

The extraction code hashes the exact sorted float64 peak coordinates and intensities, and removes selected rows when the same digest is associated with a different official identity. This is an **identity-aware contamination/ambiguity safeguard**. It is not a decision made by Voracity or by a ranking result. The lookup uses `mapping.get(...)`, so an unmapped comparison identity can also trigger a conflict; the aggregate receipt does not distinguish that case. See [the extraction and exclusion rule](C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/scripts/build_rank_features.py:52) and [the peak digest](C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/peaks.py:6).

## From available spectra to a common relationship bank

| Stage | Spectra remaining | What changes |
|---|---:|---|
| Selected cohort measurements, saved overlap receipt | 10,728 | Before overlap exclusion |
| Surviving cached measurements | 10,678 | 50 cross-identity digest exclusions |
| Frozen first-eight-per-ion-mode selection | 8,074 | 2,604 extra surviving rows are outside the frozen view budget |
| Supported adduct, candidate, precursor and recorded peak-validity stage | 3,956 | 4,118 eligibility exclusions |
| Common graph bank | 3,951 | Five graph-stage refusals |

The 2,604 rows omitted by the first-eight rule remain in the opened cache. This audit read their five permitted metadata fields only; it did not inspect or reintroduce their peaks. The rule is source-order selection within ionization mode, not a ranking-quality or answer-dependent selection. See [baseline_rows](C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/fragment_graph.py:143).

The saved first-failure reasons for the 4,123 rows outside the final common bank are:

| First recorded reason | Spectra |
|---|---:|
| Relationship model does not support the annotated adduct | 2,405 |
| Not every candidate agrees with that spectrum's neutral precursor mass within 10 ppm | 1,695 |
| No retrieved candidates | 18 |
| Explanation-node limit | 2 |
| No usable peaks after the frozen preparation | 3 |

These counts are exclusive first failures, not counts of every possible defect. For example, unsupported adduct is checked before candidate availability. The metadata stages were independently reconstructed exactly from the saved candidate IDs and permitted precursor/adduct fields. The five graph-stage decisions were verified against their existing receipts; their peak calculations were not rerun. They remove spectra from four queries but cause **no additional whole-query fallback**.

The relationship graph currently admits only `[M+H]+` and `[M-H]-`. The excluded annotations include 902 `[2M+Na]+`, 435 `[2M+H]+`, 367 `[M+CH2O2-H]-`, 265 `[2M-H]-`, 112 `[M+Na]+`, 93 `[M+NH4]+`, and three explicitly annotated `[M+2H]2+` spectra, among others. These are unsupported by this graph model; that is not evidence that their measurements are invalid. The complete annotation counts are in the receipt.

## The important precursor distinction: any versus all

Candidate retrieval forms a union over each retained measurement's mass window. In notation, if the derived neutral masses are \(m_s\) and candidate masses are \(M_c\), its set is approximately

\[
 C=\bigcup_s\{c:10^6|M_c-m_s|/m_s\leq10\}.
\]

The common-spectrum relationship rule then asks a different question for each individual spectrum:

\[
 \operatorname{eligible}(s)\quad\Longrightarrow\quad
 \forall c\in C,\quad10^6|M_c-m_s|/m_s\leq10.
\]

See [mass_candidates](C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/ranking.py:82), [the all-candidate test](C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/f2_fragment_graph.py:19), and [its position in the eligibility sequence](C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/scripts/build_fragment_f2.py:47).

**Of the 1,695 rows rejected by this second rule, 1,677 still match at least one candidate inside the unchanged 10 ppm window. Only 18 match none.** The 1,677 are therefore not simply missing measurements or failed mass retrievals. They fail a deliberate, stricter requirement for a shared relationship model over the complete candidate union. Small differences across measured precursors can create a union that no individual spectrum supports in full; a wildly incorrect precursor is not required. This audit does not assign a physical cause to those differences.

The exclusive query-level fallback breakdown is:

| Reason pattern across a query's retained spectra | Queries |
|---|---:|
| Both unsupported-adduct and all-candidate precursor failures | 207 |
| All-candidate precursor failures only | 48 |
| Unsupported-adduct failures only | 80 |
| Measured, but no retrieved candidates | 3 |
| No surviving measured rows | 2 |
| **Total baseline fallback** | **340** |

Neither candidate mass consistency nor adduct eligibility looks up which candidate is the correct answer. These eligibility decisions are independent of the true-candidate label and ranking outcome. They nevertheless inherit a cohort and earlier overlap safeguard built using identity labels. It would be incorrect to call the whole data preparation process label-blind.

F3 reused the F2 common indices exactly for every query. No new eligibility choice was introduced by the richer relationship or collision-energy representation. For all methods, unavailable queries preserve the same baseline scores; the existing independent ranking audit verifies that behavior. See [F3 common-index reuse](../fragment_f3_20261207/build_bank.py:100), [fallback implementation](../fragment_f3_20261207/run_ranking.py:99), and [the completed ranking audit](../fragment_f3_20261207/energy-v2/evidence-replay-v2/audit.json).

## Collision energy is a separate availability limit

Of the 3,951 common spectra, 2,542 have a single usable actual-energy value, 961 have mixed-energy vectors, and 448 have no usable energy value. The corrected energy bank uses 2,458 spectra for within-stratum slopes, covering 734 queries, with zero unknown-stratum slope samples. Mixed or missing energy does **not** remove the whole query or its mean/variation evidence. It limits the slope block. The remaining 84 single-energy spectra do not enter eligible slope calculations; this audit relies on the existing energy receipt and does not attempt a new per-spectrum energy diagnosis.

These numbers come from the corrected [energy-v2 audit](../fragment_f3_20261207/energy-v2/energy-audit.json). The earlier rejected bank's zero-known-energy count came from an array-decoding bug and must not be interpreted as missing measurements. Its correction occurred before the F3 ranking fits.

## What to change next, without rewriting the result

The most immediate engineering fix is an exclusion ledger for future cohort preparation: per-query counts before and after exclusion, opaque removed-row IDs, conflict digests and reason codes, plus whether a conflicting identity was mapped. That would make the two zero-row cases directly explainable without reopening excluded peaks. This audit alone cannot reconstruct those witnesses.

The larger method question is whether the relationship model can admit more of the **already measured** evidence while retaining comparable scores across candidates. The 1,677 any-but-not-all mass matches make that worth specifying. Simply changing `all` to `any` would change the scientific contract: some candidates would then be evaluated under unsupported precursor relationships. A replacement needs explicit candidate/spectrum compatibility, honest unavailable-versus-zero semantics, and common scoring denominators or an otherwise justified likelihood. Greedy, Voracity and MILP must receive the same resulting measurements, graph definitions and budgets. Its mechanism tests should include a candidate-union case that the present `all` rule rejects, a truly incompatible precursor that must remain refused, and a missingness fixture that cannot become favorable evidence.

Broader adduct and charge support is a separate chemistry extension. It should be validated with declared ion stoichiometry and charge before using those extra spectra for relationship scoring. No widening of the mass window, automatic charge correction, restoring excluded peaks, or new ranking experiment was performed here. None of these availability counts proves that admitting more data will improve MRR.

## Reproduce this audit

From the GIGI checkout in PowerShell, with the existing CASMI environment and local receipts:

```powershell
& 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe' -B `
  'C:/Users/nurdm/OneDrive/Documents/gigi/research/precursor_consistency_20261207/availability_audit.py'
```

The script writes only its additive receipt. It checks the frozen group/census/source hashes, reservation disjointness, all retained row counts, every metadata-stage first reason, all F2-to-F3 common indices, and the catalog count reconciliation. It reads only five columns from the surviving spectrum cache, one mass column from the public candidate catalog, and four metadata columns for the existing cohort's public structure records. The spectrum file is not rehashed in full; its historical whole-file hash is quoted from the existing receipt, and the metadata actually read receives its own hash. No new accuracy estimate is produced.
