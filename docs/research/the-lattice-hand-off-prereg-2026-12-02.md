# The lattice hand-off (registered before computing)

Bee Rosa Davis · 2 December 2026 · Follows [What the gauge cannot reach, on a lattice](what-the-gauge-cannot-reach-on-a-lattice-2026-12-02.md).
Registered before any spectrum outside $s\in\{0.2,0.35,0.5,0.65,0.8\}$ is computed. The only computation done
first was a timing of one Hessian build, with no spectra.

## The question

On the 600-cell, the floor of the slice was a gauge-blind mode at every background I tried. So the observer had
nothing to move. On the sphere, the observer showed at Helike's band edges, where the floor passes from her to a
rival that meets the gauge. Is there a lattice hand-off, and does the observer show there in the way the theory says?

## The family is forced

The selection rule needs the full symmetry $\Gamma=2I\times2I$. A link field $U_{g\to gh}=f(h)$ is $\Gamma$-invariant
exactly when $f(khk^{-1})=k\,f(h)\,k^{-1}$. For $h\in N$ (rotation angle $2\pi/5$ about an axis $\hat n_h$) this forces
$f(h)=\cos\theta\,I+\sin\theta\,(-i\hat n_h\!\cdot\!\sigma)$. That is $h^s$ with $\theta=s\pi/5$. So the symmetric
backgrounds are **one circle**, $s\in[0,10)$, and Square 3 saw only a fifth of it.
- **Landmarks:**
  - $s=0$ is trivial.
  - $s=1$ is pure gauge, the field $x^{-1}y$.
  - $s=5$ is $-I$ on every link: flat in the adjoint, with every triangle at the action's maximum.
  - $s=\tfrac12$ is the critical point found in Square 3.
- **The edge of the band.** Write $\lambda_B(s)$ for the floor of the gauge-blind components and $\lambda_R^S(s)$ for
  the lowest slice eigenvalue outside them. A hand-off is a zero of $\Delta_S(s)=\lambda_R^S-\lambda_B$.

## Predictions (proved or derived before computing)

- **(N) Nesting.** Let $B(\alpha)$ be the set of $s$ where a gauge-blind mode is the floor of $A(\alpha)$, and $B_S$
  the same for the slice. Then $B(\alpha_1)\subseteq B(\alpha_2)\subseteq B_S$ for $\alpha_1<\alpha_2$.
  - $\lambda_B$ is the same in every reading (the selection rule).
  - Everything outside the blind components rises with $\alpha$ (Weyl) and stays below the slice (Cauchy).
- **(E) The edge moves inward at a known rate.** At a transversal hand-off $s_h$ with rival multiplet $V$,
  $$
  s(\alpha)-s_h=-\frac{c}{\alpha\,\Delta_S'(s_h)}+O(\alpha^{-2}),\qquad c=\lambda_{\min}\!\big(-V^*C\,K^{-1}C^*V\big)\le0 .
  $$
  Every edge moves *into* the gauge-blind band, toward the side where $\lambda_B$ is the floor.
- **(Z) A critical hand-off does not move.** If $s_h$ is a critical point of $S$ (such as $s=5$), then $HG=0$ there,
  $c=0$, and the edge does not move to order $1/\alpha$.
- **(F) The floor's value is not the observer's.** At the edge the floor is $\lambda_B(s(\alpha))$, a gauge-blind
  value. The observer moves *where* the hand-off happens, not the value of the blind mode at a given $s$.

## Method

- **Scan.** At $s=0.05,0.10,\dots,9.95$, compute $H$, $G$, the slice and the character splitting, all built exactly
  as in `lattice.py`. Record $\lambda_B$, $\lambda_R^S$, $\lVert\nabla S\rVert$, and the non-blind floor of $A(\alpha)$
  for $\alpha\in\{1,4,16,64,128\}$. The non-blind floor of $A(\alpha)$ is the lowest eigenvalue of $A(\alpha)$ on the
  complement of the blind components, which includes the gauge directions.
- **Locate.** Every sign change of $\Delta_S$ on the grid is a hand-off. Refine each one by bisection to $10^{-10}$
  in $s$. Refine the matching gauge-fixed edges $s(\alpha)$ the same way, for $\alpha\in\{16,32,64,128\}$.
- **Predict, then compare.** $c$ and $\Delta_S'$ come from the slice alone: Schur complement at $s_h$, and the
  derivative by central difference ($\pm10^{-5}$). Only then are the $A(\alpha)$ edges compared with them.

## Gates

- **H0 (content).** At least one transversal hand-off exists on the circle. If there is none, the test ends there,
  and I report the minimum of $\Delta_S$.
- **H1 (nesting).** On the scan grid, for each $\alpha$ the gauge-blind-floor set of $A(\alpha)$ is contained in the
  next $\alpha$'s set and in the slice's. Allowed exception: grid points within $10^{-8}$ of a tie.
- **H2 (the rate).** At every non-critical hand-off, the Richardson value of $\alpha\,(s(\alpha)-s_h)$ from
  $\alpha=64,128$ is within 2% of $-c/\Delta_S'(s_h)$, and it has the sign that moves the edge into the band.
- **H3 (critical hand-offs).** At any hand-off where $\lVert\nabla S\rVert\le10^{-8}$, $|s(128)-s_h|\le10^{-8}$.
- **H4 (the value).** At each refined gauge-fixed edge, the floor of $A(\alpha)$ equals the slice's $\lambda_B$ at
  that $s$, to $10^{-10}$ relative.

**Reported:** the number of hand-offs; which blind and non-blind components trade the floor, by dimension; the
observer's shift in $s$ at $\alpha=1$; and where small $\alpha$ lets the gauge modes themselves take the floor.

**What would count against me.**
- H1 or H4 failing would mean a coding error, or a symmetry I have mis-stated.
- H2 failing at a transversal, non-critical hand-off would mean the sphere's edge law does not carry to the lattice.

Receipt to come: `research/gauge-observer-20261202/handoff.py` → `handoff.json`. This registration will not change.
