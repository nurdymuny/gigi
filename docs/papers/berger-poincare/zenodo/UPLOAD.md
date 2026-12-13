# Zenodo: Flat Holonomy and the Six-Mode Band on the Berger–Poincaré Sphere, version 1

**Prepared for review. No upload or publication has been performed.**

This is a new record, not a new version of an earlier one. Its companion paper is deposited the same way (Paper A from `docs/papers/berger-poincare/zenodo`, Paper B from `docs/papers/poincare-floer/zenodo`).

1. Build the folder from the packaging tag (the output directory must not exist):

       git checkout poincare-zenodo-v7
       python docs/papers/berger-poincare/zenodo/build_package.py A OUTPUT_DIRECTORY

2. On Zenodo choose **New upload**, then **Reserve DOI**. Do the same for the companion paper, so both DOIs exist before either is published.
3. Upload the four deposit payloads: `flat-holonomy-berger-poincare.pdf`, `flat-holonomy-berger-poincare-v1-latex.zip`, `flat-holonomy-berger-poincare-v1-code-and-data.zip` and `MANIFEST.txt`.
4. Apply the fields in `metadata.json` and paste `description.html` in the description editor's source view. Add a related identifier for the companion paper's reserved DOI, with relation **References**. `metadata.json`, `description.html` and this guide are form inputs, not deposit payloads.
5. Save as a draft, check the files against `MANIFEST.txt`, and review the draft record. Publish only after the author's approval.

Add both license entries. CC BY 4.0 applies to the manuscript and publication figures. PolyForm Noncommercial 1.0.0 applies to the GIGI programs, shared LaTeX style and research evidence; see RIGHTS.md in the archives. If the license picker does not list PolyForm, enter its title and URL as a custom license.

The manuscripts cite each other by repository path. Record the companion DOI in Zenodo metadata without changing the tagged PDFs.
