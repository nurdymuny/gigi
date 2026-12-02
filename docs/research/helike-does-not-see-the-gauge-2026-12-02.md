# Helike does not see the gauge; her edges do

Bee Rosa Davis · 2 December 2026 · Research note. The test is
[registered here](the-gauge-is-an-observer-prereg-2026-12-02.md), and the numbers are in
[its results](the-gauge-is-an-observer-results-2026-12-02.md).

**FELT / PROVED / COMPUTED / OPEN.**

## Where this came from

Since the first edge tests there have been two operators in the Helike work, and two answers to "where does she stop
being the floor?".
- **The gauge-fixed form** $H+GG^*$, used by *By Enough*.
- **The gauge-orthogonal compression,** used by the floor tests.

On the Berger path they put her onset at $t_A=2.7311$ and $t_*=2.6980$. I treated that as a choice I had to make,
and I never felt sure which was right.

Today, after a camera taught me that the observer is a parameter like any other, I asked the question the other way
round. Gauge fixing is a way of *reading* the field. So make it a parameter, and ask what moves when the reading
changes and what does not.

## The setting

Here $H$ is the Hessian of the Yang–Mills energy at the left-invariant background $M=(xe_0,\,ye_1,\,ye_2)$ on the
Berger sphere $(t,1,1)$, in Peter–Weyl sector $j$ (with $l=j/2$), and $G:\xi\mapsto d_A\xi$ is the linearized gauge
action. In each sector, split the field directions orthogonally into
$$
\underbrace{\ker G^*}_{\text{horizontal, basis }P}\;\oplus\;\underbrace{\operatorname{range}G}_{\text{gauge, basis }Q}.
$$
Consider the family of gauge-fixed readings and the compression
$$
A(\alpha)=H+\alpha\,GG^*\quad(\alpha>0),\qquad S=P^*HP .
$$
In the $(P,Q)$ basis,
$$
A(\alpha)=\begin{pmatrix}S & C\\ C^* & H_{QQ}+\alpha K\end{pmatrix},\qquad C=P^*HQ,\quad K=Q^*GG^*Q\succ0 .
$$
$C$ is not zero, because the background carries a current. It is not a critical point: $|\nabla E|$ is between 89
and 155 on the fields tested. So the gauge directions are tilted, not zero modes, and they talk to the horizontal
ones.

## What is proved

**Theorem 0 (the slice is the physics).**
- **The setting:** the space of connections is affine and flat in the $L^2$ metric, and the gauge group acts by
  isometries. Where the action is free (trivial stabilizer, as here), the projection to the orbit space is a
  Riemannian submersion.
- **The claim:** $S$ is the Hessian of the energy on the orbit space at $[A]$, whether or not $A$ is a critical point.

*Proof.* A geodesic of a Riemannian submersion that is horizontal at one point is horizontal everywhere and projects
to a geodesic of the base. In flat space the geodesic $A+sv$ with $v\in\ker G^*$ is such a horizontal geodesic. The
energy is gauge-invariant, so it is the pullback of a function on the orbit space. The second derivative along the
line is therefore the base Hessian, $\frac{d^2}{ds^2}E(A+sv)=v^*Hv=\operatorname{Hess}_{\rm orbit}(\pi_*v,\pi_*v)$.
Polarize. $\square$

So the gauge-orthogonal compression is not one convention among several. It is the gauge-invariant second variation,
and everything below measures how far a gauge-fixed reading sits from it.

**Theorem 1 (Helike is gauge-exact in every sector).** The twist, Helike's copy in sector $j$ with charge $\pm(l+2)$,
is an eigenvector of $A(\alpha)$ for every $\alpha$, and of $S$, with the same eigenvalue
$$
\lambda_{\rm tw}=(x+(j+2)/\sqrt t)^2+2\sqrt t\,x-y^2 .
$$

*Proof.* $G$ is equivariant under the co-rotation charge $Q$. A gauge parameter has charge $c_g+m$ with $|c_g|\le1$ and
$|m|\le l$, so $\operatorname{range}G$ carries only $|q|\le l+1$. The twist's charge, $l+2$, is one step beyond. It is
orthogonal to every gauge direction, so $GG^*$ annihilates it and it lies in $\ker G^*$. Its charge block is
one-dimensional, so $H$ maps it to a multiple of itself. $\square$

*In words:* Helike turns one notch faster than anything a gauge transformation can produce, so no gauge reading can
reach her.

**Theorem 2 (the band is nested in the observer).** Let $B(\alpha)$ be the set of fields on which the twist is the
floor of every sector of $A(\alpha)$, and $B_S$ the same for $S$. Then
$$
B(\alpha_1)\subseteq B(\alpha_2)\subseteq B_S\qquad(0<\alpha_1<\alpha_2).
$$

