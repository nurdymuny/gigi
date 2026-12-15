# Stage D, square 1: certifying the midpoint doublet on one mesh (registration)

Bee Rosa Davis · 15 December 2026 · Registered before any certificate is computed. The design is from my review of the
stage B pilot ([results](lattice-stageB-pilot-results-2026-12-15.md)). The code will be tested on level 0 only (the
600-cell's same block, already fixed by gauntlet A) and committed before the level-1 run.

## In plain words

**Two errors, not one.** At $s=\tfrac12$ the smooth theory has an exact double level at 6: two modes of type
$3\boxtimes3$. On the level-1 mesh the lattice puts them at 6.051396 and 6.058784. That is two different errors:
- the pair is split by 0.007387, so the mesh does not keep the tie;
- the pair's centre is 0.05509 too high, so the mesh gets the energy wrong.

A mesh can get better at keeping the tie while still putting both modes at the wrong energy. This square certifies the
two errors separately.

**What "certify" means here.** Every statement below is about the *exact* weighted-Wilson Hessian on the *exact* level-1
mesh: the real numbers, not our floating-point copy. Every rounding step, in the mesh, the weights, the assembly, the
symmetry projection and the eigensolve, is carried by an explicit bound. A small solver residual is one term in that
budget; by itself it certifies none of the comparisons.

**What it is for.** It is a trust result for one block on one mesh, not a convergence theorem. Its job is to say what
level 2 is for:
- if the dominant error is mesh approximation, register a focused level-2 run against that error;
- if the obstacle is identifying the subspace or excluding extra modes, a larger eigensolve will not fix it.

## 1. The object (fixed)

| piece | definition |
|---|---|
| mesh | Level 1 of stage B. The points are exact: the 120 elements of $2I$ (coordinates in $\{0,\pm\tfrac12,\pm1,\pm\tfrac\varphi2,\pm\tfrac1{2\varphi}\}$), the normalised edge midpoints and the normalised cell centres. The complex is their convex hull: combinatorial, hence exact. |
| scheme | Weighted Wilson, $w_t=4\star_2(t)$, $M_1=\mathrm{diag}(\star_1)$, circumcentric stars of the hull. |
| background | At $s=\tfrac12$, $U_{xy}=(1+h)/\lvert1+h\rvert$ with $h=x^{-1}y$: the square root of a unit quaternion, so no transcendental function is needed. |
| the block | The $3\boxtimes3$ isotypic component of link fields under $\Gamma=2I\times2I$: 48 copies, 6 of them gauge, 42 in the slice. With $A$, $B$ the block's Hessian and mass and $C$ its gauge constraint (rank 54), the problem is $Z^\top AZ\,u=\lambda\,Z^\top BZ\,u$, for $Z$ a basis of $\ker C$. Each line is 9-dimensional. |
| smooth reference | The exact double level 6: Volkov's closed form, reproduced by the builder. |
| transported subspace | The bridge image of the smooth $(2,1)$ slice block at $s=\tfrac12$. That block's whole slice is the doublet, so no smooth eigensolve is involved. It is projected onto the lattice slice $M_1$-orthogonally: 18 real dimensions. |
| the mirror $\mathcal M$ | $(\mathcal MX)(a,b)=\mathrm{Ad}(a^{-1})\,X(a^{-1},b^{-1})$, with the orientation rule for stored links. It is a symmetry of the action at $s=\tfrac12$, because $U_{1/2}(a^{-1},b^{-1})=a\,U_{1/2}(a,b)\,b^{-1}$ and the weights are inversion-invariant. |

**What the mirror does on a line.** $\mathcal M$ swaps the left and right actions, so it maps $3\boxtimes3$ to itself. On a
line $v\otimes(3\otimes3)$ it acts as $\varepsilon F$, with $F$ the swap of the two factors and $\varepsilon=\pm1$ the
line's **mirror parity**. Since $\mathrm{tr}\,F=3$, $\varepsilon=\mathrm{tr}(\mathcal M|_{\rm line})/3$.

## 2. What is certified

**(a) Parities.** The two lines of the doublet have opposite mirror parities.

**(b) The count, by bordered inertia.**
- With $K(\sigma)=\begin{pmatrix}A-\sigma B&C^\top\\C&0\end{pmatrix}$, the number of slice eigenvalues of the block below
  $\sigma$ is $n_-(K(\sigma))-54$, counted with multiplicity.
- To be certified:
  - $\mathrm{count}(6.0)=0$: no slice eigenvalue of the block lies below 6, so there is no hidden lower copy;
  - $\mathrm{count}(40)=18$: exactly the two lines lie below 40, in the pilot's gap between 6.06 and 80.0;
  - $\mathrm{count}(79)=18$: a certified lower bound on the next line, used for the gap.

**(c) The angle.** An upper bound on $\sin\theta_{\max}$, where $\theta_{\max}$ is the largest principal angle, in the
$M_1$ inner product, between the lattice pair (18-dimensional) and the transported smooth subspace.

**(d) The two errors, enclosed.** Certified intervals for:
- the centre error, $c=\tfrac12(\lambda_1+\lambda_2)-6$;
- the split, $d=\lambda_2-\lambda_1$.

## 3. How: every term in the error budget is bounded

| step | method |
|---|---|
| weights | One representative per $\Gamma$-orbit (5 link types, 4 triangle types), in 50-digit interval arithmetic from the exact points. Exactly constant on orbits, because $\Gamma$ acts by isometries; orbits are combinatorial. |
| background | Each $U_{xy}$ in interval arithmetic (square root only), rounded to double; the rounding is carried. |
| assembly of $H$, $G$, $M_1$ | Double precision, with a running componentwise rounding bound under IEEE 754 (correctly rounded $+,-,\times,\div,\sqrt{}$) and generous constants. |
| the block's basis | Character projectors in double. The distance from the computed basis to the exact component is bounded by its projector residual plus the projector's rounding bound. |
| reduced matrices | $A$, $B$, $C$ with rigorous rounding bounds, plus the basis error; together they bound $\lVert\Delta K(\sigma)\rVert$. |
| inertia | Certified when no eigenvalue of the computed $K(\sigma)$ lies within the total perturbation radius of 0: eigendecomposition, a verified residual and orthogonality bound, then Weyl. |
| enclosures of $\lambda_1,\lambda_2$ | Candidate intervals around the Ritz values. Each endpoint is certified by an inertia count: $\mathrm{count}=0,9,9,18$ at the four endpoints. |
| parities | $\varepsilon$ from the trace of $\mathcal M$ on each computed line. The error is bounded through the line's distance to the exact line: Davis–Kahan, with the gap 0.0074 between the two lines and the certified gap above. |
| angle | Computed principal angles, plus three bounded corrections: the pair's distance to the exact pair (Davis–Kahan), the bridge map's quadrature error (24-point Gauss–Legendre on an entire integrand, bounded through the Bernstein ellipse), and rounding. |

## 4. Predictions

| | prediction |
|---|---|
| (a) | Opposite parities: one line $+1$, the other $-1$. |
| (b) | $\mathrm{count}(6.0)=0$, $\mathrm{count}(40)=18$, $\mathrm{count}(79)=18$. |
| (c) | $\sin\theta_{\max}\le0.02$. The pilot's overlap 0.999918 suggests about 0.01. |
| (d) | $c$ lies in an interval of width at most $10^{-8}$ containing 0.05509, so $c>0$ is certified. $d$ lies in an interval of width at most $10^{-8}$ containing 0.007387, so $d>0$ is certified. |

**Reported:** the full error budget with its largest term, and the certified widths.

## 5. What the outcome means for level 2

- **If (a)–(d) all certify with widths far below $c$ and $d$:** the obstacle on this mesh is approximation. The energy
  error and the broken tie are real properties of the mesh, not of the solver or the identification. Level 2 is then
  registered as a focused run against $c$ and $d$.
- **If (b) or (c) fails:** the obstacle is identifying the subspace or excluding modes, and a larger eigensolve would
  not fix it.

**Either way:** one block, one mesh. Not a convergence theorem.
