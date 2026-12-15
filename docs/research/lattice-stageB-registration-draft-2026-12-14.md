# Stage B: does the lattice converge? (draft registration)

Bee Rosa Davis · 14 December 2026 · **Approved on 15 December as a two-level pilot, with Amendment 1 (at the end). The
registration is the draft below as amended; where they differ, the amendment rules. No stage B spectrum was computed
before approval.**

*(Original status line: draft for my review; no stage B spectrum has been computed.)*
- The predictions below become the registration once I approve them. Changes after that are numbered amendments.
- Built so far, with receipts in `research/lattice-bridge-20261214/`:
  - the refined lattice, `stageB_complex.py` → `stageB_complex.json`;
  - its geometric weights, `stageB_stars.py` → `stageB_stars.txt`.

## In plain words

**Why stage B.** Gauntlet A tested one lattice, the 600-cell with 120 points, against the exact smooth answer on the
round sphere, and it passed. But one lattice cannot tell me whether it is converging to the right answer or is close by
luck. Stage B builds a finer lattice with the same symmetry and asks whether the errors shrink as they should.

**The ladder.** Level 0 is the 600-cell. Level 1 adds its 720 edge midpoints and 600 cell centres, all on the sphere, and
joins the 1,440 points by their convex hull. That is symmetric by construction, and roughly halves the link length.

**One change of scheme.** The 600-cell's triangles are all alike, so its action needed no weights, and gauntlet A fitted
one overall scale ($c=30.31$). Level 1's triangles and links come in several kinds, so the action and the inner product
must carry geometric weights: the circumcentric Hodge stars of discrete exterior calculus. With them the lattice should
give eigenvalues in absolute units, with nothing fitted. Level 0 is re-run in the same scheme to give the baseline.

**What would count.**
- Every low smooth mode is still named on level 1.
- The errors fall by the registered factor.
- The 0.036 gap at $s=\tfrac12$, which the smooth theory says must close, closes by the same factor.

## 1. The ladder (built and checked; receipts above)

| | level 0 (600-cell) | level 1 |
|---|---|---|
| points | 120 | 1,440 (120 vertices, 720 edge midpoints, 600 cell centres) |
| links / triangles / tetrahedra | 720 / 1,200 / 600 | 12,240 / 21,600 / 10,800 |
| symmetry types of points / links / triangles | 1 / 1 / 1 | 3 / 5 / 4 |
| link-field dimension (Hessian size) | 2,160 | 36,720 |
| link arc lengths | $\pi/5=0.628$ | 0.232 to 0.388 |
| hull facets all simplices; complex invariant under $\Gamma=2I\times2I$ | yes | yes (no degenerate facet) |
| triangle weight $\star_2$ | 1.5255 | 0.334 to 6.167, all positive |
| link weight $\star_1$ | 0.18209 | 0.000164 to 0.170, all positive |

**Copies per content on level 1.** These are exact, from characters. The slice copies (link copies minus gauge copies)
of the low contents are:

| content | $1\boxtimes1$ | $2\boxtimes2$ | $3\boxtimes3$ | $1\boxtimes5$, $5\boxtimes1$ | $2\boxtimes4s$, $4s\boxtimes2$ | $4s\boxtimes4s$ | $1\boxtimes3$ |
|---|---|---|---|---|---|---|---|
| copies | 6 | 18 | 42 | 24 each | 36 each | 72 | 12 |

**A warning: one link type is nearly degenerate.** Its weight is 0.000164, a hundred times smaller than the next. Around
those links the circumcentres of the surrounding tetrahedra nearly coincide, so the triangulation there is close to
flipping. It is consistent, but it may ill-condition the inner product and slow convergence.

**The scale check (level 0).** The geometric scheme predicts the 600-cell's overall scale as $4\star_2/\star_1=33.51$.
Gauntlet A measured $c=30.31$ by calibrating on the lowest mode. The 10.6% difference is the 600-cell's own discretisation
error at $s=0$: in absolute units, its lowest mode reads about 10% high.

## 2. The scheme

| piece | definition |
|---|---|
| action | $S=\sum_t w_t\,(1-\tfrac12\mathrm{Re\,tr}\,W_t)$, with $w_t=4\star_2(t)$, so that $S\to\tfrac12\int\lvert F\rvert^2$ |
| background | $U_{xy}=(x^{-1}y)^s$, the transport of $A=s\theta$ along the geodesic link |
| inner product on link fields | $\langle X,Y\rangle=\sum_e\star_1(e)\,X_e\cdot Y_e$ |
| slice | $\{X: G^{\top}M_1X=0\}$, with $M_1=\mathrm{diag}(\star_1)$ |
| eigenproblem | $PHP\,X=\lambda\,PM_1P\,X$ on the slice |

