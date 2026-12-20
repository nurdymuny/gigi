# Uploading *When the Lattice Earns the Spectrum*, version 2, to Zenodo

**Version 1** was published on 18 December 2026 as
[10.5281/zenodo.25388355](https://doi.org/10.5281/zenodo.25388355). [PUBLICATION.md](PUBLICATION.md) records its
verified public file hashes.

**Version 2** is a **New version** of that record, not a new record. Theorem 2.1 is unchanged. `REVISIONS.md` lists
what version 2 changes.

## 0. Before building

There is nothing to tag. Every link is pinned to commit `77fff8c0` on the pushed branch
`docs/lattice-spectrum-convergence`.

## 1. Build and verify

Run this from the repository root, with the packages in `requirements.txt`:
```
python docs/papers/when-lattice-earns-spectrum/zenodo/build_zenodo.py ~/Desktop/zenodo-when-lattice-earns-spectrum-v2
```

**What it builds**, all from the pinned commit:
- the PDF, made reproducible with a fixed source date;
- the LaTeX archive and the code-and-data archive;
- `MANIFEST.txt`.

**What it checks.** It unpacks the archives into empty folders and checks five things:
1. the LaTeX compiles with no warnings, and its PDF is the one uploaded;
2. the three scorers reproduce their archived outputs byte for byte;
3. the V2w seed certificate replays, and regenerates both fingerprinted files with the recorded SHA-256;
4. the quadrature replay passes its tests and reproduces every exact field of its archived receipts;
5. the W4 split's outward-rounding audit reproduces the published bounds on the fingerprinted meshes, and P1, P2,
   P3 and all controls are met. If the locally generated binary64 rule differs, its hash is reported separately
   from the original receipt's hash in the manifest.

The whole build takes about five minutes, most of it the W4 split.

**It also:**
- adds the modules the replays import, listing them in `IMPORT-CLOSURE.txt`;
- checks the evidence against the pinned Git blobs;
- excludes evidence files that contain a local home-directory path. One Stage D log is left out and listed in
  `EXCLUDED.txt`;
- puts `RIGHTS.md` and the GIGI license in both archives.

The archive inputs use canonical LF and pinned Git bytes. The PDF depends on the TeX installation.
See `BUILD-VALIDATION.md` for the release checks. Upload only after it ends with `built:`.

## 2. On Zenodo

1. Open the [version 1 record](https://zenodo.org/records/25388355) and click **New version**.
2. Zenodo copies version 1's four files into the draft. **Remove all four**, then upload the four new files from
   `zenodo-upload/`:
   - `when-lattice-earns-spectrum.pdf`;
   - `when-lattice-earns-spectrum-latex.zip`;
   - `when-lattice-earns-spectrum-code-and-data.zip`;
   - `MANIFEST.txt`.
3. **Version:** 2. **Publication date:** the day you publish.
4. **Description:** paste `description.html` through the editor's **Source code** button.
5. **Related works:** take them from `metadata.json`.
   - *Is new version of* version 1.
   - *Is supplemented by* the pinned commit `77fff8c0`. This replaces version 1's link to `c1db2509`.
   - *References:* the two from version 1 (Licht, arXiv:2310.14276, and Christiansen–Halvorsen, doi:10.1063/1.3692167),
     and The Lattice Bridge, doi:10.5281/zenodo.25390876.
6. **Notes:** from `metadata.json`.
7. **Rights:** CC BY 4.0 for the manuscript and original figures, and PolyForm Noncommercial 1.0.0 for the code,
   style and evidence. See `RIGHTS.md` in the archives.

## 3. After publishing

- Check the four public files against `MANIFEST.txt`.
- Record the version 2 DOI here and in `PUBLICATION.md`.