*Proof.*
- **Weyl:** $GG^*\succeq0$, so every ordered eigenvalue of $A(\alpha)$ is nondecreasing in $\alpha$.
- **Cauchy:** $S$ is a compression of $A(\alpha)$ to $\ker G^*$, on which $GG^*=0$, so
  $\lambda_k(A(\alpha))\le\lambda_k(S)$.
- **Put together:** the twist's eigenvalue is fixed by Theorem 1. If it is the floor of $A(\alpha_1)$, then
  $\lambda_{\rm tw}=\lambda_1(A(\alpha_1))\le\lambda_1(A(\alpha_2))\le\lambda_1(S)\le\lambda_{\rm tw}$. $\square$

**Proposition 3 (the rate).** Let a competitor have a simple eigenvalue $\lambda_S$ in its charge block of $S$, with
unit eigenvector $v$. The matching eigenvalue of $A(\alpha)$ satisfies
$$
\lambda(\alpha)=\lambda_S+\frac{c}{\alpha}+O(\alpha^{-2}),\qquad c=-\,v^*C\,K^{-1}C^*v\;\le0 .
$$
Where $\Delta_S(x)$, the competitor-minus-twist gap in the slice, crosses zero transversally, the edge moves by
$$
x(\alpha)-x_S=-\frac{c}{\alpha\,\partial_x\Delta_S}+O(\alpha^{-2}).
$$

*Proof.* Eliminating the gauge block gives the secular equation
$$
\lambda=\lambda_S-v^*C\,(H_{QQ}+\alpha K-\lambda)^{-1}C^*v+\cdots,
\qquad (H_{QQ}+\alpha K-\lambda)^{-1}=\alpha^{-1}K^{-1}+O(\alpha^{-2}).
$$
The edge follows from the implicit function theorem applied to $\Delta_S(x)+c(x)/\alpha=0$. Since $c\le0$, the edge
moves *into* the band at both ends. $\square$

## What the numbers say

**COMPUTED** (every registered gate passed; $t=3$, $y=1.5$, $\alpha$ from 0.5 to 128, sectors 0 to 12).

| | Result |
| --- | --- |
| gauge range | largest charge exactly $l+1$ in every sector; Helike's projection onto it $\le2\times10^{-15}$ |
| Helike's eigenvalue | the same for every $\alpha$ and for $S$, to $\le9.4\times10^{-13}$ relative, in every sector |
| lower-edge rival (sector 0, charge 1) | $c=-4.14068$ predicted, $-4.14031$ measured |
| upper-edge state (sector 4, charge 0) | $c=-0.179428$ predicted, $-0.179428$ measured |
| edge rates | $1.018185$ predicted, $1.018166$ measured (lower); $0.0157562$ against $0.0157561$ (upper) |
| at $\alpha=1$ | reproduces *By Enough*'s published edges, $-4.6115842483$ and $-0.3715817251$ |

| | Lower edge | Upper edge |
| --- | --- | --- |
| **gauge-invariant (slice)** | $-5.0887$ | $-0.3516$ |
| *By Enough*'s reading ($\alpha=1$) | $-4.6116$ | $-0.3716$ |
| the observer's share | **0.477** | **0.020** |

At weak gauge fixing ($\alpha=0.5$), the gauge modes themselves drop below Helike in sectors 2 to 12 near $x\approx0$.
A soft gauge puts the observer's own modes on the floor.

## What I take from it

- **Helike is physics, and the gauge cannot touch her.** This is a theorem, not just a numerical result, and the
  computation confirms it to $10^{-12}$ in every sector.
- **The edges are where the observer showed.** The gauge-fixed reading sees her competitors a little lower than the
  gauge-invariant one, always lower, by a Schur complement over $\alpha$. So it always reads her band as narrower.
  At the bottom edge the difference is half a unit of field strength.
- **Both published edges were right; they were two readings of the same physics.** *By Enough*'s statements remain
  true, and they are conservative. Wherever she is the floor of $H+GG^*$, she is the floor of the gauge-invariant
  Hessian (Theorems 0 and 2). Her actual band is wider: $[-5.089,\,-0.352]$ at $t=3$, $y=1.5$.
- **I had the right instinct and the wrong framing.** I kept asking which operator was real. The better question was
  which *parts* of each answer belong to the reader. The selection rule gave an exact invariance, interlacing gave a
  sign, and the Schur complement gave a rate.

---

## The next squares

These are three adjacent squares, each with the mathematics that makes it testable. None is registered yet.

### Square 1: restate *By Enough* without an observer

**The claim to test.** The gauge-invariant band is the slice band, by Theorem 0. So *By Enough*'s results can be
restated with no gauge choice: Helike is the floor of every sector of $\operatorname{Hess}_{\rm orbit}E$ exactly on
$B_S$.

