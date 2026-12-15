# Stage D, square 1b: the relaxed background on level 1 (registration)

Bee Rosa Davis · 15 December 2026 · Registered before the relaxed point, or any spectrum there, is computed. The design
is from my review of [square 1's results](lattice-stageD-square1-results-2026-12-15.md). The code will be tested on level
0 only and committed before the level-1 run.

## In plain words

**Why this square.** Square 1 found that on level 1 the restricted midpoint background is off-shell.
- The lattice action has a slope along one symmetric direction.
- The doublet couples to the gauge directions with strength $2.4\times10^{-4}$.

That tells me the background is off-shell. It does not tell me how much finding the true critical point will move the
centre error or the split, and that comparison is worth making before level 2.

**What it does.**
- Find the lattice's own critical point near the restricted midpoint, and prove it is a full critical point.
- Re-certify the same doublet there.
- Enclose how far the centre error and the split move.

The restricted midpoint stays as the control, recomputed with the same code.

**The decision is fixed now.** The thresholds are about 10% of each existing error: 0.0055 for the centre and 0.00074 for
the split.
- If both changes are certified below their thresholds, the restricted background remains a useful fixed-slice
  benchmark.
- If either change is certified above its threshold, I use the relaxed critical branch for the physical comparison.
- If an interval straddles a threshold, the outcome is unresolved.

**The rule for level 2: compare like with like.**
- Restricted-to-restricted tests the discretization at a prescribed smooth field.
- Relaxed-to-relaxed tests the lattice's own critical points.

Both are worth knowing. Switching backgrounds between levels and calling the difference a mesh effect would hide exactly
what this square is designed to measure.

## 1. The objects (fixed)

| piece | definition |
|---|---|
| mesh, weights, scheme | As in square 1: level 1 with exact points; weighted Wilson, $w_t=4\star_2(t)$, $M_1=\mathrm{diag}(\star_1)$. |
| symmetry group $K$ | $\Gamma=2I\times2I$ together with the mirror $\mathcal M$ (inversion with the gauge $\Omega(g)=g$). Each element acts on a configuration by permuting links and multiplying link variables on the left and right; the action $S$ is invariant. |
| control | $U^0$, the restricted midpoint $(1+h)/\lvert1+h\rvert$: square 1's background. |
| the curve | $U(t)=\exp(t\,x)\,U^0$ link by link, where $x$ is a $K$-invariant link field with $\lVert x\rVert_{M_1}=1$, oriented so that $S$ decreases at $t=0$. |
| relaxed point | $U^\ast=U(t^\ast)$, with $t^\ast$ the unique root of $f'(t)=\tfrac{d}{dt}S(U(t))$ in the certified bracket. |
| block, reference, transported subspace | As in square 1: the $3\boxtimes3$ block, the exact double level 6, and the bridge image of the smooth $(2,1)$ slice block. The image does not depend on the lattice background; at each background it is projected onto that background's slice. |

## 2. Gate 1: a full critical point, not just a stationary point along a line

**Why one variable is enough (symmetric criticality).**
- At a $K$-fixed configuration, the derivative of $S$ on any variation equals its derivative on the symmetry average of
  that variation, because $S$ is invariant and the configuration is fixed.
- The average is a $K$-invariant variation, tangent to the fixed set.
- So if the derivative vanishes on the whole fixed set's tangent space, it vanishes in every direction.

Here the fixed set near $U^0$ will be one-dimensional, so a root of the one-variable derivative is a full critical point.

**(1a) The fixed space is one-dimensional.** I certify two integers by orbit and stabilizer.
- **The $\Gamma$-invariant link fields.** An invariant field is fixed by its value on one link per $\Gamma$-orbit, and
  that value must be fixed by the link's stabilizer.
  - For each of the 5 link orbits I average the stabilizer's $3\times3$ blocks over the stabilizer. The trace of that
    average is the dimension of the fixed vectors.
  - Each trace is an integer, certified when the computed trace is within 0.25 of it with bounded rounding.
  - The sum is the dimension of the invariant fields.
- **The mirror-even part.** For each orbit the mirror maps to itself, I take the trace of the induced map on its fixed
  vectors; orbits that the mirror swaps contribute zero. The $K$-invariant dimension is (dimension + trace)/2.

**(1b) The curve stays in the fixed set.** This is a proof, not a computation.
- Each $k\in K$ acts on a link variable by left and right multiplication, so $k\cdot(\exp(t x)U^0)=\exp(t\,k\cdot x)\,
  k\cdot U^0$.
- If $x$ and $U^0$ are fixed, so is every $U(t)$.
- The fixed set's dimension is constant along its connected component, so the curve is the fixed set near $U^0$.

The computation certifies how far the double-precision $x$ is from an exactly invariant one, and carries that distance.

**(1c) A unique root, bracketed.** Here $f'(t)=\nabla S(U(t))\cdot x$ and $f''(t)=x^\top H(U(t))\,x$.
- **A global bound on $f'''$.** Every link factor's $t$-derivatives are bounded by $\lvert x_e\rvert/2$, so for all
  $t$:

  $$\lvert f'''(t)\rvert\le L_3=\sum_t w_t\Big(\tfrac12\big(\lvert x_{e_1}\rvert+\lvert x_{e_2}\rvert+\lvert x_{e_3}\rvert\big)\Big)^3.$$
- **Newton in double precision** gives $\tilde t$.
- **Rigorous error bounds.** I bound $f'(\tilde t)$ and $f''(\tilde t)$ at the exact configuration, with the background
  enclosed in interval arithmetic.
- **Certified.** $f''$ has one sign on an interval $J$ containing both $0$ and $\tilde t\pm r$, by
  $\lvert f''(t)-f''(\tilde t)\rvert\le L_3\lvert t-\tilde t\rvert$. With
  $r=2(\lvert f'(\tilde t)\rvert+\text{error})/\min_J\lvert f''\rvert$, $f'$ has opposite signs at $\tilde t\pm r$.
- **Then:** exactly one root $t^\ast$ lies in $J$, it lies within $r$ of $\tilde t$, and $U(t^\ast)$ is a full critical
  point.

**If gate 1 fails**, for example because the dimension is not 1 or the root is not certified unique, I stop and report.

## 3. Gate 2: the same doublet at the critical point

**Fixed:** the mesh, the weights, the smooth reference 6, the block, and the transported smooth subspace.

**Rebuilt at the relaxed point:** the Hessian, the gauge map and its slice $\ker(G^\top M_1)$, the block projectors, and
the mirror. Each depends on the background.

**The bracket is carried, not rounded away.**
- The exact relaxed background is enclosed in 50-digit interval arithmetic. The enclosure includes the error of the
  invariant direction, and the bracket enters as $r\max_e\lvert x_e\rvert/2$.
- The double-precision copy's distance from that enclosure is the background error used in every operator bound, as the
  restricted background's was in square 1.
- I do not treat the floating-point root as the exact critical point.

**Certified at the relaxed point, and again at the control:**

| | check | method |
|---|---|---|
| (a*) | parities: lower line $+1$, upper $-1$ | parity-resolved counts (below) |
| (b*) | $\mathrm{count}(6.0)=0$, $\mathrm{count}(40)=18$, $\mathrm{count}(79)=18$ | bordered inertia, as in square 1 |
| (c*) | overlap: $\sin\theta_{\max}\le0.02$ to the transported smooth subspace | as in square 1's supplement, with every term computed |
| (d*) | $c$ and $d$ enclosed | endpoint counts (0, 9, 9, 18), as registered in square 1 |

**The two changes** are enclosed by interval subtraction from the same code's control:

$$\Delta c=c(U^\ast)-c(U^0),\qquad \Delta d=d(U^\ast)-d(U^0).$$

**Parities by counting.** This replaces square 1's trace bound, which was valid but loose.
- The mirror splits the block, and the gauge constraint, into even and odd parts.
- In the even part, a line of parity $+1$ contributes 6 dimensions (the symmetric part of $3\otimes3$). A line of parity
  $-1$ contributes 3 (the antisymmetric part).
- So the even-part count below the midpoint between the two lines is 6 or 3, and it names the lower line's parity.
- The even-part count below 40 is 9 exactly when the parities are opposite.

**Two rounding constants re-derived.** These are applied to the control as well; I'll report the control's enclosures
next to square 1's.
- **The background's effect on the Hessian.** It is now bounded entry by entry from the triangle formula: at most
  $1.5\,w_t\,\delta U$ per triangle and entry. Square 1 bounded it relative to $\lvert H\rvert$, which is not safe on
  entries where the absolute-value product is small.
- **The gauge map's error norm.** It is now computed from its entrywise bound. Square 1's constant ignored how many links
  share a site.

**If (a*), (b*) or (c*) fails at the relaxed point**, it is not the same doublet. I stop and report, and the changes are
not scored.

## 4. Gate 3: what would matter (decided now)

| outcome | condition | meaning |
|---|---|---|
| restricted remains a benchmark | $\lvert\Delta c\rvert<0.0055$ and $\lvert\Delta d\rvert<0.00074$, both certified (whole intervals inside) | the restricted background remains a useful fixed-slice benchmark |
| relaxed branch | either interval lies entirely beyond its threshold | use the relaxed critical branch for the physical comparison |
| unresolved | otherwise: an interval straddles a threshold, and neither is certified beyond | unresolved |

## 5. Development tests on level 0 (not scored)

- **At $s=\tfrac12$.** The only invariant direction is $d/ds$, which the mirror flips. So the fixed space is
  zero-dimensional, the midpoint is critical by symmetry, and the relaxed and restricted doublets coincide:
  $\Delta c=\Delta d=0$.
- **At $s=0.35$, without the mirror.** The $\Gamma$-invariant space is one-dimensional ($d/ds$), and the curve
  $\exp(t x)U_{0.35}$ is the family itself. The certified root must therefore sit at $s=\tfrac12$, a known answer for
  the bracket.

## 6. Predictions

| | prediction |
|---|---|
| (1a) | dimension 6 for $\Gamma$-invariant fields, 1 for $K$-invariant fields (square 1's numerical ranks). |
| (1c) | A unique root on $J$, with $t^\ast>0$ ($x$ points downhill). To first order $t^\ast\approx0.2218/f''(0)$, since square 1 measured $\lVert\nabla S\rVert=0.2218$ along $x$. $f''(0)$ is one of the pilot's five positive invariant-block eigenvalues at $s=\tfrac12$ (82.63, 507.71, 653.24, 757.23, 6121.16), so $t^\ast$ lies between $3.6\times10^{-5}$ and $2.7\times10^{-3}$. |
| (2) | At the relaxed point the doublet is the same doublet: parities $+1$ below and $-1$ above; counts 0, 18, 18; $\sin\theta_{\max}\le0.02$. The control re-certifies square 1, with enclosures overlapping square 1's. |
| (3) | No confident prediction. Both changes are first order in $t^\ast$, with a coefficient I can't estimate without computing (a third derivative of the action along $x$). The split's threshold is 7.5× tighter, so if a gate decides for the relaxed branch I expect it to be the split. My lean: the centre change is below its threshold, and the split change is undecided. |

## 7. What the outcome means for level 2

- **Restricted remains a benchmark:** level 2 can be registered on either branch. Restricted-to-restricted is the cheaper
  benchmark of the discretization at a prescribed field.
- **Relaxed branch:** the physical comparison at level 2 is relaxed-to-relaxed. Each level needs its own certified
  critical point first.
- **Unresolved:** tighten the enclosures before choosing.
- **Either way:** compare like with like. One block, one mesh, not a convergence theorem.
