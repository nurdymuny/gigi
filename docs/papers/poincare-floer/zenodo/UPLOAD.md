# Zenodo: The Floer Grading of the Poincaré Sphere, Read from Its Spectrum, version 2

Start from [Floer version 1](https://doi.org/10.5281/zenodo.25133286) and create a **new version**, not a new deposit family. Leave [Flat Holonomy version 1](https://doi.org/10.5281/zenodo.25133257) unchanged.

1. Build the folder from the packaging tag (the output directory must not exist):

       git checkout poincare-zenodo-v9
       python docs/papers/berger-poincare/zenodo/build_package.py B OUTPUT_DIRECTORY

2. On the Floer version 1 record choose **New version**, then reserve the draft's new DOI. Do not import the previous version's files.
3. Upload the four deposit payloads: `floer-grading-poincare.pdf`, `floer-grading-poincare-v2-latex.zip`, `floer-grading-poincare-v2-code-and-data.zip` and `MANIFEST.txt`.
4. Apply the fields in `metadata.json` and paste `description.html` in the description editor's source view. Keep the Flat Holonomy DOI as a **References** identifier. `metadata.json`, `description.html` and this guide are form inputs, not deposit payloads.
5. Save as a draft, check the files against `MANIFEST.txt`, and review the draft record. Publish only after the author's approval.

Add both license entries. CC BY 4.0 applies to the manuscript and publication figures. PolyForm Noncommercial 1.0.0 applies to the GIGI programs, shared LaTeX style and research evidence; see RIGHTS.md in the archives. If the license picker does not list PolyForm, enter its title and URL as a custom license.

Verify the new DOI and all four public file hashes after publication. No change to the existing records' files or metadata is needed.
