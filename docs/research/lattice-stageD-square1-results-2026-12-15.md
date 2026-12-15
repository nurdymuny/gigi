# Stage D, square 1: the midpoint doublet on one mesh (results)

Bee Rosa Davis · 15 December 2026 · Results of the registered square
([registration](lattice-stageD-square1-registration-2026-12-15.md), `b6f66e07`). Every script was committed before its
level-1 run: the certification (`76988df8`), the registered enclosure method (`e5ce7581`, fixed in `6254a789`) and a
post-hoc supplement (`6b59abdb`). The order matters, and the disclosures below give it. Receipts are in
`research/lattice-bridge-20261214/`; the scoring is `stageD_square1_score.py` → `stageD_square1_score.txt`.

## In plain words

**The two modes are the right two modes.** At $s=\tfrac12$ the smooth theory has an exact double level at 6. On the
level-1 mesh the lattice puts two modes near it, and every structural claim about them is now certified, about the
exact weighted-Wilson operator on the exact mesh with every rounding step carried:
- they have opposite mirror parities: the lower line is $+1$, the upper one $-1$;
- nothing hides below them in the block: no eigenvalue below 6, exactly these two lines below 40, and the next line is
  above 79;
- they are the transported smooth pair: the largest angle between them has $\sin\theta_{\max}\le0.00946$.

**Both errors are real, and pinned.** The centre error and the split are each enclosed to about $10^{-7}$:

| | certified interval | width |
|---|---|---|
| centre error $c$ | $[0.0550898353,\ 0.0550899477]$ | $1.1\times10^{-7}$ |
| split $d$ | $[0.0073873836,\ 0.0073876085]$ | $2.2\times10^{-7}$ |

Both are certified positive. The mesh puts the pair 0.0551 too high and breaks the tie by 0.0074, and those numbers are
properties of the mesh at this background (see below), not of the solver.

**I registered a tighter pin and missed it.** I predicted widths of at most $10^{-8}$; they came out 11 and 22 times
wider. The width comes from my certificate's own double-precision arithmetic, not from the mesh. Everything the mesh,
the weights and the background contribute is about $10^{-11}$ or less. Even so, the widths are $5\times10^5$ and $3\times10^4$
times smaller than the errors they enclose.

**One thing I did not expect.** On the refined mesh the background at $s=\tfrac12$ is not quite a critical point of
the lattice action.
- On the 600-cell, symmetry forces criticality. The only invariant direction is $d/ds$, which the mirror flips.
- The refined mesh has an invariant direction that the mirror does not flip, and the action has a slope along it. That
  slope is 4.3% of the slope at $s=0.35$, where even the smooth background is not critical.
- The slope couples the doublet to the gauge directions with strength $2.4\times10^{-4}$: 3.2% of the split and 0.4% of
  the centre error.

The problem I certified is well defined. But at a non-critical background its answer depends, at first order in that
coupling, on which gauge slice is used.

**What level 2 is for.** By the registered reading (§5), the obstacle on this mesh is approximation, not identification
or excluding modes. Level 2 should be a focused run against $c$ and $d$, and a larger eigensolve will not be needed for
identification. Before registering it, I need to decide the background: keep the restricted sphaleron, or relax to the
lattice's own critical point. On level 1 that relaxation is a one-variable problem. I'd run it as a short registered
square first.

## Scoring

| | registered prediction | result | verdict |
|---|---|---|---|
| (a) | opposite parities | line at 6.051396: $+1$; line at 6.058784: $-1$; trace errors $\le0.206$ and $\le0.464$ (decisive below 0.5) | pass |
| (b) | $\mathrm{count}(6.0)=0$, $\mathrm{count}(40)=18$, $\mathrm{count}(79)=18$ | 0, 18, 18, each certified; smallest $\lvert$eigenvalue$\rvert$ of $K(\sigma)$: $2.6\times10^{-3}$, $2.0\times10^{-3}$, $9.9\times10^{-4}$, against perturbation radii $\le1.8\times10^{-9}$ | pass |
| (c) | $\sin\theta_{\max}\le0.02$ (about 0.01 expected) | $\le0.009460$; computed directly 0.009454319 | pass |
| (d) | $c$ and $d$ in intervals of width $\le10^{-8}$ containing 0.05509 and 0.007387; $c>0$, $d>0$ | intervals above; widths $1.12\times10^{-7}$, $2.25\times10^{-7}$; both positive | signs pass; **widths miss** (11×, 22×) |

Supporting count: one line lies below the midpoint 6.055090, certified ($\mathrm{count}=9$).

**Containment in (d).** The registered numbers were the pilot's values rounded to four significant figures. The
unrounded pilot values, 0.055089891493 and 0.007387496076, lie inside the certified intervals. Read literally as exact
decimals, 0.05509000 and 0.00738700 lie just outside, because the intervals are narrower than that rounding. I score
containment against the pilot's values.

