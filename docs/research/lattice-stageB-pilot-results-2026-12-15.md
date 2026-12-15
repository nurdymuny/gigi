# Stage B pilot: results

Bee Rosa Davis · 15 December 2026 · Results of the registered two-level pilot
([registration with Amendment 1](lattice-stageB-registration-draft-2026-12-14.md)). The measurement script was committed
before any level-1 spectrum (`dc03fdac`). Receipts are in `research/lattice-bridge-20261214/`:
- `stageB_measure.json` and `stageB_measure.log`, the run;
- `stageB_b2_corrected.py` → `stageB_b2_corrected.txt`, the post-hoc rescoring of B2 described below.

## In plain words

**The finer lattice earned the registered improvement.**
- Every control passed, including the two that could have stopped the run (B0(h) and B0(i)).
- Every low mode is named on level 1 by overlap, and the order inside $3\boxtimes3$ is right.
- The errors fell by 5.29× to 59.14× (median 6.63×) between the two levels, against a target of 2.06×.
- The gap at $s=\tfrac12$ fell from 0.040206 to 0.007387, against a target of 0.020 or less.

**The units are now absolute.** There is no fitted scale. At level 1 the lattice reads the smooth eigenvalues to within
0.005 to 0.095. Relative to the smooth values that is 0.05% to 1.8% for every mode except the breathing mode. The breathing mode is off
by 2.7% and 3.1% at $s=0.35$ and $0.5$; at $s=0.2$, where its value is only 0.16, it reads 0.174 (8.6%). Its lowest mode at $s=0$ reads 4.0731 against the smooth 4; at level 0 it
read 4.4223.

**What the pass means, as registered.** It means a third level and a proof are worth the investment. It does not
establish a convergence rate, and stage D will not assume one from these two levels.

**One scoring bug, found after the run.**
- B2's matching between levels used a dictionary keyed by $(j,r)$. At $s=0.2$ and $0.35$ the two $(2,1)$ clusters share
  that key, so the lower one was compared with the upper one's lattice value.
- The script therefore reported two false misses, 21 of 23. Matched correctly, all 23 pass.
- The gate (18 of 23) passes either way. The tables below use the corrected matching; the raw output is kept in the
  receipt.

## Controls (B0): all pass at both levels

| control | level 0 | level 1 | bound |
|---|---|---|---|
| (a) commutation with the symmetry (H, G, $M_1$) | 9.6e-16 | 2.2e-15 | $10^{-11}$ |
| (b) Hessian against finite differences of the action | 2.2e-09 | 1.3e-08 | $10^{-6}$ |
| (c) content dimensions equal the characters | yes | yes | exact |
| (d) rank $G$ at $s=0$ / interior | 357 / 360 | 4317 / 4320 | $3n-3$ / $3n$ |
| (e) mirror $s\leftrightarrow1-s$, labels exchanged | 4.1e-15 | 7.9e-13 | $10^{-10}$ |
| (f) level 0 against gauntlet A × 33.51083505599865 | 1.5e-13 | — | $10^{-10}$ |
| (g) bridge: image stays in its content | 3.0e-14 | 1.2e-13 | $10^{-9}$ |
| **(h) weights respect the symmetry** | 2.2e-15 | 2.2e-14 | $10^{-12}$ |
| **(i) $M_1$-orthonormality** | 2.7e-15 | 5.7e-14 | $10^{-10}$ |
| **(i) relative residual** | 1.6e-15 | 2.2e-14 | $10^{-10}$ |
| **(i) residual bound on eigenvalues** | 1.2e-13 | 9.9e-10 | $10^{-8}$ |
| $\mathrm{cond}(Z^\top M_1Z)$, reported | 1.0000 | 1037.0 | — |

**Notes on the controls.**
- The full-precision weight ratio is 33.51083505599865. The amendment printed 33.5108350559955, computed before
  the coordinates were snapped; they differ in the 13th significant figure.
- The weighted inner product's condition number at level 1, 1,037, is the span of the link weights. The nearly degenerate
  link type costs conditioning, but the eigenpairs used in scoring are resolved to $10^{-9}$ or better.

## B1: naming on level 1 (PASS)

| $s$ | every cluster named | named lines distinct | order inside $3\boxtimes3$ | smallest overlap |
|---|---|---|---|---|
| 0.20 | yes | yes | right | 0.999733 |
| 0.35 | yes | yes | right | 0.999711 |
| 0.50 | yes | yes | — | 0.999878 |
| 0.65 | yes | yes | right | 0.999711 |
| 0.80 | yes | yes | right | 0.999733 |

## B2: convergence (PASS, 23 of 23 with correct matching; the script's own count was 21)

$h$ is the longest link: $h_0/h_1=1.6188$ (the mean link ratio is
2.0682). The target is $e_0/e_1\ge2.06$, observed order 1.5 by the longest link. Errors are
absolute; for the doublet at $s=\tfrac12$, the larger of its two.