- **Hessian.** Built sparse, triangle by triangle, from the same formulas as Square 3's dense one. It is checked against
  Square 3 on level 0, and against finite differences of the action.
- **Symmetry.** The same character projectors (class sums), applied as sparse operators; only the low contents are
  needed.
- **Bridge.** The same exact transport map, $X_e=\int_0^1\mathrm{Ad}(e^{\tau sY_e})B_e(\tau)\,d\tau$, on every link.
- **Smooth reference.** The builder, which the curl note's closed form reproduces: on each block,
  $PHP=4s\,r(r+1)+4(1-s)\,\ell(\ell+1)-8s(1-s)+2(2s-1)P(\ast D_A)P$.

## 3. Predictions (to be scored after approval)

The grid is $s\in\{0.2,0.35,0.5,0.65,0.8\}$ and the lowest eight smooth slice clusters at each $s$, as in the bridge, with
the $(2,1)$ pair at $s=\tfrac12$ as one group. Errors are absolute: $\lvert\lambda^{\rm lat}-\lambda^{\rm smooth}\rvert$,
with no fitted scale.

**B0, controls (both levels, gated as controls).**
- (a) Commutation with the symmetry actions, $\le10^{-11}$ relative.
- (b) The sparse Hessian against finite differences of the action, $\le10^{-6}$ relative.
- (c) Content dimensions equal the character prediction.
- (d) $\mathrm{rank}\,G$ equals 3 × the number of points at interior $s$.
- (e) The mirror $s\leftrightarrow1-s$, with labels exchanged, $\le10^{-10}$.
- (f) Level 0 in the geometric scheme equals gauntlet A's spectrum times $33.51$, the uniform weight ratio, to $10^{-10}$.
- (g) The bridge's content and dimension checks, as in I0.

**B1, naming on level 1.**
- All eight clusters are named at every $s$ ($\Omega\ge0.75$), by distinct eigenlines.
- Inside $3\boxtimes3$ the order is right at the four scored points.

**B2, convergence.**
- For the eight clusters at each of the five values of $s$ (40 cluster-points), the error falls from level 0 to level 1
  by a factor of at least 2.5 at 30 or more of them.
- The link length roughly halves. A second-order scheme predicts a factor near 4, a first-order one near 2; 2.5 sits
  between.
- I will report, for each cluster, the measured order $p=\log(e_0/e_1)/\log(h_0/h_1)$, with $h$ the mean link arc length.

