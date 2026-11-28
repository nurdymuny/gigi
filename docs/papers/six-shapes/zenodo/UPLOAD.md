# Uploading *The Six Shapes of the Small Room* to Zenodo

This is a **new record**: the paper has not been posted before.

## 1. Build and verify
```
git tag six-shapes-v1 && git push origin six-shapes-v1        # the description and metadata link to this tag
CERT=1 scripts/make_zenodo_six_shapes.sh ~/Desktop/zenodo-six-shapes 10.5281/zenodo.LOWESTNOTE /path/to/python
```
The builder makes the PDF, both archives and `MANIFEST.txt`, then checks from empty folders that:
- the LaTeX compiles;
- the exact (M) check passes;
- the origin Fock check passes;
- the figures regenerate;
- with `CERT=1`, the certified ceiling reproduces (about 35 minutes).

Upload only after it ends with `built:`.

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
   - *Is part of:* The Lowest Note, the DOI you passed to the builder.
   - *Is supplemented by:* the `six-shapes-v1` tag.
7. **Resource type:** Publication → Preprint. **Version:** 1. **License:** CC BY 4.0. Publish.

## 3. After publishing
- Record the DOI at the top of this file.
- Add it to *The Lowest Note*'s related works (an Edit, not a new version).
