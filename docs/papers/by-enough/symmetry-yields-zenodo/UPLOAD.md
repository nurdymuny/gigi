# Zenodo: When the Symmetry Yields, version 1

**Prepared for review. No upload or publication has been performed.**

This is a new record, a follow-on to *By Enough, But Not Too Much* (concept DOI 10.5281/zenodo.24472820), not a new
version of it.

1. Build from the exact approved revision on the research branch. The output directory
   must not exist. The earlier review tag remains unchanged.

       python docs/papers/by-enough/symmetry-yields-zenodo/build_package.py OUTPUT_DIRECTORY --rev APPROVED_COMMIT

2. On Zenodo choose **New upload**. Upload the four deposit payloads: `when-the-symmetry-yields-v1.pdf`,
   `when-the-symmetry-yields-v1-latex.zip`, `when-the-symmetry-yields-v1-code-and-data.zip` and `MANIFEST.txt`.
3. Use `metadata.json` as a manual form worksheet, not as a legacy API payload. Paste `description.html`
   in the description editor's source view. Add both licenses in the Rights section: CC BY 4.0 for the
   manuscript and publication figures, and PolyForm Noncommercial 1.0.0 for the code, evidence and
   shared LaTeX style. If the latter is not selectable, add it as a custom license using the title,
   URL and text in the archives. Confirm both rights are visible on the draft, with the file scope
   in the description; neither license replaces the other. Set the relation to the predecessor's
   concept DOI to **Continues**, not **Is new version of**.
4. Save as a draft, check the files against `MANIFEST.txt`, and review the draft record. Publish only after the
   author's approval.
