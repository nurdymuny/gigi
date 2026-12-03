# The observer without symmetry: mode by mode on the engine's lattices (registered before computing)

Bee Rosa Davis · 2 December 2026 · Tests the conjecture in *What the Gauge Cannot Reach* (v0.1,
`docs/papers/what-the-gauge-cannot-reach/`), §5. Registered before any engine-lattice Hessian is built.

## A correction first

In the lattice note and in the paper's v0.1 I wrote that "the engine's lattice has no symmetry group." That is
wrong. The engine's canonical lattices all have large symmetry groups:
- `cubic`: the periodic $T^D$, with translations and the hypercubic group;
- `cubed_sphere`;
- `truncated_icosahedron`: the buckyball, with the icosahedral group.

What removes the symmetry in practice is the **background**. A thermalized configuration, or one partway along a
smoothing flow, is invariant under nothing. So the real question is mode by mode: in a generic background, where
the selection rule has nothing to act through, what decides how much the gauge-fixing weight moves a given
eigenvalue? The paper's v0.1 will be corrected when this is scored.

## The setting

- **Lattices** (the same graphs as the engine's constructors; spectra do not depend on the ordering):
  - **T4:** `cubic` with $D=4$, $L=4$, periodic. That is 256 sites, 1,024 links and 1,536 plaquettes, so 3,072 link
    directions and 768 gauge directions. The engine's Halcyon target ($L=12$) is too large for dense
    diagonalisation.
  - **C60:** `truncated_icosahedron`, with 60 sites, 90 links and 32 faces (12 pentagons and 20 hexagons), so 270 link
    directions.
- **Action:** Wilson's, on the engine's faces, $S=\beta\sum_f\big(1-\tfrac12\operatorname{Re}\operatorname{tr}U_f\big)$,
  SU(2), with the same reduction as `src/gauge/plaquette.rs`.
- **Operators,** exactly as in `lattice.py`:
  - the exact Hessian $H$ in $U_e\mapsto e^{X_e}U_e$;
  - the gauge map $(G\theta)_e=\theta_x-\mathrm{Ad}(U_e)\theta_y$;
  - $A(\alpha)=H+\alpha GG^*$, the slice $S=P^*HP$, $C=P^*HQ$ and $K=Q^*GG^*Q$.
- **Backgrounds:**
  - **(thermal)** Kennedy–Pendleton heatbath configurations, generated in Python with fixed seeds (the engine has its
    own heatbath; this test does not depend on which generator is used):
    - T4 at $\beta\in\{2.2,2.5\}$, two configurations each, after 200 sweeps;
    - C60 at $\beta\in\{2,4\}$, two each.
  - **(flow)** From the first T4 thermal configuration, the gradient flow $\dot U=-\nabla S\,U$ (Euler, step $0.01$),
    sampled at the first flow times where $\lVert\nabla S\rVert$ falls below $10^{0},10^{-1},\dots,10^{-4}$ of its
    starting value.
- **Modes scored:** the lowest 20 slice eigenvalues at each background, keeping those isolated by a relative gap of at
  least $10^{-6}$ from their neighbours.

## What is predicted

For an isolated slice mode $v$ with eigenvalue $\lambda_S$, write $w=Q^*Hv$, its coupling to the gauge range.

- **(Rate; proved, Proposition 1.4.)** $\lambda_A(\alpha)=\lambda_S+c/\alpha+O(\alpha^{-2})$, with
  $c=-w^*K^{-1}w$.
- **(Bounds; proved.)** $\lVert w\rVert^2/\sigma_{\max}(G)^2\le|c|\le\lVert w\rVert^2/\sigma_{\min}(G)^2$, because the
  eigenvalues of $K$ are the squared nonzero singular values of $G$.
- **(Criticality bound; proved here.)** Differentiating the identity $G^*\nabla S=0$ gives
  $$HG\theta=-(\partial G\,\theta)^*\nabla S,\qquad\text{so}\qquad\lVert w\rVert\le\lVert\nabla S\rVert\,\lVert\partial G\rVert/\sigma_{\min}(G)$$
  for a unit gauge direction, and
  $$|c|\le\kappa\,\lVert\nabla S\rVert^2,\qquad \kappa=\frac{\lVert\partial G\rVert^2}{\sigma_{\min}(G)^4}.$$
  Here $\lVert\partial G\rVert\le1$ in the unit convention of `lattice.py`, since $\partial_X\mathrm{Ad}(U)=\mathrm{ad}(X)\mathrm{Ad}(U)$
  and $\lVert\mathrm{ad}\rVert\le1$ on $\mathfrak{su}(2)$ in those coordinates. The script computes $\kappa$ from the
  actual $\sigma_{\min}$.
- **(The conjecture, in testable form.)** Without symmetry nothing is protected: every isolated low mode of a thermal
  background has $c\neq0$. As a background flows toward a critical point, the protection grows like
  $\lVert\nabla S\rVert^2$. In this form, the selection rule is the exact, symmetric case of a smooth law.

## Gates

- **M0 (controls; failures are coding errors, fixed before scoring).**
  - $\lVert G^*\nabla S\rVert\le10^{-12}\lVert\nabla S\rVert$.
  - The exact $H$ against second differences of $S$ within $10^{-6}$ relative.
  - At the trivial background, $\lVert HG\rVert\le10^{-12}$.
- **M1 (the rate, mode by mode).** For every scored mode with $|c|>10^{-10}$, the Richardson value from
  $\alpha=64,128$ is within 1% of $-w^*K^{-1}w$. Matching uses the eigenvector overlap with the slice mode.
- **M2 (the bounds).** For every scored mode, $\lVert w\rVert^2/\sigma_{\max}^2\le|c|\le\lVert w\rVert^2/\sigma_{\min}^2$,
  with relative slack $10^{-9}$.
- **M3 (no protection without symmetry).** At every thermal background, every scored mode has
  $|c|>10^{-8}\max|\lambda|$.
- **M4 (protection grows near criticality).**
  - **The bound:** along the flow, $|c_{\rm floor}|\le\kappa\lVert\nabla S\rVert^2$ at every sample (a theorem).
  - **The scaling** (a prediction): the log–log slope of $|c_{\rm floor}|$ against $\lVert\nabla S\rVert$, fitted over
    the last four samples, lies in $[1.7,2.3]$.
  - **How the floor is scored:** "floor" means the lowest isolated scored mode, and the script reports when its
    identity changes.

**Reported, not gated.**
- The observer's share at the floor at $\alpha=1$, $\lambda_S-\lambda_A(1)$, for every background.
- Where $\lVert w\rVert^2$ sits relative to the bound interval.
- Whether the floor mode stays the same mode along the flow.
- The flow's end state.

**What would count against the conjecture.**
- M3 failing would mean that some generic backgrounds still hold exactly protected modes. That would point to a
  hidden symmetry or a structural zero.
- M4's slope failing, with its bound passing, would mean that criticality protects more slowly or faster than
  $\lVert\nabla S\rVert^2$. The smooth law would then need another exponent.

Receipt to come: `research/gauge-observer-20261202/modewise.py` → `modewise.json`. This registration will not change.

**Correction before computing** (2 December 2026, before `modewise.py` existed). The displayed identity under
*Criticality bound* should read
$$G^*HX=-(\partial_XG)^*\nabla S\quad\text{for every direction }X.$$
It comes from differentiating $G^*\nabla S=0$. With $G^*Hv=(G^*Q)\,w$, this gives
$\lVert w\rVert\le\lVert\partial G\rVert\,\lVert\nabla S\rVert/\sigma_{\min}(G)$ and the same
$\kappa=\lVert\partial G\rVert^2/\sigma_{\min}^4$. No gate, threshold or setting changes.
