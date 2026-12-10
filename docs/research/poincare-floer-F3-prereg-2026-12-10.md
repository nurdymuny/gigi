# Registration F3: the spectral flow from α to β on the Poincaré sphere

Bee Rosa Davis · 10 December 2026 · **Registered before any code for this measurement is written or run.** F2 was
running when this was written: its registered count up to sector 60 was in its log, and its tail and verdict were
not. Nothing below depends on F2's outcome, except the one stated secondary check.

## The prediction

**In every convention, the two irreducible flat connections of $\Sigma(2,3,5)$ are 4 apart in Floer grading
(mod 8).**
- [FS90] gives 4 and 0.
- [Sav97] gives $I_*=\mathbb Z_{(0)}\oplus\mathbb Z_{(4)}$.
- [Dae18] gives 1 and 5 on $\Sigma$, and 4 and 0 on $-\Sigma$.

The relative grading is the spectral flow of
$K_a=\begin{pmatrix}0&d_a^*\\ d_a&{*}d_a\end{pmatrix}$ along any path between them. Because $-4\equiv4$, the
prediction does not depend on orientation or on the sign convention of the count:
$$\mathrm{SF}(\alpha\to\beta)\equiv4\pmod 8 .$$
With $\alpha$ the inclusion representation (CS $1/120$, $e=31$) and $\beta$ the Galois conjugate (CS $49/120$,
$e=43$), as identified in F0 and F2.

## What is computed

**The endpoints.**
- $\alpha$: the Maurer–Cartan connection, $y_\alpha=(M_\theta=I,\ \psi=0)$.
- $\beta$: the descended point `y819_descended.npy`. Its energy is $0.0076$, so it is not exactly flat. Its CS is
  $-71.00001/120\equiv49/120$, and its 819-mode Hessian is positive beyond the six symmetry zeros
  (`e03i_fullhess819_descended.json`).
- The path is the straight segment in the 819 coordinates (sectors 0, 12, 20, 24, 30). For finite truncations the
  count does not depend on the path; the segment is used to locate and report crossings.

**The operator.** $K_{a}$ for a general (not homogeneous) connection, built in the orthonormal basis of
$2I$-invariant fields of `e03b_sectors.py`.
- The basis is the real functions $h_{j,r}$ of every surviving sector $j\le J_K$, times the 3 internal directions,
  for $\Omega^0$ and for each of the 3 frame components of $\Omega^1$.
- Matrix elements, including the terms $[a_i,\cdot]$ that couple sectors, are computed by the code's Hopf product
  quadrature, with a rule exact to degree at least $2J_K+30$.
- The orientation and $*$ are those of F2.

**The count.** $\mathrm{SF}=N_{\rm neg}(K_\alpha)-N_{\rm neg}(K_\beta)$ in the truncated basis, with the crossings
along the segment located and reported. Run at three truncations, $J_K\in\{36,44,50\}$ (every surviving sector
there has one invariant).

## Controls, run first; the count is read only if they pass

- **K1, agreement with F2.** On homogeneous connections $s\,a_\alpha$ ($s=0,0.5,1$), the general builder's spectrum
  equals F2's exact sector spectrum, sector by sector, to $10^{-9}$.
- **K2, Hermitian** to $10^{-10}$ at $\alpha$, at $\beta$ and at the midpoint.
- **K3, quadrature.** The basis is orthonormal to $10^{-10}$ under the rule used.
- **K4, β is nondegenerate in the truncation.** The smallest $|\lambda(K_\beta)|$ exceeds $0.05$ at every $J_K$,
  and its curvature norm is reported.

## Gate

**F3 passes** if
1. $\mathrm{SF}(\alpha\to\beta)\equiv4\pmod 8$, and
2. the count is the same at all three truncations, and
3. K1–K4 pass.

It is reported with the crossings (location, sector content, direction) and the margin $\min|\lambda|$ at both
ends.

**F3 fails** if the residue is not 4, if the count changes with $J_K$, or if a control fails. The count is then
reported as measured, and the failure is diagnosed in the open. The candidate causes:
- $\beta$ is not the irreducible flat connection;
- the truncation is too coarse;
- the residual energy at $\beta$ matters;
- the operator.

## Secondary check, not a gate

- **The θ → β count** along the straight segment from $\theta$, with Floer's θ rule. Floer additivity
  ($\mathrm{SF}(\theta,\beta)=\mathrm{SF}(\theta,\alpha)+\mathrm{SF}(\alpha,\beta)$) requires it to equal F2's count
  plus F3's.
- **If F2 passes with 1** (Daemi's orientation), it is predicted to be $\equiv5$. **If F2 passes with 4**, it is
  predicted to be $\equiv0$.

## How it will be read

- **A pass** means the sector machinery measures the structure *between* the two generators of the Poincaré sphere's
  Floer homology, not only one grade. It is computed in a truncation, not certified.
- **β's identity.** A pass is strong evidence that the field the descent found is the second irreducible flat
  connection (hypothesis H0). A failure would put that first in question.

## References

[FS90] Fintushel–Stern, Proc. LMS 61 (1990), §3. [Sav97] arXiv:math/9701211, Theorem 1. [Dae18] arXiv:1810.08176,
Example 3.21. F0: [`poincare-floer-F0-conventions-2026-12-10.md`](poincare-floer-F0-conventions-2026-12-10.md).
F2: [`poincare-floer-F2-prereg-2026-12-10.md`](poincare-floer-F2-prereg-2026-12-10.md).
