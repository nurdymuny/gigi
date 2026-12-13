# Zenodo: When the Symmetry Yields, version 1

**Prepared for review. No upload or publication has been performed.**

This is a new record, a follow-on to *By Enough, But Not Too Much* (concept DOI 10.5281/zenodo.24472820), not a new
version of it.

1. Build the folder from the release tag. The output directory must not exist.

       git checkout symmetry-yields-v1
       python docs/papers/by-enough/symmetry-yields-zenodo/build_package.py OUTPUT_DIRECTORY

2. On Zenodo choose **New upload**. Upload the four deposit payloads: `when-the-symmetry-yields-v1.pdf`,
   `when-the-symmetry-yields-v1-latex.zip`, `when-the-symmetry-yields-v1-code-and-data.zip` and `MANIFEST.txt`.
3. Apply the fields in `metadata.json`, and paste `description.html` in the description editor's source view. These
   two files and this guide are form inputs, not deposit payloads.
4. Save as a draft, check the files against `MANIFEST.txt`, and review the draft record. Publish only after the
   author's approval.
