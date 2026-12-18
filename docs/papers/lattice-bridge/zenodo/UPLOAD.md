# Uploading *The Lattice Bridge* to Zenodo

**Published 18 December 2026. Version 1 DOI:** [10.5281/zenodo.25390876](https://doi.org/10.5281/zenodo.25390876).
See [PUBLICATION.md](PUBLICATION.md) for verified public file hashes and packaging details.

This is a **new record**, version 1, not a new version of an earlier one.

## 0. Before building

There is nothing to tag. Every link is pinned to commit `5523648c` on the pushed branch `docs/lattice-bridge-paper`.

## 1. Build and verify

Run this from the repository root, with the packages in `requirements.txt`:
```
python docs/papers/lattice-bridge/zenodo/build_zenodo.py ~/Desktop/zenodo-lattice-bridge
```

**What it builds**, all from the pinned commit:
- the PDF, made reproducible with a fixed source date;
- the LaTeX archive and the code-and-data archive;
- `MANIFEST.txt`.

**What it checks.** It unpacks the archives into empty folders and checks four things:
1. the LaTeX compiles with no warnings, and its PDF is the one uploaded;
2. `check_counts.py` passes: all 738 counts, the flags, margins, coverage, enclosures and doublet intervals;
3. `make_figures.py` prints the saved figure data byte for byte;
4. the exact incidence check replays and writes `incidence_exact.json` byte for byte. This takes about three minutes.

**It also:**
- disables Git's checkout newline conversion and verifies every archived research member against its pinned blob;
- adds `RIGHTS.md` and the pinned `LICENSE-GIGI.txt` to both archives, without altering any other file;
- adds the modules the replays import from other folders, listing them in `IMPORT-CLOSURE.txt`;
- refuses any file that contains a local home-directory path, listing what it leaves out in `EXCLUDED.txt`.

Upload only after it ends with `built:`. A build made with `--skip-incidence` is a trial build; do not upload it.
The incidence replay imports a Unix-only timing helper (`resource`); run it with a Linux or macOS Python environment.

## 2. On Zenodo

1. Click **New upload**.
2. Upload the four files in `zenodo-upload/`:
   - `lattice-bridge.pdf`;
   - `lattice-bridge-latex.zip`;
   - `lattice-bridge-code-and-data.zip`;
   - `MANIFEST.txt`.
3. **Resource type:** Publication, Preprint.
4. **Title:** *The Lattice Bridge: Certified Low Spectral Counts on Two Round Yang–Mills Meshes*.
5. **Creator:** Davis, Bee Rosa; affiliation **Davis Geometric**; ORCID 0009-0009-8034-4308.
6. **Description:** paste `description.html` through the editor's **Source code** button.
7. **Version:** 1. **Language:** English.
8. **Keywords, notes and related works:** take them from `metadata.json`.
   - *Is supplemented by* the pinned GitHub commit.
   - *References* *When the Lattice Earns the Spectrum*, doi:10.5281/zenodo.25388355; Volkov,
     doi:10.1103/PhysRevD.54.5014; and Christiansen–Halvorsen, doi:10.1063/1.3692167.
9. **License:** CC BY 4.0 for the manuscript and original figures; preserve the GIGI license for the accompanying code,
   style and evidence. See `RIGHTS.md` in the archives.

The version-1 draft at https://zenodo.org/uploads/25390876 was updated and published as
[record 25390876](https://zenodo.org/records/25390876). These upload steps document that deposit;
do not create a duplicate record.

## 3. After publishing

- Completed: matched all four public filenames, sizes and MD5 checksums against the local verified upload using the Zenodo record API.
- Completed: recorded the version DOI above and in `PUBLICATION.md`. Add it to the paper's next version,
  leaving the deposited version unchanged.
