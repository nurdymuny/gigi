# The gauge observer on the lattice (registered before computing)

Bee Rosa Davis · 2 December 2026 · Square 3 of
[Helike does not see the gauge; her edges do](helike-does-not-see-the-gauge-2026-12-02.md). Registered before any
Hessian is built.

## The question

On the sphere, Helike's eigenvalue does not depend on the gauge-fixing weight $\alpha$. Her charge, $l+2$, lies one
step beyond the largest charge a gauge transformation can produce. Her competitors move by $c/\alpha$, from below. Does
the same selection rule hold on a lattice, where the charge is not a $U(1)$ number but a representation of a finite
group?

## The lattice

The theorem needs a symmetry group acting on the lattice, so I use the most symmetric lattice of the sphere Helike
lives on.
- **The 600-cell.** Its 120 vertices are the binary icosahedral group $2I\subset SU(2)=S^3$. Two vertices are joined
  when $g^{-1}g'$ lies in the shell $N$ of 12 elements with real part $\varphi/2$. That gives 720 links and 1,200
  triangles.
- **The action:** Wilson's, on the triangles, $S=\sum_\triangle\big(1-\tfrac12\operatorname{Re}\operatorname{tr}U_\triangle\big)$, with SU(2) links.
- **The background:** $U_{g\to gh}=u_h=h^{s}$ for $h\in N$, with $0<s<1$.
  - At $s=0$ this is the trivial field; at $s=1$ it is the pure gauge $U_{xy}=x^{-1}y$, which is flat.
  - In between it is curved, and generically not a critical point of $S$.
- **The observer:** $A(\alpha)=H+\alpha\,GG^*$, where $H$ is the exact (symmetrised) Hessian in the coordinates
  $U_e\mapsto e^{X_e}U_e$ and $(G\theta)_{xy}=\theta_x-\operatorname{Ad}(U_{xy})\theta_y$. The slice is $S=P^*HP$ on
  $\ker G^*$.

**The symmetry.** $\Gamma=2I\times2I$ acts on the background without changing it.
- **Left action:** $g\mapsto kg$, with colour unchanged.
- **Right action:** $g\mapsto gk^{-1}$, with colour rotated by $\operatorname{Ad}(k)$, using
  $u_{khk^{-1}}=k\,u_h\,k^{-1}$.

$H$, $G$ and $GG^*$ all commute with $\Gamma$.

## The selection rule (proved before computing)

**Claim.** Decompose the gauge parameters (sites $\otimes$ colour, dimension 360) and the link fields (links $\otimes$
colour, dimension 2,160) into $\Gamma$-isotypic components. Call an irreducible representation of $\Gamma$
**gauge-blind** if it occurs in link fields but not in gauge parameters. Then on every gauge-blind component, the
spectrum of $A(\alpha)$ is the same for every $\alpha$, and equals the spectrum of the slice there.

*Proof.* $G^*$ is $\Gamma$-equivariant, so it maps a component to the component of the same type in gauge
parameters, which is zero. So a gauge-blind component lies in $\ker G^*$, and $GG^*$ vanishes on it. $H$ is
equivariant, so it maps the component into itself, where $A(\alpha)=H=S$. $\square$

- **The analogue of Helike's charge.** By Peter–Weyl, gauge parameters carry only the pairs $\rho\otimes(\rho^*\otimes\mathbf3)$.
  Link fields carry $\rho\otimes(\rho^*\otimes\mathrm{Perm}(N)\otimes\mathbf3)$, and conjugation permutes the 12-element
  shell $N$ as the icosahedron's vertices do: $\mathbf1\oplus\mathbf3\oplus\mathbf3'\oplus\mathbf5$. The extra pairs
  that the shell brings are gauge-blind, just as the twist's extra notch is on the sphere.
- **Competitors** in components that do meet the gauge obey Theorem 2 (nesting) and Proposition 3, $\lambda(\alpha)=\lambda_S+c/\alpha$
  with $c=-v^*CK^{-1}C^*v\le0$.
- **At a critical point nothing moves.** Gauge invariance gives $\nabla S\cdot G=0$ everywhere. Differentiating once,
  $HG=0$ wherever $\nabla S=0$, so $C=0$ and every $c$ vanishes. The background has a maximum of $S$ along
  $s\mapsto h^s$ at some $s_*\in(0,1)$. By symmetric criticality, $\nabla S$ lies in the one-dimensional symmetric
  direction, so $s_*$ is a genuine critical point of $S$.

**How the components are found, with no fitting.** The left and right class sums of $2I$ act as scalars on each
isotypic component. The components are the eigenspaces of one random combination of them, and a value present in
link fields but absent in gauge parameters marks a gauge-blind component.

## Gates

At $s\in\{0.2,0.35,0.65,0.8\}$, with $\alpha\in\{0.25,1,4,16,64,128\}$:

- **C0 (controls; failures here are coding errors, fixed before scoring).**
  - (a) $\lVert[H,R(\gamma)]\rVert$ and $\lVert R(\gamma)G-GR(\gamma)\rVert\le10^{-11}$ for left and right generators.
  - (b) The exact $H$ against a central difference of the exact gradient, within $10^{-6}$ relative.
  - (c) $\lVert HG\rVert\le10^{-10}$ at the flat ends $s=0$ and $s=1$.
- **L0 (the rule has content).** At least one gauge-blind component exists, and at least one component meets the gauge.
- **L1 (the selection rule).** On every gauge-blind component, $\lVert G^*v\rVert\le10^{-12}$, and the eigenvalues of
  $A(\alpha)$ at every $\alpha$ agree with the slice's to $10^{-11}$ (relative to $\max|\lambda|$).
- **L2 (nesting).** The ordered eigenvalues of $A(\alpha)$ are nondecreasing in $\alpha$ and $\le$ the slice's
  ordered eigenvalues, to $10^{-10}$.
- **L3 (the rate).**
  - **The rival:** the lowest slice eigenvalue outside the gauge-blind components.
  - **The test:** its $c$ from Richardson ($\alpha=64,128$) is within 1% of $-v^*CK^{-1}C^*v$, and $c<0$. Scored
    where $\lVert\nabla S\rVert>10^{-6}$; the script reports that norm.
- **L4 (the critical control).**
  - **Finding $s_*$:** $\nabla S=0$, located by bisection on the symmetric component.
  - **The test:** at $s_*$, $\lVert HG\rVert\le10^{-8}$ and every non-blind rival's $|c|\le10^{-8}$.

**Reported, not gated.**
- The number and dimensions of the gauge-blind components.
- Whether a gauge-blind mode is the floor of the whole slice, which would be a lattice Helike.
- How far $A(1)$'s floor sits below the slice's.

**What it would mean.** The selection rule would be a statement about representations, not about a continuum charge.
Before any run, it would say which lattice spectral features cannot depend on the gauge-fixing weight. It would also
say that, off a critical point, everything else is read low by an amount of order $1/\alpha$.

**Why not the engine's lattice.** The engine's lattice has no symmetry group for the rule to act through. The 600-cell
is S³'s own regular lattice, so the rule is clean there; carrying it to the engine is a later step.

Receipt to come: `research/gauge-observer-20261202/lattice.py` → `lattice.json`. This registration will not change.
