# *The Lowest Note*, version 10: code and data

Version 10 · Bee Rosa Davis · Davis Geometric

**What this archive is.** It holds every file set that the paper's *Data and code availability* section links.
- **Exact copies:** each file is exactly as stored in git at the revision the paper pins.
- **Folders:** each revision has a folder named after its first eight characters.
- **`PINS.txt`** lists every file with its full revision and git blob id. The builder checked each file's bytes against
  its blob.

| Folder | What it is | Contents |
| --- | --- | --- |
| `df949c7a/` | the fixed numerical baseline | the companion report and data tables with their artifact manifest; the fast-mode dressing and lattice-gauge receipts; the fixed register; the algebra and document-check receipts |
| `f67812e5/` | the cubic–quartic proof | the proof note, its two contract notes, and its exact-algebra receipts |
| `8fd4e033/` | the Wick-triangle proof | the proof note, its contract note and its two scripts |
| `f3d52ea5/` | H1 (S_C) | the corrected R2 results note; the S_C registrations, proof design and plain-English status; the scored receipts in `research/sc-r2-20261215/`; the Temple constants the scorer reads |
| `9b7f2fe5/` | the finite pole and Gauss-charge work | the pole-work archive and its review note |
| `98fc2821/` | version 10 | the companion report, with the H1 controls recorded |

**Left out.** `EXCLUDED.txt` lists the files left out because they contain a local home-directory path. They are five build logs, two H7 check logs (`preservation-red/checks.log` and `red-v2/checks.log`, which carry a Windows home path) and the baseline copy of the companion report's verification record; the version-10 copy of that record is included. All of them are unchanged at their pinned revisions, and `PINS.txt` still lists their blob ids.

**Not repeated here.** The solver source, saved spectra and review scripts of the earlier code archive remain in
version 9 (doi:10.5281/zenodo.25069376), as the paper's availability section says.

## Replay, from this folder's root

The H1 scorer uses the standard library and python-flint, and takes seconds:
```
python f3d52ea5/research/sc-r2-20261215/score_sc.py
```
It must print exactly `f3d52ea5/research/sc-r2-20261215/score_sc.txt`.

The other scripts were written to run from a full repository checkout at their revision. Their notes give the commands.

## Identity

The blob ids identify these files at these revisions. They do not identify any earlier artifact that was never
fingerprinted.
