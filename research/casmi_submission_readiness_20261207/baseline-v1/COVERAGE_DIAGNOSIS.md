# Where development candidate coverage is lost

7 December 2026. This is a retrospective diagnosis of the **already-opened
1,280-molecule development cohort**, not a new model experiment or a change to
the frozen submission baseline. The fresh holdout remains sealed. No official
test spectra, raw full-training archive or previously excluded peak arrays were
read. Only existing precursor/adduct metadata, stored candidate lists and
permitted structure/identity tables were used.

**All fourteen missing answers are already in the candidate catalog.** Twelve
are excluded by the measured-mass retrieval window; two have no surviving
measured rows in the opened cache. Adding more structures to the catalog does
not address these fourteen failures.

The fixed public-baseline precedent of retrying **30 ppm only when the 10-ppm
list is empty** recovers no additional correct answers here. It adds one wrong
candidate to one empty list. It therefore does not resolve this package's
empty-list submission issue.

## Results

| Quantity | Existing 10-ppm lists | Diagnostic 30-ppm empty-only retry |
|---|---:|---:|
| Scored development molecules | 1,280 | 1,280 |
| Correct identity in candidate list | 1,266 (98.90625%) | 1,266 (98.90625%) |
| Empty candidate lists | 5 | 4 |
| Candidate entries | 165,444 | 165,445 |
| Existing nonempty lists left exactly unchanged | — | 1,275 / 1,275 |

There are five empty lists: two have no opened measurements, and three have
measured-mass discrepancies. The 30-ppm rule adds one candidate to `dev-0071`,
whose catalog answer lies about 35.38 ppm from its closest retained neutral-mass
estimate. That new candidate is not the answer. The other four lists stay empty.

No encoder inference, new features, fitting or ranking scores were computed.
Candidate recall is an availability measure, not an MRR gain. The diagnostic
does not establish a hidden-test coverage rate.

## Fourteen missing-answer cases

The opaque identifiers retain the current development ordering. No structures
or answer identities are included below. Every row has a verified matching
catalog structure under the existing official identity cache/canonicalizer.
The mass error is the minimum absolute difference between a catalog witness's
mass and the retained measured neutral masses, divided by the measured neutral
mass and multiplied by one million.

| Development ID | Retained measured rows | Candidates at 10 ppm | Candidates after fixed retry | Closest catalog-mass error (ppm) |
|---|---:|---:|---:|---:|
| `dev-0071` | 8 | 0 | 1 | 35.3787 |
| `dev-0171` | 0 | 0 | 0 | unavailable |
| `dev-0240` | 1 | 70 | 70 | 22.1681 |
| `dev-0283` | 1 | 52 | 52 | 999,999.7541 |
| `dev-0294` | 0 | 0 | 0 | unavailable |
| `dev-0329` | 1 | 25 | 25 | 275,941.7836 |
| `dev-0391` | 2 | 0 | 0 | 8,446.3123 |
| `dev-0459` | 2 | 47 | 47 | 366,984.9937 |
| `dev-0489` | 1 | 4 | 4 | 667.0495 |
| `dev-0564` | 1 | 1 | 1 | 17.1326 |
| `dev-0756` | 8 | 0 | 0 | 7,898.3862 |
| `dev-0955` | 2 | 10 | 10 | 2,010.6477 |
| `dev-0962` | 1 | 3 | 3 | 38.2508 |
| `dev-1195` | 8 | 25 | 25 | 18.1697 |

All twelve cases with retained measurements use recognized adduct strings and
yield finite positive neutral-mass estimates. Recognized does not establish
that an adduct annotation is chemically correct. These discrepancies do not
identify a unique cause: calibration, charge/adduct annotation, precursor
selection or catalog chemistry can require different remedies. The large
discrepancies should not be treated as ordinary instrument noise or repaired
with an arbitrarily wide window.

Three answers have a catalog witness between 10 and 30 ppm, but **their original
lists are nonempty**. The declared empty-only retry leaves those lists unchanged.
This is a useful limitation of an empty-list trigger; it is not permission to
select a new threshold after seeing these labels.

