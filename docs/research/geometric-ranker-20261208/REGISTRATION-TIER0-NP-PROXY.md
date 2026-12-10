# Registration: Tier 0, a hidden-like proxy on the Enveda NP examples

Bee Rosa Davis · 10 December 2026 · **Registered before any proxy score is computed.** It follows the M5 v2 public
score (0.186 against B0's 0.295) and the reading of the two public 0.53-class notebooks, which treat many hidden
molecules as novel natural products.

## Why this set

`train.parquet` rows with `ingest_lib == 'enveda-np-examples'`: 1,184 spectra of 250 identities. These are the closest
labelled data to the hidden test.

**Every part of both channels was fitted without these identities:**
- **B0's encoder.** `fold-safe/make_split.py` holds out "every NP-example structure ('np')", and all 250 identities are
  in the `np` fold.
- **B0's eight-feature heads** were fitted on the 1,280 development molecules. None of the 250 is among them.
- **M5's fragment model** (`confirm-model.json`) was fitted on the same development molecules.
- **Neither sealed set is involved:** none of the 250 is in the reservation.

## What is computed

- **Queries:** the 250 identities, using only their `enveda-np-examples` rows, with B0's row rule (the first eight per
  ionisation mode, in source order).
- **Candidates:** the deployed rule. The 10-ppm union over neutral masses on `casmi26-v2-pool`, with
  canonical-identity de-duplication.
- **Coverage:** the truth is in the list, reported by pool source (1 training, 2 COCONUT, 3 the third source).
- **Channels on the same lists:**
  - **N:** the frozen B0 five-head ensemble, exactly as deployed;
  - **G:** M5 with the confirmation model, exactly as deployed;
  - **the registered fusion:** `gn_fusion.order` with the frozen temperatures and $w_G=0.186/(0.186+0.295)$, unchanged.
- **The metric:** MRR@25 with missing truths and empty lists as zero; also conditional on coverage; and the paired
  differences from N alone, with a paired query bootstrap (10,000 resamples, seed 20261210).
- **Class proxy (descriptive):** coverage and MRR split by whether the truth's own catalog entry comes from source 3.

## What it is for, and what it cannot do

- **It is for:**
  - a coverage-versus-ranking decomposition on hidden-like molecules;
  - which channel ranks better there;
  - whether the registered fusion helps or hurts there.

  These inform the final selections and Tier A.
- **No weight, temperature or rule is tuned on it.** The fusion uses the parameters fixed before the M5 score was
  known. A result that favours a different weight is reported, not adopted.
- **It is 250 molecules.** Intervals will be wide.
- **The Enveda examples are in the catalog** (233 of the 250 through source 3), so coverage here does not estimate
  hidden coverage. It is the conditional ranking that transfers.

## Execution

M5 and the candidate lists are computed on the Mac. B0 needs the encoder (torch), which runs on the Windows machine
that already executes B0. Both use the same exported candidate lists, bound by hash. The fused ranking is computed
from the two aligned score sets by the shared `gn_fusion` module.
