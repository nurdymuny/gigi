# Zenodo deposit preparation: Which Walks Are Enough?

**Published December 19, 2026.** [Version 1 DOI: 10.5281/zenodo.25430518](https://doi.org/10.5281/zenodo.25430518).
See [PUBLICATION.md](PUBLICATION.md) for the verified public file checksums. The following instructions document the completed deposit; do not create a duplicate record.

Version 1 is a new record, not a version of an earlier paper. Manuscript pin: `44e050afdc06f43aca9a805d3c26f07b850989e9`.

## Build

From the repository root, with Python, pdflatex and pdftotext installed:

```sh
python -m pip install -r docs/papers/which-walks-are-enough/zenodo/requirements.txt
python docs/papers/which-walks-are-enough/zenodo/build_zenodo.py OUTDIR
```

The builder creates `OUTDIR/zenodo-upload/` and checks the two archives independently, including exact pinned Git blobs, privacy scans, a warning-free LaTeX build, the reviewed PDF's text and layout, 342 archived hashes and the exact witness, and byte-identical figure regeneration. No scientific runners are invoked. Upload only a build ending in `built:`.

## Stage for review

1. Create a new Zenodo upload (Publication / Preprint).
2. Add `which-walks-are-enough.pdf`, `which-walks-are-enough-latex.zip`, `which-walks-are-enough-code-and-data.zip` and `MANIFEST.txt`.
3. Use title, creator/ORCID, keywords, language, version, notes and related works in `metadata.json`; paste `description.html` using the description editor's HTML source view. Apply the manuscript license CC BY 4.0 with the separate code-and-evidence rights disclosed in the description, notes and `RIGHTS.md` inside both archives.
4. Save the draft and inspect it; do not publish before approval.

The verified version DOI, public file names, sizes and checksums are recorded in `PUBLICATION.md`. Do not alter the deposited source retroactively.
