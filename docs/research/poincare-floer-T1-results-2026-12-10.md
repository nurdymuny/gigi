# T1 failed: the "triplet" was three crossings, and β is not symmetric

Bee Rosa Davis · 10 December 2026 · Results of T1, scored against
[`poincare-floer-T1-triplet-prereg-2026-12-10.md`](poincare-floer-T1-triplet-prereg-2026-12-10.md) (88b2acc8),
committed before its code. Code: `t1_triplet.py` (f7f7a526). Receipts: `t1_triplet.json`; the post-hoc crossing list
is `t1_followup_crossings.json`.

**T1 fails as registered.** S0 and S1 pass; D and F fail. The hypothesis I wrote into F3's note and Chapter 7 (that
three of F3's four flips are one icosahedral family) is wrong, and both are corrected.

## The gates

| check | requirement | result |
| --- | --- | --- |
| S0, conventions | every rotation with matching gauge commutes with $K_\alpha$ | **passed**, $1.2\times10^{-13}$ (convention: transposed frame and basis maps) |
| β's symmetries | rotations $g$ with $T_g\beta=\beta$ to $10^{-6}$ | **only the identity**. Every other rotation leaves a relative residual of order 1 ($0.60$–$1.26$), even with the best gauge rotation |
| S1 | the symmetries found commute with $K_\beta$ | passed, trivially ($3.6\times10^{-15}$, identity only) |
| **D, degeneracy** | the three eigenvalues at $s^*=0.538891$ agree to $10^{-9}$ | **failed**: $0$, $0.0376$, $0.0750$. The spread stays $0.074$–$0.076$ from $s=0.52$ to $0.56$ |
| **F, family** | an irreducible 3-dimensional character of the symmetry group | **failed**: with only the identity, every 3-dimensional space "matches" trivially, so nothing is identified |

The lone crossing at $s=0.499427$ is a single, non-degenerate crossing (spread $0$; next eigenvalue $0.645$).

## Why I was wrong

F3's locator scanned the path in steps of $0.05$ and bisected to the **first** change of the negative count in each
step, then recorded the whole step's change at that point. Three crossings between $s=0.50$ and $0.55$ were reported
as "three at $0.538890$". The convergence across truncations was real, but it was the convergence of the first
crossing only. I read a reporting artifact as a degeneracy, and wrote "almost certainly" symmetry. The method is
mine to fix: a locator must subdivide until every step holds one crossing.

## The corrected crossings (post hoc)

At $J_K=36$, on a 401-point grid with every changing step subdivided 50 times and then bisected:

| crossing | $s$ | net change (negative to positive) |
| ---: | ---: | ---: |
| 1 | 0.4994275 | $-1$ |
| 2 | 0.5388906 | $-1$ |
| 3 | 0.5411749 | $-1$ |
| 4 | 0.5434476 | $-1$ |

The total is $-4$. **F3's result is unchanged.**

## What I learn

- **β is lopsided.** No rotation of the sphere, combined with any constant relabelling of the field, maps it to itself.
  This agrees with its Hessian's six zero modes: three rotations and three relabellings all move it, none fixes it.
  - Rotating a flat connection always gives a flat connection of the same class, related by a gauge transformation
    that varies from point to point. The class is as symmetric as the sphere; this representative, and the straight
    path from $\alpha$ to it, are not.
- **The anatomy of the gap is four single vibrations,** not "one plus a family of three".
- **A post-hoc observation, not a claim.** Crossings 2–4 are nearly evenly spaced ($0.00228$, $0.00227$), with
  eigenvalues $0$, $0.038$ and $0.075$ at the first. That is the pattern of a level that is three-fold at the
  symmetric end ($\alpha$, where the spectrum carries the full rotational degeneracy), split evenly by a small
  symmetry-breaking term. Whether that is what happens would be its own registered test.

## Corrections made

- [`poincare-floer-F3-results-2026-12-10.md`](poincare-floer-F3-results-2026-12-10.md): the crossing description, the
  anatomy, and the "next" list.
- HELIKE Chapter 7 (*A Calibrated Instrument*): the crossing sentences, the triplet paragraph, the anatomy in "Why the
  road matters", the "Not yet" item, and the Receipts row. Book v6.5.