## The error budget, with its largest term

The enclosures use the registered method. A trial value $\sigma$ near a line is certified as an endpoint when a
bordered-inertia count there is decisive: the bordered matrix $K(\sigma)$ has no eigenvalue within its perturbation
radius of zero. The half-width $\eta$ of an enclosure is that radius divided by how fast $K$'s smallest eigenvalue moves
with $\sigma$.

| layer | term | size |
|---|---|---|
| inputs | weights $\star_1$, $\star_2$ from exact points (50-digit intervals, one per orbit) | $2.7\times10^{-16}$, $1.5\times10^{-14}$ |
| | background $U$ at $s=\tfrac12$ (intervals; square root only) | $6.8\times10^{-16}$ per entry (carried as $10^{-15}$) |
| operators | $\lVert H-H_{\rm exact}\rVert$, $\lVert G-G_{\rm exact}\rVert$ | $1.0\times10^{-11}$, $2.4\times10^{-14}$ |
| block basis | distance to the exact $3\boxtimes3$ block (links; gauge) | $5.7\times10^{-13}$; $2.8\times10^{-13}$ |
| reduced matrices | $e_A$ = rounding of $V^\top HV$ $7.4\times10^{-10}$ + basis $1.6\times10^{-10}$ + operator $1.0\times10^{-11}$ | $9.1\times10^{-10}$ |
| | $e_B$, $e_C$ | $1.2\times10^{-12}$, $4.8\times10^{-12}$ |
| inertia radius | bordered eigensolve's own residual and orthogonality bound $8.6\times10^{-10}$ + $e_A$ + $\sigma e_B$ + $2e_C$ | $1.8\times10^{-9}$ |
| slope | how fast $K$'s smallest eigenvalue moves with $\sigma$ (0.18 on level 0) | 0.0503 |
| half-width | radius / slope = $3.6\times10^{-8}$, rounded up to the registered grid ($10^{-k/4}$) | $5.62\times10^{-8}$ |

**Largest term:** the bordered eigensolve's own bound ($8.6\times10^{-10}$), with the rounding of the reduced Hessian
product a close second ($7.4\times10^{-10}$). Together they are about 90% of the radius, and both belong to the
certificate's arithmetic. To reach $10^{-8}$, the radius would have to shrink by roughly an order of magnitude: about 7×
for $c$ and 14× for $d$, before rounding up to the grid. Accumulating the reduced products and
the bordered residual in compensated (double-double) arithmetic, and bounding the orthogonality defect by its spectral
norm rather than 486 times its largest entry, should do that. I have not run it.

## The angle

The supplement recomputed the angle with every term computed. The sine comes directly from the part of the pair
outside the transported subspace, not from cosines near 1:

