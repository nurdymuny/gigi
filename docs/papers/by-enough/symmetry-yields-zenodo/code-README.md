# When the Symmetry Yields, version 1: code and data

Unzip anywhere and work from the archive root; paths match the GIGI repository. Each research directory is a
self-contained step with its own `SPEC.md` (registered before its code), its scripts, its planted controls and its
receipt. Replay instructions are in each directory's `RESULTS.md`.

    python -m pip install -r requirements.txt   # Python 3.12, as in the research notes

| Paper result | Directory | Receipt and verdict |
| --- | --- | --- |
| The pinned physical tie x_S and its signed counts | `research/by-enough-slice-incidence-20261210` | `slice.json`, PASS |
| Floating-point three-mode study | `research/by-enough-transverse-split-20261212` | `receipt.json`, PASS |
| Certified coupling (Proposition 1) | `research/by-enough-transverse-certificate-20261212` | `certificate-final.json`, CERTIFIED; `receipt.json`, REFUSED (an implementation refusal, kept) |
| Equal moduli by the half-turn | same directory | `symmetry-receipt.json`, pass |
| Parity, diagonal shifts and the crossing shift (Proposition 2) | same directory | `crossing-receipt.json`, pass |
| Finite-e gap (Proposition 3) | same directory | `gap-receipt.json`, pass |
| Both gaps on the recentered slab (Proposition 4) | `research/by-enough-finite-gaps-20261213` | `receipt.json`, CERTIFIED |
| The first wider-slab run | `research/by-enough-detuning-slab-20261213` | `receipt.json`, REFUSED (disclosed in the paper) |
| Both gaps on the wider slab (Proposition 5) | `research/by-enough-detuning-symmetry-20261213` | `receipt.json`, CERTIFIED |
| Even-pair minimum (Proposition 6) | `research/by-enough-even-gap-minimum-20261213` | `receipt.json`, CERTIFIED |

`research/by-enough-incidence-20261210` holds the incidence module those steps import.

Some replays pin the published code-and-data archive of *By Enough, But Not Too Much*, version 2
(doi:10.5281/zenodo.25068826) by its SHA-256. Download it and pass its path where a `RESULTS.md` asks for `--archive`.

The figures are made by `docs/papers/by-enough/figures/make_fig_avoided_crossing.py` (the schematic) and
`plot_sector_four_gaps.py` (the certified levels at e = 0.005).

The ball arithmetic is python-flint (Arb). Exact arithmetic is SymPy. See `RIGHTS.md` for licensing.