## Bounded metadata follow-up

The additive `coverage-metadata-followup.json` independently checks the twelve
known catalog witnesses against RDKit and the official identity canonicalizer.
All are connected neutral structures; their stored formulas and exact masses
match RDKit. Independent adduct arithmetic agrees within 1e-7 Da. No general
mass-calculation, salt-component or charge-parser defect was found in these
checked records.

One specific ambiguity deserves investigation. For `dev-0283`, the supplied
`[M+H]+` annotation gives the roughly one-million-ppm discrepancy above. Treating
that same measured precursor as `[M+2H]2+` instead is consistent with the known
structure to 0.123 ppm. This is a retrospective numerical clue, not a confirmed
charge assignment: isotope spacing and fragmentation evidence were not checked,
and no annotation or retrieval result was changed. A future correction must
infer charge from available measurements rather than select it using the answer.

Other discrepancies remain unresolved. In `dev-0459`, positive and negative
annotations imply neutral masses agreeing within 1.175 ppm near 428.1105 Da,
while the known catalog structure has mass 585.2210 Da. This is not explained
by a simple stored-mass error. The available metadata alone cannot establish
whether the measurement-to-structure association is correct.

The reported closest masses cover every verified raw-key or exact cached-SMILES
witness (one per case). They are not certified minima across every differently
written canonical-equivalent entry in the full catalog; exhaustive
canonicalization was not performed. These are diagnostic observations only:
no peak arrays, new inference, fitted model or holdout measurements were used.

## What this suggests changing next

1. Keep the strict baseline candidate policy and its original receipts intact.
   The notebook must expose empty lists as a coverage failure until a declared
   measured-input fallback can produce valid hypotheses. Arbitrary padding or
   an invalid abstention string would conceal the failure.
2. Diagnose precursor and adduct consistency before buying a larger candidate
   catalog. Any correction must use measured inputs and training/development
   calibration, never the unknown answer's mass. Apply the same rule to every
   ranker and test whether additional true candidates outweigh new distractors.
3. Treat the two zero-row cases separately. There is no measured precursor to
   widen in this opened cache. This diagnostic did not restore measurements
   rejected by the earlier peak-overlap audit and does not attribute the missing
   rows to a particular original-record problem.
4. Keep fragment availability separate from candidate recall. The F3 study has
   940 queries with common fragment measurements and 340 exact baseline
   fallbacks. Extending supported adducts or resolving common-spectrum
   eligibility may improve feature availability without changing candidate
   membership. That is a different experiment.

These local observations do not prove that the catalog will cover Kaggle's
hidden natural products. An official baseline score and an independent,
catalog-disjoint development design answer different questions; neither should
be replaced with an optimistic extrapolation from 98.9% here.

## Reproduction and controls

Run the local diagnostic from this directory:

```powershell
& 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe' -B diagnose_coverage.py
```

`coverage-diagnosis.json` binds source and input hashes and contains the exact
opaque-case results. The script checks the original cohort, reservation hash,
disjoint identities, metadata-only column allowlist, retained per-polarity view
counts, sorted catalog masses and original empty-list status. For each original
empty list it independently checks both windows with direct inequalities against
the complete mass array, in addition to the search-sorted retrieval function.

Four planted checks cover unchanged nonempty lists, a candidate available only
at 30 ppm, absent usable masses and a candidate beyond 30 ppm. Three isolated
copies remove the empty-only gate, remove expansion and remove the upper bound;
each must fail the appropriate planted assertion, and the restored function must
pass. These controls validate this diagnostic's policy implementation; they are
not a claim that broader retrieval improves chemistry or ranking.

The 30-ppm policy was taken from the existing public analog baseline before
examining these outcomes; see `ASSET_AUDIT.md`. It was not adopted in the adapter.
Catalog presence is supported by positive structure witnesses. No expensive
full-catalog canonicalization was used to prove absence; no such proof is needed
because all fourteen missing cases have a witness.
