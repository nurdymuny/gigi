# Flat Holonomy and the Six-Mode Band: code and data

Unzip anywhere and work from the archive root. Paths match the GIGI repository.

    python -m pip install -r requirements.txt
    cd docs/papers/berger-poincare
    python verify_replay.py
    python certify_brackets.py --receipt new-bracket-receipt.json

`certify_brackets.py` reproduces the paper's two certified brackets (ball
arithmetic with python-flint 0.9.0); `BRACKET_SPEC.md` fixes its four
checks, and `bracket-receipt.json` is the recorded run. Elapsed seconds in
a new receipt will differ. The figure and table generators
(`make_figures.py`, `make_valley_figure.py`, `make_transverse_table.py`,
`make_balance_figure.py`) read saved receipts and do not rerun the sweeps.
Both the replay verifier and the figure generator accept the pinned
`replay-public.json`; the packaging step removes only the 13 machine-specific
command arrays from the original receipt.

`research/poincare-small-volume-20261206/` holds the Stage 1 computations
and receipts the paper cites: the plane sweep, off-plane curvatures, tube
separation (`p05_tube_cert.json`) and the simplicity certificate
(`p06_cert.py`, `p06_cert.json`). `scripts/ricci_su3_test2_family.py` is a
shared helper those scripts import. The registration and results notes are
under `docs/research/`.

`docs/papers/berger-poincare/README.md` maps each display and claim in the
paper to its saved inputs. See `RIGHTS.md` for licensing.
