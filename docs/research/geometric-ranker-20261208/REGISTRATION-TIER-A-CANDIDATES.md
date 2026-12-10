# Registration: Tier A, expanding the candidate catalog

Bee Rosa Davis · 10 December 2026 · **Registered before any external structure is downloaded, featurised or scored.**

## Why

- **Tier 0** ([results](TIER0-NP-PROXY-RESULTS.md), 83c044d3): when the truth is in the list, B0 ranks unseen
  natural products at MRR 0.555. B0's public score is 0.295, so on the hidden set the truth is often missing from the
  candidate list.
- **The public 0.53-class notebooks** add PubChem, LOTUS, ChEBI, LIPID MAPS and PubChemLite to the same base pool,
  and generate analogs for molecules in no catalog.

Tier A tests the cheapest part of that: a curated catalog expansion, ranked by the unchanged B0.

## The sources

Each is downloaded once. Its URL, version or date, file SHA-256 and licence are recorded in a manifest before it is
used. A source whose licence turns out not to permit this use is dropped and the drop recorded. No source is added
after this registration.

| Source | Content | Expected licence |
| --- | --- | --- |
| **LOTUS** (frozen Zenodo release) | natural products with organism occurrences | CC0 |
| **PubChemLite for Exposomics** (Zenodo) | about 400k exposure- and literature-relevant PubChem compounds | CC BY 4.0 |
| **ChEBI** (complete structures) | curated small molecules of biological interest | CC BY 4.0 |
| **LIPID MAPS LMSD** | lipid structures | to be confirmed at download |

**PubChem in full (106M) is out of scope.** That is Tier B.

## The construction

1. **Standardise each SMILES** with the pool's own `chem.standardize_smiles`. Compute the identity with the pool's
   `canonical_identity` and the key with `chem.score_key`. Drop structures that fail, and drop structures whose
   identity is already in `casmi26-v2-pool`.
2. **Features, made exactly as the pool's:**
   - fingerprints: `chem.raw_fingerprint`, then the pool's `fp_bits` selection, then packed;
   - fragment masses: `frag.fragments_for_smiles` with its defaults;
   - also formula, monoisotopic mass and heavy-atom count.
   
   **Control C1, already run before this registration:** 100 random pool molecules (40 source 2, 40 source 3,
   20 source 1) were rebuilt from SMILES. Fingerprints, fragment masses and keys were identical in 100 of 100. C1 is
   repeated on 1,000 molecules in the build, and must again be identical in all of them.
3. **The extended pool:** the existing pool unchanged (pids 0–710,700), with the new structures appended. They get
   `src` 4 (LOTUS), 5 (PubChemLite), 6 (ChEBI) and 7 (LIPID MAPS); a structure found in several sources takes the
   lowest number. The files and schema are the same as `casmi26-v2-pool`.
4. **The candidate rule, with a burden cap:**
   - the base list is exactly the deployed 10-ppm list from pool sources 1–3, unchanged in content and order;
   - then up to **K = 150** new-source candidates are appended. They must lie within the same 10-ppm window, have an
     identity not already in the list, and are taken in order of increasing |ppm| error (ties by pid).
   
   K is fixed here and is not tuned.

## Tests, in order

- **A1, dilution on development (gate).** B0 as deployed on the 1,280 opened development molecules. Their truths are
  already covered, so new candidates can only act as distractors.
  - **Gate:** MRR@25 with the expanded lists ≥ MRR with the base lists − 0.015.
  - **If it fails, there is no leaderboard probe.** The result is reported, and K is not changed.
- **A2, the natural-product proxy (descriptive).** For the 250 Enveda NP truths:
  - how many have their identity in sources 4–7;
  - how many of those are not in sources 1–2. This is the coverage the new sources would add if source 3 did not
    already hold them.
  - B0 MRR with expanded lists on the 250 (dilution on unseen NPs).
- **A3, one leaderboard probe (if A1 passes).** B0 on the expanded lists, otherwise identical to the deployed B0.
  - The comparison is against B0's **0.295**.
  - One submission, made by me. **The probe is read as the effect of the expansion. It is not a confirmation.**
- **The final selection rule.** The two final submissions are B0, plus the Tier A probe only if it scores above
  0.295. Otherwise both are B0-based versions already scored.

## Execution and data handling

- **The Mac:**
  - downloads and standardises the sources;
  - builds the extended pool and its manifest;
  - runs C1;
  - builds the expanded lists for development and the proxy.
- **The Windows machine:**
  - runs B0 for A1 and A2 against those lists, with the same identity-and-pid equality check as Tier 0;
  - builds the Kaggle notebook variant.
- **Glue code is committed before any scoring run.** The extended pool and all scores stay in the private Drive
  folder and are never committed (this repository is public).
- **I confirm** that the competition's rules permit these external datasets before the probe.
- **No public-notebook code is used.**

## What it is not

- It is not analog generation. Molecules absent from every catalog stay unreachable.
- A gain on the probe would show that coverage was costing points. It would not show which source helped.
- The source attribution in A2 is descriptive.

## Amendment 1 (10 December 2026, after download, before any featurisation or scoring)

Implementation details fixed after reading B0's code and the downloaded files. None of them changes a gate or K.

