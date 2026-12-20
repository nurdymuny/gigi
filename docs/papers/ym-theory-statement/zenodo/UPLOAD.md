# Uploading *The Lowest Note*, version 10, to Zenodo

This is a **new version** of the existing record, [10.5281/zenodo.25069376](https://doi.org/10.5281/zenodo.25069376)
(version 9). It is not a new record. The concept DOI, 10.5281/zenodo.17846520, stays the same, so every existing link
lands on the newest version. Version 9 and its files stay available under their own DOI.

## 1. Build on a machine with TeX Gyre Heros

The paper's sans-serif text uses TeX Gyre Heros. The builder refuses any LaTeX warning, font substitutions included, so
a PDF in a substituted font cannot be uploaded by mistake. Run this from the repository root, with the packages in
`requirements.txt`:
```
python docs/papers/ym-theory-statement/zenodo/build_zenodo.py ~/Desktop/zenodo-lowest-note-v10
```

**What it builds**, from the pinned version-10 commit `98fc2821` and the evidence revisions the paper links:
- the PDF, made reproducible with a fixed source date;
- the LaTeX archive, in version 9's layout;
- the code-and-data archive, one folder per pinned revision;
- `MANIFEST.txt`.

**What it checks**, in empty folders unpacked from the archives:
1. the withdrawal notice is in the title block;
2. every archived file matches its git blob at its revision;
3. the LaTeX compiles in two passes with no warnings at all;
4. the H1 scorer reproduces `score_sc.txt` byte for byte.

It also adds `RIGHTS.md` and the pinned `LICENSE-GIGI.txt` to both archives, without altering any other archived file.
It excludes evidence files containing local home-directory paths (macOS, Linux or Windows) and checks both final archives.
The builder uses canonical LF for the packaging text and the scorer's captured output; the pinned evidence is unchanged.
See `BUILD-VALIDATION.md` for the two matching release builds.

Upload only a build that ends with `built:`. A build made with `--trial` accepts LaTeX warnings and is marked "TRIAL
BUILD: DO NOT UPLOAD" in its manifest.

## 2. On Zenodo

1. Open the [version 9 record](https://zenodo.org/records/25069376) and click **New version**.
2. Zenodo copies version 9's four files into the draft. **Remove all four**, then upload the four new files from
   `zenodo-upload/`:
   - `the-lowest-note.pdf`;
   - `the-lowest-note-latex.zip`;
   - `the-lowest-note-code-and-data.zip`;
   - `MANIFEST.txt`.
3. **Version:** 10. **Publication date:** the day you publish.
4. **Description:** paste `description.html` through the editor's **Source code** button.
5. **Related works:** take them from `metadata.json`.
   - *Is new version of* version 9.
   - The same five *references* as version 9.
   - *Is supplemented by* the pinned commit `98fc2821`. This replaces version 9's tag link, which returns 404.
6. **Notes:** from `metadata.json`.
7. **Rights:** CC BY 4.0 for the manuscript and publication figure, and PolyForm Noncommercial 1.0.0 for the code,
   evidence and companion report. See `RIGHTS.md` in the archives.

## 3. After publishing

- Check the four public files against `MANIFEST.txt`.
- Record the version-10 DOI in a `PUBLICATION.md`, as for the other papers.
