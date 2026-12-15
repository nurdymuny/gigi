# Stage D, level 2: the midpoint doublet on a finer mesh, restricted to restricted (results)

Bee Rosa Davis · 15 December 2026 · Results of the registered run
([registration](lattice-stageD-level2-registration-2026-12-15.md), approved with Amendment 1 `be61562f`; Amendment 2,
wording only, `eaf14d62`).
- The script and its level-1 validation were committed before the level-2 run (`eaf14d62`).
- Receipts are in `research/lattice-bridge-20261214/`; the scoring is `stageD_level2_score.py` →
  `stageD_level2_score.txt`.

## In plain words

**Level 2 earns the improvement, at the prescribed field.** The pair was identified first:
- overlap with the transported smooth doublet: $\sin\theta_{\max}\le0.0022$;
- one line of each mirror parity;
- no line below 5 and exactly two below 7.

Then it was scored:

| | level 1 (certified) | level 2 (certified) | at least this many times smaller |
|---|---|---|---|
| centre error | $[0.0550898,\ 0.0550899]$ | $[0.0097566,\ 0.0097578]$ | 5.64 |
| split | $[0.0073874,\ 0.0073876]$ | $[0.0017691,\ 0.0017713]$ | 4.17 |

Both registered gates pass, and both stronger targets (halving, to 0.0275 and 0.0037) are met. Neither of the following
was required, but both still hold: the two lines (6.00887 and 6.01064) sit above 6, and the even line is still the lower
one.

**What this is not.**
- It is not a convergence rate: these are two fixed meshes, made by different refinement rules.
- It is not a claim about the lattice's own critical point: the background is the prescribed field, unrelaxed.
- It covers one block.

**The gradient fell; the coupling did not.**

| | level 1 | level 2 |
|---|---|---|
| gradient $\lVert\nabla S\rVert$ | 0.222 | 0.136 |
| doublet–gauge coupling | $2.38\times10^{-4}$ | $2.44\times10^{-4}$ |
| coupling as a fraction of the split | 3.2% | 13.8% |

- The ratio rose because the split shrank, not because the coupling grew. That is exactly the case that made me drop the
  ratio trigger.
- On level 1 the coupling was also $2.4\times10^{-4}$, yet relaxing moved the split by at most $4.6\times10^{-6}$. So the
  coupling's size does not predict the shift.
- Even so, the coupling is now a seventh of the split. Before any claim about the physical spectrum, the relaxation
  effect at level 2 has to be measured separately.

**The reduction held.**
- The Hessian, the mass, the gauge map and $G^\top M_1$ all carry the weight subspaces into themselves to about
  $10^{-14}$.
- The mirror preserves them.
- All 52 gauge constraints are independent: the smallest singular value is 0.024 against an error radius of
  $9\times10^{-12}$.
- So a count of 2 in the 392-dimensional problem is a count of 18 in the original block.

## Identification, before scoring

| | registered | result | verdict |
|---|---|---|---|
| controls | the weighted maps respect the reduction; the mirror preserves it; 52 independent constraints | residuals $\le9.6\times10^{-15}$; mirror intertwines the gauge map to $6.7\times10^{-16}$; constraint rank 52 (smallest singular value $2.415\times10^{-2}$ against 10 × radius $8.7\times10^{-11}$) | pass |
| I1 | overlap $\sin\theta_{\max}\le0.02$ | $\le0.002188$ (computed 0.002163624; level 1: 0.009454) | pass |
| I2 | one copy of each parity in $[5,7]$, order free | even part (175 copies, 17 constraints): 1 line in the window, and it is the lower one; odd part (217, 35): 1 line | pass |
| I3 | $N(5)=0$ and $N(7)=2$, each certified | 0 and 2, each certified (smallest $\lvert$eigenvalue$\rvert$ $1.7\times10^{-3}$ and $1.2\times10^{-3}$, against radius $\le9.8\times10^{-9}$) | pass |

Supporting counts: $N(6)=0$, $N(40)=2$, $N(79)=2$, and one line below the midpoint 6.009757. The next lines in the block
are at 111.19 and 111.22; on level 1 they were at 80.02 and 80.50.

## Scoring

| | level 1 lower bound (square 1) | level 2 | gate | stronger target |
|---|---|---|---|---|
| $\lvert c\rvert$ | 0.0550898353 | $c\in[0.0097566492,\ 0.0097577739]$ | pass (upper bound below) | met: below 0.0275 |
| $d$ | 0.0073873836 | $d\in[0.0017690945,\ 0.0017713439]$ | pass | met: below 0.0037 |

- **The lines:** 6.0088721020 and 6.0106423212, enclosed per line with half-width $5.6\times10^{-7}$.
- **Ratios:** level 1's lower bound over level 2's upper bound is 5.646 for $\lvert c\rvert$ and 4.170 for $d$.
- These are certified "at least" factors between two fixed meshes, not a rate. The longest link shrank 1.991× (geodesic
  arcs).

## The error budget