**B3, the gap at $s=\tfrac12$.**
- The split of the $(2,1)$ pair, about 0.040 in absolute units on level 0 (gauntlet A's 0.0364 × 33.51/30.31), shrinks
  by a factor of at least 2.5 on level 1.
- The smooth tie is exact, so the split is pure discretisation error and should shrink at B2's rate.

**B4, reported.**
- The absolute scale: the level-1 lowest mode at $s=0$ against the smooth 4.
- Where the aliases sit.
- The conditioning of $M_1$ and the largest generalised eigenvalue: the price of the nearly degenerate link type.
- Run time and memory.

## 4. Risks I can already see

- **Two levels cannot fix a rate.** B2 tests "falls by the registered factor", not "converges at order $p$". Level 2,
  about ten times larger again, is the follow-up, and the same sparse, symmetry-blocked machinery should reach it.
- **The nearly degenerate link type.** Its effect is reported under B4. If it breaks B2, the remedy is a different
  symmetric point set, as an amendment.
- **Consistency of the Wilson action on uneven meshes.** It may be only first-order there. The 2.5 threshold is chosen to
  tell the two cases apart honestly.

## 5. For my review

1. Is level 1 the right refinement, or should it be a different symmetric point set (for example, one without the nearly
   degenerate links)?
2. Is the geometric (circumcentric) scheme the right action and inner product? The alternative is the Whitney-form
   simplicial gauge theory of Christiansen and Halvorsen, which has a convergence theory but a heavier action.
3. Are the thresholds right: a factor of 2.5, at 30 of 40 points, and the same for the gap?

## Amendment 1 (my review, 15 December 2026, before any stage B spectrum)

I read the pushed draft and reproduced the mesh counts and link lengths; I did not compute a spectrum. Stage B is
approved as a **two-level pilot**, with these changes. Receipts: `stageB_amend_numbers.py` → `stageB_amend_numbers.txt`,
from geometry and from level-0 data already published.

**A1. Keep the mesh; the weak link becomes a control.**
- The link weights span about 1,037× ($0.000164$ to $0.170$). That warrants checking, but it is not a reason to discard
  the mesh before learning anything from it.
- **B0(h):** the weights respect the symmetry: $\star_1$ is constant on each $\Gamma$-orbit of links and $\star_2$ on
  each orbit of triangles, to $10^{-12}$.
- **B0(i):** the low eigenpairs are numerically resolved in the weighted inner product. For every eigenpair used in
  scoring:
  - $M_1$-orthonormality to $10^{-10}$;
  - a relative residual $\lVert(Z^\top HZ-\lambda Z^\top M_1Z)u\rVert/(\lVert Z^\top HZ\rVert\,\lVert u\rVert)\le10^{-10}$;
  - the residual bound on the eigenvalue at most $10^{-8}$ absolute.

  $\mathrm{cond}(Z^\top M_1Z)$ is reported.
- **If B0(h) or B0(i) fails, I stop before scoring.**
- **The mesh will not be changed after seeing a spectrum.** The draft's remark that a different point set could replace
  it as an amendment is withdrawn.

**A2. Keep the weighted Wilson action at both levels.** It gives the cleanest comparison with gauntlet A.
Christiansen–Halvorsen remains the fallback, but their consistency result is not a convergence theorem for gauge-slice
Hessian eigenvalues.
- **The eigenproblem, stated unambiguously.** For a basis $Z$ of $\ker(G^\top M_1)$ (within each content), solve
  $$Z^\top HZ\,u=\lambda\,Z^\top M_1Z\,u .$$
  The eigenlines are $Zu$, normalised in $M_1$.
- **Overlaps use the same $M_1$ inner product.** A mapped smooth field is projected onto $\mathrm{span}\,Z$
  $M_1$-orthogonally and $M_1$-orthonormalised. Then $\omega_k=\mathrm{tr}(T_q^\top M_1L_kL_k^\top M_1T_q)/(m\dim)$.
- **B0(f), at full precision.** The level-0 eigenvalues in the weighted scheme equal gauntlet A's raw eigenvalues times
  the full-precision weight ratio $4\star_2/\star_1=33.5108350559955$, to $10^{-10}$ relative. The rounded 33.51 is not
  used.
- **Wording.** The 10.6% between 33.51 and gauntlet A's fitted 30.31 is an *observed scale mismatch*. It is not yet
  proof that the 600-cell's coarseness alone caused it.

**A3. B2 is replaced.**
- **The mesh size $h$ is frozen as the maximum link arc length:** $h_0/h_1=0.628319/0.388140=1.6188$. (The mean shrinks
  by 2.0682; a 2.5× drop would read as order 1.26 by the mean and 1.90 by the maximum.)
- **Pilot target.** The level-0 error over the level-1 error is at least **2.06**: observed order 1.5 by the maximum,
  since $1.6188^{1.5}=2.0596$.
- **The comparisons: 23.** These are the eight lowest clusters at $s=0.2$ and $s=0.35$, and seven groups at $s=\tfrac12$
  with the $(2,1)$ doublet as one group, its error the larger of its two.
  - $s=0.65$ and $0.8$ are exact mirror copies, counted once.
  - Their level-0 errors (weighted scheme) are listed in the receipt, from 0.0397 to 0.6194.
  - A cluster not named on level 1 counts as a miss.
- **Pass: at least 18 of 23.**
- **Near zero.** The absolute tolerance is $\tau=0.02$, half the smallest level-0 error. A comparison whose level-0
  error is at most $\tau$ passes if and only if its level-1 error is at most $\tau$. From the level-0 data, no comparison
  qualifies now.
- **Reported, not gated.**
  - The strict count: at $s=\tfrac12$, $2\boxtimes4s$/$4s\boxtimes2$ and $1\boxtimes5$/$5\boxtimes1$ are mirror
    partners of each other with identical values, so 21 of the 23 comparisons are independent. The result is also given
    on those 21.
  - The observed order $p$ for each comparison, by both $h_{\max}$ and $h_{\rm mean}$.

**A4. B3 gets its own target.**
- The question: does the identified midpoint split fall from **0.040206** (level 0, weighted scheme) to **0.020 or
  less**? The split is between the two level-1 lines named, as a group, by the $(2,1)$ doublet with $\Omega\ge0.75$.
- The solver uncertainty on the split must be at most $10^{-6}$, well below that change.
- The gap is **not** required to shrink at the rate of the individual eigenvalue errors.

**A5. What the outcome means.**
- **A miss** means this mesh pair and this scheme did not earn the registered improvement.
- **A pass** means a third level and a proof are worth the investment.
- **Neither** establishes a convergence rate, and stage D does not assume one from these measurements.

The draft's sentence that a miss would show the scheme is wrong is withdrawn.