**What has to be computed.**
- **The full slice band over all sectors $j\le12$.** Today's run computed the slice edges only in the sectors that
  set *By Enough*'s edges (0 and 4). In the slice another sector may set the top. Theorem 2 guarantees only
  $B(1)\subseteq B_S$, not which sector bounds $B_S$.
- **The slice band across the $(x,y,t)$ family and along the Berger path,** where $t_*=2.6980$ is already its onset.
- **The Berger-path version of Proposition 3:** $t(\alpha)$ decreases monotonically from $t_A$ toward $t_*$ as
  $\alpha$ grows, and $t(\alpha)-t_*\approx-c/(\alpha\,\partial_t\Delta_S)$, with $c$ from the same Schur formula.
  This is a retrodiction of two published numbers, plus a rate.

**Prediction to register:** the slice band is still one interval with no holes, because each sector's slice gap
inherits *By Enough*'s convexity argument. Its sector-by-sector edges sit outside or on the gauge-fixed ones.

### Square 2: one-sided observers everywhere

The mechanism here is general. **An observer that adds a positive penalty on a subspace sits below the compression
to that subspace's complement, and rises toward it monotonically, at order $1/\alpha$.** A compression, conversely,
sits above.

Several of today's results are already instances.
- **Pinned against shared ends in the plasma.** Pinning is the $\alpha\to\infty$ limit of a penalty $\alpha|u(-Y)|^2$
  on the inner trace. So for any finite penalty the threshold must sit below pinned, and rise toward it as
  $1/\alpha$. The pinned excess $3.977\times10^{-3}$ sits above the shared cap's $3.586\times10^{-3}$, consistent with
  the cap being a finite closure rather than a penalty family.
- **The radius-linear mesh.** A Galerkin space is a compression, so its thresholds sit *above* the continuum. The
  $3h^2/64$ lift is positive, as interlacing requires.

**Test to register:** a Robin family $u_y=\gamma u$ at the plasma's inner end, $\gamma\in(0,\infty)$.
- **The predictions:** the threshold is monotone in $\gamma$; it approaches the pinned value from below as
  $c_{\rm end}/\gamma$, with $c_{\rm end}$ predicted from the end-length phase; and the shared cap lies inside the
  family at the $\gamma$ where its trace ratio matches.
- **Why:** this makes the end-length paper's inner rules a single observer family, as the gauge became one here.

### Square 3: the gauge parameter in the quantum problem

In covariant $R_\xi$ gauges, $1/\xi$ plays the role of $\alpha$. Field-theory practice already knows the continuum
version of Theorem 1: physical pole masses do not depend on $\xi$, while unphysical quantities do (the Nielsen
identities; see the notes below).

**What this programme adds.** The finite-dimensional statement has a *selection rule* attached. Helike's charge sits
beyond the gauge range in every sector, which says *which* modes are protected, without computing a single
$\xi$-derivative.

**Test to register:**
- **On the lattice:** in the Davis–Wilson lattice with a gauge-fixing term of weight $\alpha$, a Helike-type lattice
  mode, one whose charge exceeds the lattice gauge range, has an $\alpha$-independent eigenvalue.
- **For competitors:** a competitor's eigenvalue moves as $c_{\rm lat}/\alpha$, from below.
- **Why it matters:** this would carry today's theorem from the continuum sector analysis to the lattice that the mass
  gap programme actually computes on. It would also tell, before any run, which lattice spectral features are gauge
  artifacts.

## Notes and sources

- **Riemannian submersions and horizontal geodesics:** B. O'Neill, *The fundamental equations of a submersion*,
  Michigan Math. J. **13** (1966) 459–469.
- **Interlacing and monotonicity:** R. Horn and C. Johnson, *Matrix Analysis*, 2nd ed. (Cambridge University Press,
  2013), Ch. 4 (Weyl monotonicity and Cauchy interlacing).
- **Gauge-parameter independence of physical quantities:** N. K. Nielsen, *On the gauge dependence of spontaneous
  symmetry breaking in gauge theories*, Nucl. Phys. B **101** (1975) 173–188,
  [doi:10.1016/0550-3213(75)90301-6](https://doi.org/10.1016/0550-3213(75)90301-6).
- **The selection rule and the observer framing:** [The observer in the equation](the-observer-in-the-equation-2026-12-02.md).
- **The edges being re-read:** *By Enough, But Not Too Much*,
  [doi:10.5281/zenodo.24472820](https://doi.org/10.5281/zenodo.24472820); the Berger-path edges $t_A$ and $t_*$ in
  `scripts/ricci_su2_exact_edge.py`.
- **Receipt:** [`research/gauge-observer-20261202/gauge.py`](../../research/gauge-observer-20261202/gauge.py) →
  `gauge.json`.