| layer | term | size |
|---|---|---|
| inputs | points; $\star_1$ (21 link orbits); $\star_2$ (27 triangle orbits); the background | $6.3\times10^{-16}$; $4.1\times10^{-16}$; $8.2\times10^{-14}$; $7.1\times10^{-16}$ |
| operators | $\lVert dH\rVert$, $\lVert dG\rVert$ | $7.65\times10^{-12}$, $8.74\times10^{-14}$ |
| weight bases | links (the smaller of Wedin's $2.7\times10^{-9}$ and the residual bound); gauge | $2.6\times10^{-12}$; $5.7\times10^{-13}$ |
| reduced matrices | $e_A$ = rounding of $V^\top HV$ $6.6\times10^{-9}$ + basis $1.6\times10^{-9}$ + operator $7.6\times10^{-12}$ | $8.2\times10^{-9}$ |
| | $e_B$, $e_C$ | $2.9\times10^{-12}$, $8.7\times10^{-12}$ |
| inertia radius | at the window and the lines | $\le9.8\times10^{-9}$ |
| half-width | on the registered grid | $5.6\times10^{-7}$ |

**The overlap, term by term:**
- computed sine 0.002163624, with rounding $\pm4.9\times10^{-12}$;
- pair against the exact pair (reduced Davis–Kahan; nothing else below 40): $2.4\times10^{-5}$;
- the image: quadrature $1.7\times10^{-93}$ per field (Bernstein, $\rho=300$); Wedin on the weight component
  ($\sigma_2=15.48$ against $\sigma_3=5.5\times10^{-15}$); $M_1$ geometry and the slice projection; together
  $7.8\times10^{-10}$;
- basis and slice: $3.1\times10^{-8}$;
- metric: $1.1\times10^{-7}$;
- **certified bound: 0.002188.**

## Reported, not scored: how off-shell the restricted background is

| | level 1 | level 2 |
|---|---|---|
| $\lVert\nabla S\rVert_{M_1^{-1}}$ | 0.22184 | 0.13582 |
| where it points | entirely in the invariant block, mirror-even | entirely in the invariant block (share 1.000000), mirror-even (odd part $3.5\times10^{-11}$); $dS/ds=1.7\times10^{-13}$ |
| doublet–gauge coupling | $2.3832\times10^{-4}$ | $2.4382\times10^{-4}$ |
| coupling / split | 0.0323 | 0.1377 |

**Reading, as registered:** no threshold on the ratio decides anything. This run stays restricted-to-restricted. Before
any claim about the lattice's own critical point on level 2, the relaxation effect is measured separately.

## Validation before the run (level 1, reduced code against square 1)

- Counts 0, 2, 0, 2, 2, 1 at 5, 7, 6, 40, 79 and the midpoint, as expected.
- One line of each parity, the even one lower, as in square 1.
- Enclosures intersect square 1's. They are sharper, $c\in[0.0550898737,\ 0.0550899093]$, because the reduced problem is
  smaller; that is why Amendment 2 made the criterion intersection rather than containment.
- Overlap 0.009454319, the same computed value as square 1, with bound 0.009455.
- Gradient 0.22184 and coupling $2.383\times10^{-4}$, as in square 1's supplement.

## What it means, and what comes next

- **As registered (§8):** the discretization at the prescribed field improves from level 1 to level 2 for this block, on
  these two fixed meshes. It is not a rate.
- **Before any claim about the physical spectrum, measure the relaxation at level 2.**
  - Level 2's invariant block has 44 link copies and 4 gauge copies, so its symmetric fixed space may be more than
    one-dimensional.
  - If it is, square 1b's one-variable bracket must become a several-variable certificate (for example Krawczyk).
  - The first step is cheap: the orbit–stabilizer dimension count.

## Disclosures

1. **Environment.** Docker's engine still cannot start containers. The run used the host's Python 3.11 (numpy 1.26.4,
   scipy 1.10.1, mpmath 1.3.0), as registered (§6).
2. **Amendment 2** (wording only) was made after the level-1 validation showed sharper enclosures, and before any level-2
   computation.
3. **The weight bases' error.** It is the smaller of two valid bounds:
   - Wedin's theorem from the single projection;
   - the residual under the computed projector, plus the projector's error.

   I added the residual route after the first level-1 validation showed the Wedin bound alone widened the enclosures
   about 50-fold. Both are in the receipts.
4. **Run time:** 18 minutes. Most of it is building the 392-copy weight basis.
5. **Correction after review.** The table first gave the split's factor as "at least 4.2". The certified bounds
   support at least 4.17 (5.646 and 4.170 are the receipts' ratios). "About 4.2" would be fine; "at least 4.2"
   rounded a lower bound up. The verdict is unchanged.

## Receipts

| file | what |
|---|---|
| `stageD_level2.py` → `stageD_level2.json`, `.log` | the level-2 run |
| `stageD_level2_level1_validation.*`, `stageD_level2_level0_dev.*` | validation against square 1, and the level-0 test |
| `level2_complex.py`, `level2_mesh_options.py`, `level2_arc_lengths.py`, `level2_weight_reduction_check.py` (with outputs) | the geometry and the reduction checks behind the registration |
| `stageD_level2_score.py` → `stageD_level2_score.txt` | the scoring above, read from the receipts |
