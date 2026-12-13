# When the Symmetry Yields, version 1: code and data

Extract the archive and work from its root. It contains the specifications (and amendments), scripts, controls,
and saved receipts. Some checks also need the prior public Code/Data archive or the GIGI Git history; see below.
Run the helper rather than the figure/certificate scripts in place: legacy scripts for the half-turn identity,
crossing, and small-amplitude proof write to fixed names. The helper isolates all writes in a fresh scratch copy.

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
The linked penalty-continuation and physical-strip results are also included as context. The sector-4
charge-zero slice certificate alone does not establish the floor in all the published blocks.

## Replay commands

Run these cases from the extracted archive with only the Python dependencies installed:

    python -B replay.py half-turn
    python -B replay.py crossing
    python -B replay.py small-e
    python -B replay.py recentered
    python -B replay.py refusal
    python -B replay.py wider

The `crossing` command runs the saved floating-point diagnostic as well as the exact checks.
The `small-e` command also needs time for the original bound calculation (about two minutes in the saved run).
The `refusal` command succeeds only when the original driver refuses on the recorded even/odd offset gate.

For the slice, exploratory split and quadratic coupling, download
`by-enough-v2-code-and-data.zip` from [By Enough v2](https://doi.org/10.5281/zenodo.25068826).
Its SHA-256 is `d860f8841cbd275c9ad5e961cdb994ade0362202d35592e28beb7d7a59da2bec`.
The exploratory split, coupling and minimum also need a non-shallow clone of the public research branch;
the Git objects are not distributed in this deposit. The helper checks those exact pins before replay.
Clone once, or use an existing checkout with the same history; do not use `--depth`.

    git clone --single-branch --branch research/gauge-slice-incidence https://github.com/nurdymuny/gigi.git gigi-history
    python -B replay.py slice --archive by-enough-v2-code-and-data.zip
    python -B replay.py float --archive by-enough-v2-code-and-data.zip --git-repo gigi-history
    python -B replay.py coupling --archive by-enough-v2-code-and-data.zip --git-repo gigi-history
    python -B replay.py minimum --git-repo gigi-history

The first two Git-dependent drivers read the slice receipt at `bbfd5b927a54cf25d2f4173ec23c38b50bb9535c`.
The minimum preflight inspects registration commit `dec836fadc23eb4376310e0e7cf225a3486ce283` and its parent.
A missing input stops the helper before a certificate runs. Compare scientific endpoints and control verdicts,
not full receipt byte hashes; library versions can affect proposed bases and verified margins.

The figures are made by `docs/papers/by-enough/figures/make_fig_avoided_crossing.py` (the schematic) and
`plot_sector_four_gaps.py` (the certified levels at e = 0.005).

The ball arithmetic is python-flint (Arb). Exact arithmetic is SymPy. See `RIGHTS.md` for licensing.
