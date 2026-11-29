# Uploading *The Six Shapes of the Small Room* to Zenodo

**Published 29 November 2026: [doi:10.5281/zenodo.24658553](https://doi.org/10.5281/zenodo.24658553).** Built from tag
`six-shapes-v1` (commit `d7a266e`) with the certificate replay; package hashes in `MANIFEST.txt`. The steps below
are kept as the record of how it was made.

## 1. Build and verify
```
CERT=1 scripts/make_zenodo_six_shapes.sh ~/Desktop/zenodo-six-shapes "" /path/to/python
```
The builder makes the PDF, both archives and `MANIFEST.txt`, then checks from empty folders that:
- the LaTeX compiles;
- the exact (M) check passes;
- the origin Fock check passes;
- the prefactor enclosure and finite-coupling arithmetic replay;
- all figures and the Appendix E values regenerate;
- with `CERT=1`, the five registered certified ceilings reproduce or improve (about 35 minutes).

Pass the verified version DOI of *The Lowest Note* as the second argument: it is public as
`10.5281/zenodo.24599460`.
Otherwise leave that argument empty; the related-work field is omitted, not filled with a placeholder.
Upload only after the `CERT=1` build ends with `built:`, produces a fresh manifest,
and writes `RELEASE_CHECKS_PASSED` in `BUILD_STATUS.txt`.
Tag the exact reviewed source revision `six-shapes-v1` and push that tag before making the
record public; the supplement metadata links to it.

## 2. On Zenodo
1. **New upload.** Under DOI, let Zenodo reserve one (or leave it to assign at publication).
2. Upload the four files in `zenodo-upload/`: `six-shapes.pdf`, `six-shapes-latex.zip`,
   `six-shapes-code-and-data.zip`, `MANIFEST.txt`.
3. **Title:** *The Six Shapes of the Small Room: The Chern–Simons Superpotential, Helike, and the Breathing
   Competitor*.
4. **Description:** paste `description.html` through the editor's **Source code** button.
5. **Creator:** Davis, Bee Rosa; affiliation **Davis Geometric**; ORCID 0009-0009-8034-4308.
6. **Keywords, notes, related works:** from `metadata.json`.
   - *References:* By Enough and the Floor theorem.
   - *Is part of:* The Lowest Note, only if you passed its verified DOI to the builder.
   - *Is supplemented by:* the `six-shapes-v1` tag.
7. **Resource type:** Publication → Preprint. **Version:** 1. For the
   [mixed-license deposit](https://help.zenodo.org/docs/deposit/describe-records/licenses/),
   use CC BY 4.0 for the manuscript and declare the existing PolyForm Noncommercial 1.0.0
   license for the repository software separately. The archive includes its `LICENSE`; the
   draft `metadata.json`'s single license field is the manuscript license, not a software relicense.
   Publish only after checking both declarations in the deposit preview.

## 3. After publishing
- Record the DOI at the top of this file.
- Add it to *The Lowest Note*'s related works (an Edit, not a new version).
