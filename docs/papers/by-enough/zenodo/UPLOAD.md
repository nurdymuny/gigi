# Zenodo: By Enough, But Not Too Much, version 2

**Prepared for review. No upload or publication has been performed.**

1. Open the existing [version 1.1 record](https://zenodo.org/records/24472821) and choose **New version**. Do not create an unrelated record. The concept DOI is 10.5281/zenodo.24472820.
2. Replace the prior files with the four version 2 deposit payloads: paper.pdf, by-enough-v2-latex.zip, by-enough-v2-code-and-data.zip, and MANIFEST.txt.
3. Set version to **2**, retain the author and concept relationship, and apply the fields in metadata.json. Paste description.html in the description editor's source view. Those two files and this guide are form inputs, not deposit payloads.
4. Save as a draft, check the files against MANIFEST.txt, and review the draft record. Publish only after the author's approval. Keep v1.1 intact.

To reproduce the package from the edge-paper-v2 tag, run:

    python docs/papers/by-enough/zenodo/build_package.py OUTPUT_DIRECTORY by-enough-v1.1-code-and-data.zip

The second argument is the exact preceding [code-and-data ZIP](https://zenodo.org/records/24472821/files/by-enough-v1.1-code-and-data.zip?download=1). The builder verifies its SHA-256 against the [published manifest](https://zenodo.org/records/24472821/files/MANIFEST.txt?download=1) before it uses any members. The output directory must not exist.
