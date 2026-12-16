# Stage D, level 2b: relaxing the background on level 2 (registration)

Bee Rosa Davis · 15 December 2026 · Registered before the count, the solve, or any spectrum at a relaxed level-2
background. The design is from my review of the [level-2 results](lattice-stageD-level2-results-2026-12-15.md). The code
will be validated on level 1, where square 1b already answered every question, and committed before the level-2 run.

## In plain words

**Level 2 answered the fixed-background question.** At the prescribed field, both errors shrink and both halving targets
pass. The question now is whether that improvement survives when the lattice field moves to its own nearby stationary
point.

**The 13.8% is not a bound.** It is the gauge coupling's ratio to the split. The coupling barely changed between levels;
the split got smaller. The ratio says nothing about how far either line moves when the background relaxes, so it is
reported and nothing more.

**Three gates, in order.**
1. **Count the directions that can actually move.** This count, not the solve, is the first gate. It decides whether
   square 1b's one-variable bracket still applies.
2. **Certify one nearby stationary point.** It is a saddle, not a minimum, and the certificate is a root certificate,
   not an optimiser.
3. **Re-identify the same pair there, then measure how far the centre error and the split moved.** The thresholds are
   fixed now.

The saved level-2 midpoint run is the control.

## 1. Gate 1: the symmetry-and-gauge count

| quantity | definition | method |
|---|---|---|
| $n_{\rm link}$ | dimension of the mirror-even, $\Gamma$-invariant link fields at the level-2 midpoint | orbit and stabilizer, as in square 1b: per link orbit, the trace of the stabilizer average; the mirror's trace on those vectors; certified integers |
| $n_{\rm gauge}$ | dimension of the mirror-even, $\Gamma$-invariant gauge (site) fields | the same count on site orbits, with the mirror acting on sites |
| $r$ | rank of the gauge map $G$ on those gauge fields | singular values of $G$ between orthonormal bases of the two spaces; rank certified when the smallest counted singular value exceeds its error radius and the rest are bounded below it |
| $n=n_{\rm link}-r$ | the directions that can actually move | $r$ is subtracted, not all four invariant gauge copies by default |

**Why subtract the rank.** Mirror-even invariant gauge transformations move the background along directions where the
action is constant. A stationary point is fixed only up to them, so only $n$ directions need solving.

**The branch this decides, registered now:**
- $n=1$: square 1b's scalar bracket, in the gauge-fixed chart below.
- $n\ge2$: one local interval root certificate in that chart (§2).
- $n=0$: cannot happen here. The restricted level-2 background has a nonzero gradient (0.136), lying entirely in the
  mirror-even invariant block, and gauge directions carry no gradient. If the count gives 0, the count is wrong and I
  stop.

## 2. Gate 2: one nearby stationary point, certified

**The chart.**
- $x_1,\dots,x_n$ is an $M_1$-orthonormal basis of the mirror-even invariant link fields that are $M_1$-orthogonal to the
  gauge image: the gauge-fixed part of the symmetry-fixed tangent space.
- The chart is $U(t)=\exp\!\big(\sum_i t_ix_i\big)\,U^0$, link by link. Each $U(t)$ stays in the symmetry-fixed set,
  as in square 1b.

**The equations.**
- $F(t)=\partial S/\partial t\in\mathbb R^n$, computed with the exact derivative of the exponential.
- The root is found by Newton's method in double precision. It is a saddle point, and no minimisation is used.

**The certificate.**
- With $Y$ an approximate inverse of $DF(\tilde t)$, there is exactly one root in the box $\lVert t-\tilde t\rVert_\infty\le r$
  if

  $$\lVert YF(\tilde t)\rVert+\big(\lVert I-Y\,DF(\tilde t)\rVert+\lVert Y\rVert\,L\,r\big)\,r<r,$$

  because then $t\mapsto t-YF(t)$ maps the box into itself as a contraction.
- **Error bounds.** $F(\tilde t)$ and $DF(\tilde t)$ carry rigorous errors: the background is enclosed in 50-digit
  intervals, and the square 1b operator bounds apply. $DF$'s chart term is bounded through the gradient. $L$ is a global
  bound on the third derivatives along the chart, from the same triangle formula as square 1b's $L_3$.
- **When $n=1$** this reduces to square 1b's bracket.
- **Reported:** the smallest box radius certified, and the largest radius on which the root is still unique.

**Full stationarity.**
- At the root, the chart tangents and the gauge directions must together span the whole symmetry-fixed tangent space.
  Rank $n_{\rm link}$ is certified by the smallest singular value against its error.
- Then $dS$ vanishes:
  - on the chart, because $t^\ast$ is a root;
  - on the gauge directions, by gauge invariance;
  - so on the fixed tangent space, and by symmetric criticality in every direction.

**If gate 2 fails**, I stop and report.

## 3. Gate 3: the same pair at the stationary point, and how far it moved

**The control** is the saved level-2 midpoint (`stageD_level2.json`): $c\in[0.0097566492,\ 0.0097577739]$ and
$d\in[0.0017690945,\ 0.0017713439]$, from the same code in the same environment.

