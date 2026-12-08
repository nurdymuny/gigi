# Precursor consistency and measurement availability

Bee Rosa Davis — 7 December 2026

This is a diagnostic follow-up to the frozen B0 submission, not a new submitted
model. The charge lead was noticed retrospectively in development case
`dev-0283`. Its known structure is numerically consistent with a doubly charged
ion, while the supplied annotation names a singly charged ion. That observation
motivates this audit but cannot itself supply a deployment charge assignment.

## Boundaries

- Use only the existing opened 1,280-query development cohort, its cleaned
  spectrum cache, original candidate catalog, and saved audit receipts.
- Verify input hashes, cohort membership and disjointness from the existing
  6,144-molecule reservation before reading measurement columns.
- Do not read the original full-training measurements, previously excluded
  spectra, fresh validation/test measurements or Kaggle evaluation inputs.
- Keep the submitted notebook, encoder, ranking heads, preprocessing and
  candidate policy unchanged. No new submission or model fitting is part of
  this diagnostic.
- The measured cache contains MS2 arrays, not an MS1 precursor isotope envelope.
  MS2 fragment spacing or peaks above precursor m/z cannot independently certify
  the precursor's charge. Missing MS1 evidence stays explicitly unavailable.

## Declared measurements

First generate query diagnostics using measured fields only; write and hash
those decisions before joining any answer identities or candidate truth masks.
Opaque query indices and source-row IDs serve only as record identifiers. Use
the baseline's first eight rows per exact polarity, in source-row order. Also
count all eligible opened rows so losses at this view cap remain visible.

1. Check each supplied adduct against its polarity and independently verify
   neutral-mass arithmetic, M = (abs(z) * precursor_mz - delta) / n_M.
   Unknown annotations or invalid measurements produce named unresolved states.
2. Record distinct (precursor_mz, adduct, polarity) observations. Repeating the
   same observation at several collision energies does not create independent
   charge corroboration. Quantify neutral-mass spread and whether all annotated
   mass windows share an intersection. Each window uses the original 10-ppm
   tolerance; two estimates need not be within 10 ppm of one another for their
   two windows to overlap. A conflict flag never chooses a replacement adduct.
3. Reproduce the encoder's precursor_mz + 2 cutoff exactly and measure the
   number and positive-intensity fraction it removes. Keep this separate from
   intensity-floor and top-160 losses. Positive intensity above this cutoff is
   a review flag, not proof of multiply charged precursor or useful signal.
4. Examine availability from saved exclusion records and F3 eligibility rules.
   Do not restore spectra removed by the cross-identity overlap safeguard.
   Distinguish absent data, intentional exclusions and unsupported feature paths.

## One bounded charge-hypothesis probe

This is an exploratory recall/cost diagnostic, not a validated correction.
Apply the same rule to every opened query, without consulting its answer:

- Preserve every original candidate and original annotated mass.
- For a polarity-consistent `[M+H]+` row, additionally consider `[M+2H]2+`.
  For a polarity-consistent `[M-H]-` row, additionally consider `[M-2H]2-`.
- Do not reinterpret other adducts, add a charge-three branch, widen any mass
  window, or choose a charge by counting catalog matches.
- Retrieve additional candidates within the same inclusive 10-ppm windows.
  Union these hypotheses with the original candidate list and retain provenance.
  Both charge interpretations remain unconfirmed.
- Only after decisions are saved, join the already-opened labels to measure
  candidate recall, additions, empty lists and catalog-comparison workload.
  Report added distractors and changes among formerly covered queries, not only
  successful missing-answer examples. Preserve exact identity deduplication.
- No new ranking score, MRR improvement or hidden-data benefit follows from
  increased answer availability. A larger list may make ranking worse.

The charge-two branch is deliberately narrow because it is the existing lead.
Its performance on this repeatedly studied cohort is development evidence and
cannot confirm generalization. There is no tuning grid or second fallback rule
in this audit. Any later rule needs its own declared comparison.

## Controls and decision

Write tests before the diagnostic core. Require a positive planted charge-two
mass calculation, negative invalid/polarity/adduct cases, unchanged original
hypotheses, duplicate-view invariance, correct mass-window intersection and
exact cutoff-boundary behavior. Remove each mechanism in isolated source copies;
the intended assertion must fail, then pass on the restored source. A diagnostic
that always refuses or always flags is insufficient.

Proceed toward a ranking experiment only if a measured-input policy can retain
useful additional evidence at a defensible cost. If charge cannot be established
from available measurements, retain uncertainty and specify the missing evidence.
Any later retrieval/representation change must be supplied identically to greedy,
Voracity and the reference ranker. Candidate-retrieval gains cannot be attributed
to Voracity's search.
