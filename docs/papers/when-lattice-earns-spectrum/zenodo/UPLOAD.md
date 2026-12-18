# Uploading *When the Lattice Earns the Spectrum* to Zenodo

**Published 18 December 2026. Version 1 DOI:** [10.5281/zenodo.25388355](https://doi.org/10.5281/zenodo.25388355).
See [PUBLICATION.md](PUBLICATION.md) for the verified public file hashes and final packaging details.

This is a **new record**, version 1, not a new version of an earlier one.

## 0. Before building

There is nothing to tag. Every link is pinned to commit `c1db2509` on the pushed branch
`docs/lattice-spectrum-convergence`. That avoids what happened to *The Lowest Note*, whose tag link broke because the
tag was never pushed.

## 1. Build and verify

Run this from the repository root, with the packages in `requirements.txt`:
```
python docs/papers/when-lattice-earns-spectrum/zenodo/build_zenodo.py ~/Desktop/zenodo-when-lattice-earns-spectrum
```

**What it builds**, all from the pinned commit:
- the PDF, made reproducible with a fixed source date;
- the LaTeX archive and the code-and-data archive;
- `MANIFEST.txt`.

**What it checks.** It unpacks the archives into empty folders and checks three things:
1. the LaTeX compiles with no warnings, and its PDF is the one uploaded;
2. the three scorers reproduce their archived outputs byte for byte;
3. the V2w seed certificate replays, and regenerates both fingerprinted files with the recorded SHA-256.

**It also:**
- adds the modules the replays import, listing them in `IMPORT-CLOSURE.txt`;
- refuses any file that contains a local home-directory path. One Stage D log is left out and listed in
  `EXCLUDED.txt`.

Two builds give byte-identical files. Upload only after it ends with `built:`.

## 2. On Zenodo

1. Click **New upload**.
2. Upload the four files in `zenodo-upload/`:
   - `when-lattice-earns-spectrum.pdf`;
   - `when-lattice-earns-spectrum-latex.zip`;
   - `when-lattice-earns-spectrum-code-and-data.zip`;
   - `MANIFEST.txt`.
3. **Resource type:** Publication, Preprint.
4. **Title:** *When the Lattice Earns the Spectrum: Spectral Convergence of a Transport-Averaged Simplicial Yang–Mills
   Discretization on the Round Three-Sphere, Proved through a Midpoint Lift*.
5. **Creator:** Davis, Bee Rosa; affiliation **Davis Geometric**; ORCID 0009-0009-8034-4308.
6. **Description:** paste `description.html` through the editor's **Source code** button.
7. **Version:** 1. **Language:** English.
8. **Keywords, notes and related works:** take them from `metadata.json`.
   - *Is supplemented by* the pinned GitHub commit.
   - *References* Licht, arXiv:2310.14276, and Christiansen–Halvorsen, doi:10.1063/1.3692167.
9. **License:** CC BY 4.0 for the manuscript and original figures; preserve the GIGI license for the accompanying code, style and evidence. See the rights notices in the published archives.

## 3. After publishing

- Completed: checked the four public files against the local upload using the Zenodo record API.
- Completed: recorded the version DOI above. Add it to the paper's next version, leaving the deposited version unchanged.