**At the relaxed point:**
- The background is enclosed over the whole root box, so the box is carried rather than rounded away.
- Everything is rebuilt: the Hessian, the gauge map and its slice, the weight bases, and the mirror.
- Before any change is scored, the pair is re-identified:
  - the reduction controls;
  - $N(5)=0$ and $N(7)=2$;
  - one line of each mirror parity in $[5,7]$, with neither order prescribed;
  - overlap with the transported smooth doublet, $\sin\theta_{\max}\le0.02$.
- If identification fails, the changes are not scored.

**The changes** are found by interval subtraction from the control:

$$\Delta c=c(U^\ast)-c(U^0),\qquad\Delta d=d(U^\ast)-d(U^0).$$

**Materiality thresholds** are 10% of the current errors:
- $\tau_c=9.75\times10^{-4}$ for the centre;
- $\tau_d=1.77\times10^{-4}$ for the split.

| outcome | condition |
|---|---|
| below, for one quantity | its whole interval lies inside $(-\tau,\tau)$ |
| beyond, for one quantity | its whole interval lies outside $[-\tau,\tau]$ |
| unresolved, for one quantity | its interval straddles a threshold |

| overall | meaning |
|---|---|
| both below | the level-2 improvement holds at the lattice's own stationary point, within materiality |
| either beyond | relaxation is material, and the physical comparison uses the relaxed branch |
| otherwise | unresolved |

**Reported, not scored:**
- relaxed-to-relaxed ratios against square 1b's relaxed level-1 enclosures (level 1's relaxed lower bound over level 2's
  relaxed upper bound, for $\lvert c\rvert$ and $d$);
- the gradient and the gauge coupling at the relaxed point, which should vanish there;
- the displacement $t^\ast$.

## 4. Validation before level 2

On level 1 the same code must reproduce square 1b:
- $n_{\rm link}=1$, $n_{\rm gauge}=0$, $r=0$, $n=1$;
- a root bracket containing $t^\ast=3.395949\times10^{-4}$;
- relaxed enclosures that intersect square 1b's.

The code is committed after that validation and before the level-2 run. The environment is the host's Python 3.11
(numpy 1.26.4, scipy 1.10.1, mpmath 1.3.0), because Docker's engine still cannot start containers.

## 5. Predictions

| | prediction |
|---|---|
| gate 1 | $n_{\rm link}\ge2$, since level 2 has 21 link orbits where level 1 had 5. $n_{\rm gauge}\le4$, the invariant gauge copies. $r=n_{\rm gauge}$, because the gauge map is injective at an irreducible background. So $n\ge2$: my guess is between 4 and 22, most likely around 10, with low confidence. The scalar bracket will not suffice. |
| gate 2 | one stationary point, certified, close to the midpoint. The displacement's size is comparable to level 1's ($3.4\times10^{-4}$ in $M_1$ units); low confidence. |
| gate 3 | the same pair. Both changes fall below materiality: on level 1 relaxation moved the centre by at most $3.0\times10^{-6}$ and the split by at most $4.6\times10^{-6}$, far below these thresholds. My lean is that the centre clears its threshold more comfortably than the split. |

## 6. What the outcome means

- **Both below:** the level-2 improvement survives at the lattice's own nearby stationary point, within materiality. The
  claim widens from the prescribed field to the lattice's own critical point for this block, on these two meshes. It is
  still not a rate.
- **Either beyond:** the fixed-background improvement does not carry over unchanged. The physical comparison is
  relaxed-to-relaxed.
- **Unresolved:** tighten the enclosures before deciding.
- **Gate 1 or 2 fails:** the stationary point is not certified, and no claim about it is made.

## 7. Amendment 1 (after the first level-2 run, before the second)

**What the first run showed** (`stageD_level2b_run1.log`).
- **Gate 1 passed.**
  - There are 15 mirror-even invariant link directions (44 invariant, mirror trace −14, 21 orbits).
  - All four invariant gauge copies are mirror-odd, so the rank subtracted is 0, and n = 15. Subtracting all four by
    default would have given the wrong count, 11.
- **Gate 2 passed.**
  - One stationary point, in a box of radius $3.7\times10^{-10}$, unique up to $1.6\times10^{-4}$.
  - Coverage is certified (rank 15), so the point is stationary in every direction.
  - It is a minimum along all 15 symmetric directions; the breathing mode, the only unstable one, is mirror-odd.
- **Gate 3 was not certified.**
  - The background carried over that box ($1.3\times10^{-9}$ per entry) inflated the level-2 certificate's radius to
    $3.4\times10^{-4}$.
  - $N(5)=0$ and $N(7)=2$ certified; the parity split and the line enclosures did not.
  - The code then crashed in the joint-enclosure fallback (a bug), so no changes were scored.

**Why the box was wide.** The error on $F(\tilde t)$ came from an a priori rounding bound on the gradient,
$3.7\times10^{-8}$, against an actual residual of $6\times10^{-14}$.

