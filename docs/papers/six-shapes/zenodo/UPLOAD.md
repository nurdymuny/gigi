# Zenodo review package: The Six Shapes of the Small Room, version 2

The [v1 record](https://zenodo.org/records/24658553) remains published and
unchanged. The package prepared with CERT=0 is for local review only.
No fresh T8 ceiling run, Lean build, or interval-H8 run is implied.

## Rebuild

From the clean H8 paper revision recorded in the generated manifest:

    CERT=0 scripts/make_zenodo_six_shapes.sh OUT_DIR 10.5281/zenodo.24599460 /path/to/python

This verifies the standalone LaTeX, archive path completeness, published
switch gates, exact origin quartic calculation, and the five H8
comparisons against the saved ceiling. It also replays the existing
light checks and regenerates the figure ledger. The tail and low-charge
proofs are not replaced by a numeric scan. CERT=1 is the separate,
fresh T8 release replay and is not part of this review build.

## On Zenodo, only after author approval

1. Open the existing record and choose **New version**. Keep v1 intact.
2. From zenodo-upload/ use six-shapes.pdf, six-shapes-latex.zip,
   six-shapes-code-and-data.zip and MANIFEST.txt.
3. Use version **2** and the metadata in metadata.json; paste the full
   description.html through the description editor's source view.
   These and this guide are form inputs, not deposit payloads.
4. Retain CC BY 4.0 for the manuscript; the software retains the
   PolyForm Noncommercial 1.0.0 license included in the archive. Check
   both declarations and the pinned Git source before any publication.