1. **Licences as recorded at download:**
   - LOTUS v11 (Zenodo 19360665) is **CC BY 4.0**, not CC0 as I first wrote;
   - PubChemLite 3.5.0 (Zenodo 24777699) and ChEBI are CC BY 4.0;
   - LIPID MAPS is used through its CC0 TSV of IDs, InChIKeys and SMILES.
   
   File hashes are in `tier_a_build.py`, and the Zenodo MD5s match.
2. **Merge, not append.** B0 requires a mass-sorted pool and returns candidates in pid order. The new structures are
   therefore merged into mass order, with base rows first at equal mass, and pids renumbered; `pid_v2` keeps each base
   row's old pid. The base content of every list is unchanged; only interleaving and tie order differ. B0 z-scores its
   features across each list, so the new rows also shift the standardised features of base rows. A1 measures exactly
   that.
3. **The cap as code.** `tier_a_rule.py` replaces B0's `mass_candidates`. It keeps every base pid in the window, and at
   most 150 new pids by smallest |ppm| (min over the observed masses; ties by pid). It returns pid order. **Control
   C2:** on the unchanged v2 pool it must equal the deployed function on 2,000 random queries. The Mac, Windows and
   the notebook all import it.
4. **De-duplication against the pool uses the pool's own key** (`chem.score_key`: tautomer-canonical InChIKey14 of
   the standardised, stereo-free SMILES).
   - A cheap pre-filter first drops rows whose source InChIKey14 is already a pool key.
   - Within a list, B0's deployed first-occurrence de-duplication by `canonical_identity` is unchanged.
5. **C1 is extended:** rebuilt fingerprints, fragments, formula and mass must all match on the 1,000-molecule
   sample. A 2,000-row spot check confirms that every base row is bit-identical under its new pid.
6. **To keep transfers small,** the Windows machine gets the new-structure files and the manifest. It rebuilds the
   merged pool with the same merge code, and must match the manifest's hashes before any run.

## Amendment 2 (10 December 2026, after the first build's keying step, before any merge, list or score)

**What went wrong.** The first `ext` stage read LOTUS and LIPID MAPS with their SMILES and InChIKey columns swapped:
`pandas` `usecols` returns columns in file order, and those two files list the InChIKey first. Every LOTUS and LIPID
MAPS row was then "standardised" from an InChIKey string and failed. That is most of the 305,569 failures, and the
reason the first build reported zero new structures from sources 4 and 7. ChEBI and PubChemLite were read correctly.

**The fix.**
- Columns are now selected by name, with assertions that the SMILES and InChIKey columns hold what they should.
- To avoid repeating the hour of correct work, the build first completes `ext` for sources 5 and 6. A new `supp` stage
  then adds sources 4 and 7 under exactly the registered rules: pool-key pre-filter, standardise plus `score_key`,
  pool and cross-source de-duplication with the lowest `src` winning, and identical featurisation.
- A structure already in `ext` from PubChemLite or ChEBI that LOTUS also holds is relabelled `src` 4. Its stored SMILES
  is the 5/6 source's standardised string for the same key, and its features are from that string. This is the only
  difference from a single pass.
- Merge, the controls and the proxy lists run only after `supp`.

**Nothing has been merged, listed or scored.** K, the gates and the sources are unchanged.

## Amendment 3 (10 December 2026, after the build's controls, before any A1 or A2 score)

**Build status.** The merged pool has 1,143,000 molecules (432,299 new: LOTUS 1,898, PubChemLite 373,592, ChEBI
39,600, LIPID MAPS 17,209). C1 passed 1,000/1,000, C2 passed 2,000/2,000, and the merge spot check passed 2,000/2,000.
Hashes are in `MANIFEST-A.json`.

**A2's coverage counts are uninformative by construction.** New-source structures exclude every identity already in
the pool, and every Enveda truth is in the pool. So "truths found in the new sources" is 0 by design. This was a flaw in
my registration. A2 keeps only its dilution part: B0 MRR on the 250 lists with and without the new candidates. The
median list grows from 59 to 102.5 entries, with a median of 21 new candidates per list.

**Where A1 and A2 run.** The development encoder outputs (`pilot-v1/fpnet-predictions.npz`, pinned) are already on the
Mac. Everything after the encoder is NumPy. So both arms of A1 run on the Mac (`tier_a_eval.py`), mirroring
`verify_development.py`, and the 2 GB merged pool never moves. Windows sends two small files:
- the development `spectra.parquet` (pinned SHA-256 `35c97b38…`);
- the frozen encoder outputs for the 250 Enveda queries (`tier_a_np_encoder_windows.py`).

**Which scores.** The primary is **each development query's held-out fold head**: the head trained without that query,
as in the development parity record. This is leakage-safe. The deployed five-head ensemble, whose heads saw these
queries, is reported as descriptive.

**Controls:**
- **C3:** the base arm reproduces every archived development candidate list (pids and identities);
- **C4:** every base identity is present in the expanded list;
- **C5 (for A2):** the base arm reproduces the Tier 0 lists and the five-head `np_b0` scores.

The gate is unchanged: held-out MRR_A ≥ MRR_base − 0.015.