| term | size |
|---|---|
| computed $\sin\theta_{\max}$ | 0.009454319, rounding $\pm3.5\times10^{-10}$ |
| computed pair vs exact pair (Davis–Kahan; certified gap to the next line, above 79) | $5.7\times10^{-6}$ |
| image: quadrature (24-point Gauss–Legendre, Bernstein ellipse, $\rho=120$) | $2.4\times10^{-79}$ per field |
| image: $\exp(\tau Y)$ by eigendecomposition (from its residual) | $1.5\times10^{-12}$ per field |
| image: smooth vectors (from the builder's constraint residuals) | $2.5\times10^{-11}$ per field |
| image: remaining arithmetic, componentwise | $1.7\times10^{-11}$ |
| image subspace after Wedin ($\sigma_{18}=11.34$, $\sigma_{19}=8\times10^{-14}$), $M_1$ geometry (condition 1037) and the slice projection | $5.1\times10^{-10}$ |
| block basis and slice | $3.1\times10^{-9}$ |
| exact $M_1$ vs its double copy | $3.3\times10^{-12}$ |
| **certified bound** | $\sin\theta_{\max}\le0.009460$ |

As a cross-check, I recomputed the image independently, with 48 nodes and the Hermitian eigensolver. It agrees to
$\sin=1.7\times10^{-15}$.

## The background is not a critical point on level 1 (unregistered finding)

| | level 0 | level 1 |
|---|---|---|
| $\lVert\nabla S\rVert$ at $s=\tfrac12$ ($M_1^{-1}$ norm) | $4.0\times10^{-14}$ | 0.2218 |
| $\lVert\nabla S\rVert$ at $s=0.35$, for scale | | 5.192 (ratio 0.043) |
| invariant ($1\boxtimes1$) link block | 1 dimension: $d/ds$, mirror-odd | 6 dimensions: 1 mirror-even, 5 odd |
| doublet–gauge coupling | $6\times10^{-14}$ | $2.38\times10^{-4}$ (0.032 of $d$, 0.0043 of $c$) |

- **Where the gradient points.** It lies entirely in the invariant block (share 1.000000), in its one mirror-even
  direction (odd part $2\times10^{-12}$). $dS/ds$ vanishes, as the mirror requires ($-1.6\times10^{-13}$).
- **Checks on the gradient.** Central differences confirm the analytic gradient to five digits:
  - along an invariant direction, $7.789177\times10^{-4}$ against $7.789127\times10^{-4}$;
  - along a random direction, $-1.297188\times10^{-5}$ against $-1.297168\times10^{-5}$.
- **Why.** On the 600-cell the only invariant direction is $d/ds$. The mirror flips it, so the gradient must vanish at
  $s=\tfrac12$. The refined mesh has six invariant directions. The mirror flips five of them, as it flips $d/ds$, but not
  the sixth, and the action has a slope along that one.
- **Consequence.** $H$ no longer annihilates gauge directions. The slice problem is still well defined, and it is what
  was registered and certified. But a different gauge slice would change its eigenvalues at first order in the
  coupling.
- **Relaxing the background is cheap.** By symmetric criticality, a critical point among the configurations that keep
  all the symmetry is a critical point of the action. Near the background those configurations form a one-parameter
  family along the mirror-even direction, and there are no invariant gauge directions. So relaxing to the lattice's own
  sphaleron is a one-variable root-finding problem.

## What it means for level 2

**By the registered reading (§5):** counts, parities, angle and signs are all certified, with widths about $10^{-7}$,
far below $c$ and $d$. So the obstacle on this mesh is approximation. The energy error and the broken tie are properties
of the level-1 mesh and scheme, not of the solver or the identification. A larger eigensolve is not what level 2 needs.

**Two choices to fix before registering level 2:**
1. **Background.**
   - Keep the restricted sphaleron, as here and in stage B: it is comparable across levels, but on refined levels it
     is slice-dependent at first order.
   - Or relax to the lattice sphaleron: a gauge-invariant spectrum at each level.

   I'd register a short square on level 1 first: relax, re-certify the doublet, and report how far $c$ and $d$ move.
   If they move by much less than the level-1 to level-2 change we want to see, keep the restricted background.
2. **Width.** If level 2 needs widths below $10^{-8}$, the certificate needs compensated arithmetic (above). For
   measuring $c$ and $d$, the present arithmetic is enough.

**Either way:** one block, one mesh, not a convergence theorem.

## Disclosures, in order

1. **The enclosure method.**
   - The first committed script (`76988df8`) enclosed $\lambda_1,\lambda_2$ by full-space residuals (Kahan), instead of
     the registered endpoint counts (§3, "enclosures"). I treated that as a design choice and did not flag it as a
     deviation.
   - On level 0 the two methods agree, because the background there is critical. On level 1 the full-space residual
     contains the gauge coupling above. Those enclosures, of the full problem rather than the registered slice problem,
     came out with radii $1.5\times10^{-4}$ and $3.0\times10^{-4}$: valid, but loose.
   - After seeing that, I wrote the registered method as its own script (`e5ce7581`), committed before its run.
   - Its first level-1 run aborted. The $\eta$ grid began at 0.01, above the 0.0074 separation, and the loop stopped at
     its first failure. I fixed it (`6254a789`: scan the whole grid, keep the smallest certified $\eta$), committed
     before the rerun. The enclosures scored above are from that rerun.
2. **Two fixed allowances in the first script's angle.** It allowed $10^{-12}$ for the image and $10^{-12}$ for
   rounding without computing either. The computed values are $5.1\times10^{-10}$ and $3.5\times10^{-10}$. The bound is
   unchanged at its printed precision, because the pair term ($5.7\times10^{-6}$) dominates. The registered Bernstein
   bound for the quadrature was also first computed in the supplement.
3. **The parity bounds use the first script's full-problem radii.** They remain valid for the slice problem: its
   residual is the smaller, projected one, and the certified slice enclosures lie inside the full-problem ones. They are
   loose (0.206, 0.464): the trace error is at most $6\sin^2$ of the angle, and I used $6\sin$.
4. **Containment in (d)** is scored against the pilot's unrounded values (above).
5. **Environment.** The measurement image has no mpmath. I mounted mpmath 1.3.0 read-only from a local environment for
   the interval arithmetic.

## Receipts

| file | what |
|---|---|
| `stageD_square1.py` → `stageD_square1_level1.json`, `.log` | certification: budget inputs, counts, Kahan enclosures (deviation 1), parities, angle |
| `stageD_square1_registered_enclosure.py` → `stageD_square1_registered_level1.json`, `.log` | the registered enclosures (endpoint counts) and the coupling diagnostic |
| `stageD_square1_supplement.py` → `stageD_square1_supplement_level1.json`, `.log` | budget term by term, the angle with every term computed, criticality |
| `stageD_square1_*_level0_dev.json` | the level-0 development runs |
| `stageD_square1_score.py` → `stageD_square1_score.txt` | the scoring above, read from the receipts |