| $s$ | $(j,r)$ | content | smooth | level-0 error | level-1 error | ratio | $p$ by $h_{\max}$ | $p$ by $h_{\rm mean}$ | |
|---|---|---|---|---|---|---|---|---|---|
| 0.20 | (0, 0) | 1 ⊠ 1 | 0.16000 | 0.07542 | 0.01372 | 5.50 | 3.54 | 2.35 | pass |
| 0.20 | (2, 1) | 3 ⊠ 3 | 4.21506 | 0.36536 | 0.06105 | 5.98 | 3.71 | 2.46 | pass |
| 0.20 | (1, 0.5) | 2 ⊠ 2 | 4.41581 | 0.48769 | 0.08053 | 6.06 | 3.74 | 2.48 | pass |
| 0.20 | (0, 2) | 1 ⊠ 5 | 6.40000 | 0.49088 | 0.07828 | 6.27 | 3.81 | 2.53 | pass |
| 0.20 | (1, 1.5) | 2 ⊠ 4s | 7.38447 | 0.57348 | 0.08208 | 6.99 | 4.04 | 2.68 | pass |
| 0.20 | (3, 0.5) | 4s ⊠ 2 | 8.00495 | 0.64143 | 0.09498 | 6.75 | 3.97 | 2.63 | pass |
| 0.20 | (3, 1.5) | 4s ⊠ 4s | 9.88408 | 0.44852 | 0.03415 | 13.13 | 5.35 | 3.54 | pass |
| 0.20 | (2, 1) | 3 ⊠ 3 | 10.80208 | 0.56169 | 0.04386 | 12.81 | 5.29 | 3.51 | pass |
| 0.35 | (0, 0) | 1 ⊠ 1 | -1.46000 | 0.21061 | 0.03980 | 5.29 | 3.46 | 2.29 | pass |
| 0.35 | (1, 0.5) | 2 ⊠ 2 | 1.99763 | 0.20209 | 0.03490 | 5.79 | 3.65 | 2.42 | pass |
| 0.35 | (2, 1) | 3 ⊠ 3 | 4.81187 | 0.33958 | 0.05264 | 6.45 | 3.87 | 2.57 | pass |
| 0.35 | (1, 1.5) | 2 ⊠ 4s | 6.93643 | 0.52085 | 0.07691 | 6.77 | 3.97 | 2.63 | pass |
| 0.35 | (3, 0.5) | 4s ⊠ 2 | 7.39889 | 0.57585 | 0.08738 | 6.59 | 3.91 | 2.59 | pass |
| 0.35 | (2, 1) | 3 ⊠ 3 | 7.96114 | 0.50645 | 0.06095 | 8.31 | 4.40 | 2.91 | pass |
| 0.35 | (0, 2) | 1 ⊠ 5 | 8.20000 | 0.55240 | 0.08128 | 6.80 | 3.98 | 2.64 | pass |
| 0.35 | (3, 1.5) | 4s ⊠ 4s | 11.12404 | 0.32323 | 0.00547 | 59.14 | 8.47 | 5.61 | pass |
| 0.50 | (0, 0) | 1 ⊠ 1 | -2.00000 | 0.32494 | 0.06143 | 5.29 | 3.46 | 2.29 | pass |
| 0.50 | (1, 0.5) | 2 ⊠ 2 | 1.00000 | 0.03974 | 0.00688 | 5.78 | 3.64 | 2.41 | pass |
| 0.50 | (2, 1) | 3 ⊠ 3 | 6.00000 | 0.41435 | 0.05878 | 7.05 | 4.05 | 2.69 | pass |
| 0.50 | (3, 0.5) | 4s ⊠ 2 | 7.00000 | 0.52039 | 0.07844 | 6.63 | 3.93 | 2.60 | pass |
| 0.50 | (1, 1.5) | 2 ⊠ 4s | 7.00000 | 0.52039 | 0.07844 | 6.63 | 3.93 | 2.60 | pass |
| 0.50 | (0, 2) | 1 ⊠ 5 | 10.00000 | 0.61940 | 0.08125 | 7.62 | 4.22 | 2.80 | pass |
| 0.50 | (4, 0) | 5 ⊠ 1 | 10.00000 | 0.61940 | 0.08125 | 7.62 | 4.22 | 2.80 | pass |

**Notes.**
- **The strict count:** mirror partners counted once give 21 of 21.
- **The observed orders** are 3.5 to 5.4 by the longest link and 2.3 to 3.5 by the mean, apart from one outlier.
  - That outlier is $4s\boxtimes4s$ at $s=0.35$, whose level-1 reading crosses from above the smooth value to just below
    it: an error of 0.0055, ratio 59.
  - These orders are *observations on two levels, not a rate*. Part of the level-0 error is the observed 10.6% scale
    mismatch, which level 1 has largely removed.

## B3: the gap at $s=\tfrac12$ (PASS)

| | |
|---|---|
| identified split, level 0 | 0.040206 |
| identified split, level 1 | 0.007387 |
| solver uncertainty on the level-1 split | 1.5e-09 |

The fall is a factor of 5.44. The smooth tie is exact, so what remains is discretisation
error; the registration did not require it to shrink at B2's rate.

## B4: reported

| | |
|---|---|
| lowest mode at $s=0$ (smooth 4), level 0 / level 1 | 4.4223 / 4.0731 |
| largest generalised eigenvalue inside the scored contents, level 1 | 6130 |
| run time, level 0 / level 1 | 17 s / 21 min |
| peak memory, level 0 / level 1 | 0.17 GB / 2.84 GB |

The weak links push the top of each content's spectrum up, to about 6,100, as expected for links with tiny mass. They do
not disturb the low modes.

## What it shows, and what it does not

**What it shows.** On the round sphere, this mesh pair and the weighted Wilson scheme earned the registered improvement:
- the low eigenvalues move toward the smooth ones by a factor of 5 or more, in absolute units with nothing fitted;
- every low mode stays named;
- the opened crossing closes by a factor of 5.4.

**What it does not show.**
- A convergence rate: two levels cannot.
- That the scheme converges on squashed spheres (stage C).
- Any bound on the error. A bound is what stage D must supply, without assuming a rate from these measurements.

## Next

1. **Level 2, registered before it runs.** The same scheme, refining level 1 with the same construction. It is about ten
   times larger and will need the same symmetry-blocked machinery at larger scale.
2. **The scoring bug** is fixed in the script, in a separate commit, for level 2.
3. **Stage D**, the trust theorem, can now be set up against a scheme that has earned the investment.
