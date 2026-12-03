# Independent check of The Floor Theorem

The supplied run checked the source labelled v3.3 in [Zenodo version 3](https://doi.org/10.5281/zenodo.24471504).
The three files below are retained byte-for-byte. The log reports **109 passed, 0 failed**. The receipt's
script hash matches the supplied file. Its execution took 950.5 seconds with Python 3.10.12, NumPy 2.2.6
and SciPy 1.15.3. This is a reproduction and an independent numerical cross-check, not a peer-review
decision or a substitute for the interval proofs.

| File | SHA-256 |
| --- | --- |
| `floor_theorem_check.py` | `e29c3c4539d4087b8f46f79cc6930f76e247c40b2787e0f7fca7d764f006756a` |
| `floor_theorem_check_log.txt` | `0f1098ed8a992765e6cc7569ee2e4c7fe3c147bd9363db36b79e1d1759ea6ad9` |
| `floor_theorem_check_receipt.json` | `ba97bc0f7186fc0c70bda403d73e6a0a465a3e817bf18a8388a95663dd21c574` |

## What was checked

- Parts A--E assemble the operator independently. The scan along the Berger path checks sectors
  `j=0..160` at 152 sampled stretches; the box in the family theorem is sampled at 247 points
  for sectors below 80, with a separate sampled tail check. These are double-precision comparisons.
- Part F audits the saved counts and margins, compares independently built spectra with the original
  blocks, and replays the **original** large-sector Gershgorin certificate and six selected original
  finite-sector certificates (`j=0,1,2,4,37,52`). It does not independently derive or replay the full
  interval proof.
- The supplied run did not replay the entire finite-sector certificate, the mean-value family-box
  certificate, the 200-bit Table 1 inertia checks, the lattice comparison or the dynamical experiments.
  The numerical checks of rows and edge positions do not prove the symbolic identities or Proposition 7.2.

## What changed in version 4

- The algebraic crossing `t_A` is enclosed between `2.73112227823811362312` and
  `2.73112227823811362313` by exact root counts. The old trailing digits described a double-precision
  crossing, not the algebraic root. The separate slice threshold `t*` remains numerical.
- The new adjacent-charge proposition proves the eigenvalue `(j+2)^2/t - 2t` for the two blocks
  of `H + GG*` with charge `±(j/2+1)`. The rank-two factorization proves its block ordering for
  `t>1`. An exact test of the remaining charge blocks gives the sector-`j=1` gap
  `6-16/t` throughout the existing certified interval. No all-sector minimum or gauge-orthogonal
  second-branch formula is claimed.
- The constant `j=0` trial direction has exact Rayleigh quotient `4t+2y^2`; the new text derives it
  directly from the energy. The original all-sector floor and family-box domains are unchanged.

The short checks below use SymPy and the already committed symbolic row receipt. No grid or numerical
certificate replay was needed for the version 4 edits.

```sh
python docs/papers/berger-spectrum/independent/verify_adjacent_level.py
```

To repeat the longer supplied run later, use the v3.3 code-and-data archive as `--repo`. It is the run
environment represented by `.cache/ft_code` in the historical receipt. Write the replay to a new file:

```sh
python docs/papers/berger-spectrum/independent/floor_theorem_check.py --repo extracted-v3.3-code-and-data --cert-sectors 0,4,37,1,2,52 --out floor-theorem-replay.json
```