**The change.**
- $F(\tilde t)$ is evaluated in Arb ball arithmetic. Every triangle's contribution, the weights, the background
  $U^\ast(\tilde t)$ (enclosed for every chart direction within its distance bound) and the chart tangents are computed
  as balls.
- Nothing else changes: the gates, the thresholds, the certificate's other terms, the control, and the numpy and scipy
  versions.
- The crash is fixed: an uncertified enclosure is now reported as such.
- The library: `python-flint` 0.9.0, already present from the 25–26 November S_C work; nothing was downloaded.

**What I will report:** both runs.

## 8. Amendment 2 (after the second level-2 run, before the third)

**What the second run showed.** Its log is `stageD_level2b_run2.log`, with Amendment 1's Arb route.
- **Gates 1 and 2 passed again.**
  - n = 15.
  - One root, in a box of radius 6.6·10⁻¹¹, unique up to 1.6·10⁻⁴. In run 1 the box was 3.7·10⁻¹⁰.
  - The background carried over the box is 2.3·10⁻¹⁰ per entry. In run 1 it was 1.3·10⁻⁹.
- **Gate 3 was not certified.**
  - The inertia radius was 6.1·10⁻⁵. N(5) = 0 and N(7) = 2 certified, but N at the doublet's midpoint did not:
    its smallest |eigenvalue| is 2.4·10⁻⁵. So neither the parity split nor the per-line enclosures certified.
  - Only joint enclosures certified, far too wide to score: c ∈ [0.00571, 0.01380] and d ∈ [0, 0.00809].
- **A bug appeared in the overlap step.** With the inflated basis error, the Davis–Kahan gap went negative, and a
  negative "certified bound" (−0.0046) was printed. The restricted level-2 control had a positive gap (its pair term
  was 2.4·10⁻⁵), so that result is unaffected.

**Diagnosis.**
1. **The background balls.** F's Arb radius, 8.4·10⁻⁹, is dominated by them. The chart's error bound, 4.1·10⁻¹¹ (a
   column 2-norm, from the 14,400-term projector), is used as the radius of every component and propagates through
   about 3·10⁵ gradient components. The triangle weights, carried as doubles with ±4·dev(⋆₂), add to it.
2. **Precision.** The Arb steps of Amendment 1 ran at Arb's default 53-bit working precision, because nothing set
   it. That is rigorous but coarse.

**The changes.**
- **The chart from orbit representatives.** At one link per orbit, take the stabilizer-fixed vectors. Carry them to
  the rest of the orbit with one 3×3 block per link, with no group average. Take the mirror-even part. The coefficients
  are M₁-orthonormal. The result has a rigorous per-entry bound on its distance to an exact mirror-even invariant
  field. The per-entry bound is used where a component radius is needed; the column bound, √(3n_E) times that, is used
  where a norm is needed (the tangent error, coverage).
- **The triangle weights** become Arb balls from their 27 orbits' 50-digit intervals.
- **No doubles in between.** The 50-digit intervals become balls through 50-digit strings.
- **Arb at 128 bits.**
- **The Davis–Kahan guard.** A non-positive mass bound or gap means the bound is not certified.

**Unchanged:** the gates, the thresholds, the control, and every other bound.

**Validation on level 1**, before any level-2 computation (`stageD_level2b_level1_validation_a2.*`):
- the chart's per-entry bound is 3.0·10⁻¹³;
- F's radius is 3.4·10⁻¹², against 4.8·10⁻¹¹ under Amendment 1;
- the root box is 5.2·10⁻¹⁵, against 7.4·10⁻¹⁴;
- the background over the box is 1.0·10⁻¹⁵, with the control at 6.8·10⁻¹⁶;
- the box contains square 1b's t*, and the relaxed enclosures intersect square 1b's.

All three runs will be reported.

## 9. Amendment 3: the same check on V2w (registered before any V2w relaxation computation)

**Why.** The sweep moved level-2 work to V2w. At the prescribed field on V2w, the doublet's coupling to the gauge
directions is 46% of the split, against 14% on V2 (sweep step 0). Before any claim about the lattice's own critical
point on V2w, the relaxation is measured there.

**What changes:**
- **The mesh** is V2w.
- **The control** is sweep step 0's certified V2w doublet: c ∈ [0.0148334600, 0.0148340925] and
  d ∈ [0.0014206841, 0.0014219490] (`stageD_level2w.json`).
- **The materiality thresholds** are 10% of V2w's own errors, rounded down: τ_c = 1.48·10⁻³ and τ_d = 1.42·10⁻⁴.

**Unchanged:** everything else. The three gates, the Amendment 2 code (orbit chart, weight balls, Arb at 128 bits)
and the outcome table.

**Predictions.**

| gate | prediction |
|---|---|
| 1 | a count like V2's (n = 15). V2w has 19 link orbits against V2's 21, so I expect n between 12 and 15, with low confidence. |
| 2 | one certified stationary point, close to the midpoint (the gradient is 0.083, against V2's 0.136) |
| 3 | the same pair. The centre's change is below its threshold. The split's change is the one at risk because of the larger coupling. Leaning below, with low confidence. |
