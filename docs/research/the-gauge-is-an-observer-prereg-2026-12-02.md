# The gauge is an observer: registration

Bee Rosa Davis · 2 December 2026 · Pre-registration, committed before any computation. Follows
[The observer in the equation](the-observer-in-the-equation-2026-12-02.md).

**PROVED (two statements, before computing) / REGISTERED (the numbers).**

## The question

In the Helike work there have always been two operators.
- **The gauge-fixed form** $A=H+GG^*$, which *By Enough* uses for its edges.
- **The gauge-orthogonal compression** $S$, which is $H$ restricted to $\ker G^*$ and which the floor tests use.

They gave different edges. On the Berger path Helike becomes the floor at $t_A=2.7311$ for $A$ and at
$t_*=2.6980$ for $S$ (`scripts/ricci_su2_exact_edge.py`). Which one is "real" has been a standing question.

The observer's selection rule says to treat the gauge fixing as an **observer** with a parameter. So consider the
family
$$
A(\alpha)=H+\alpha\,GG^*,\qquad \alpha>0 .
$$
$\alpha=1$ is *By Enough*'s operator; $S$ is the $\alpha\to\infty$ limit on the slice. The question becomes: which
features of the floor are physics, the same for every observer, and which are the observer's, moving with $\alpha$
at a predictable order and sign?

## Two statements proved before computing

**Setting.**
- **The model:** the left-invariant SU(2) field on the Berger sphere at the circle-symmetric background
  $M=(xe_0,\,ye_1,\,ye_2)$, in Peter–Weyl sector $j$ with $l=j/2$.
- **Charge:** the co-rotation charge $Q$ commutes with $H$ and with $G$; that is, $G$ is equivariant. That was
  checked to rounding in sector 0 (`research/charge-parity-20261202/halfturn.py`) and in sectors 0 to 12
  (`sectors.py`).
- **The twist:** the twist (Helike's copy in sector $j$) is the one-dimensional block of charge $\pm(l+2)$.

**Theorem 1 (the twist is gauge-exact in every sector).** For every $\alpha$, the twist is an exact eigenvector of
$A(\alpha)$ and of $S$, with the same eigenvalue, independent of $\alpha$.

*Proof.*
- **The gauge directions have small charges.** $G$ maps the gauge parameters (sector $j$ of su(2)-valued functions)
  equivariantly into the field directions. A gauge parameter has charge $c_g+m$ with $|c_g|\le1$ and $|m|\le l$, so
  every vector in $\operatorname{range}G$ has $|q|\le l+1$.
- **The twist is outside that range.** The twist has charge $l+2$, so it is orthogonal to $\operatorname{range}G$.
  Hence $GG^*$ annihilates it, and it lies in $\ker G^*$.
- **The conclusion.** $H$ commutes with $Q$, and the twist's charge block is one-dimensional, so the twist is an
  eigenvector of $H$. That makes it an eigenvector of $H+\alpha GG^*$ and of the compression $S$, with the same
  eigenvalue $\lambda_{\rm tw}$. $\square$

**Theorem 2 (Helike's band is nested in the observer).** Let $B(\alpha)$ be the set of fields, within a family, on
which the twist is the floor of every sector of $A(\alpha)$, and $B_S$ the same for $S$. Then
$$
B(\alpha_1)\subseteq B(\alpha_2)\subseteq B_S\qquad(0<\alpha_1<\alpha_2).
$$

*Proof.*
- **Eigenvalues rise with $\alpha$.** $GG^*\succeq0$, so every ordered eigenvalue of $A(\alpha)$ is nondecreasing in
  $\alpha$ (Weyl).
- **$S$ sits above $A(\alpha)$.** $S$ is a compression of $A(\alpha)$ to the subspace $\ker G^*$, on which
  $GG^*$ vanishes. Cauchy interlacing gives $\lambda_k(A(\alpha))\le\lambda_k(S)$.
- **Nesting.** In each sector the twist's eigenvalue is fixed (Theorem 1), and the floor of $A(\alpha)$ is at most
  that of $S$ and nondecreasing in $\alpha$. Suppose the twist is the floor of $A(\alpha_1)$, that is,
  $\lambda_{\rm tw}=\lambda_1(A(\alpha_1))$. Then it is still the floor of $A(\alpha_2)$ and of $S$, because
  $\lambda_{\rm tw}=\lambda_1(A(\alpha_1))\le\lambda_1(A(\alpha_2))\le\lambda_1(S)\le\lambda_{\rm tw}$. $\square$

**Consistent with what is already published.** $t_A=2.7311>t_*=2.6980$ on the Berger path: the gauge-fixed band
($t\ge t_A$) is inside the slice band ($t\ge t_*$), as Theorem 2 requires.

**Reading.** Helike herself is physics: no observer in this family moves her. What moves are her **competitors**.
They can couple to gauge directions, so the gauge-fixed observer sees them a little *lower* than the slice does, and
the band looks narrower. **The gap between $t_A$ and $t_*$ is the observer.**

## Registered predictions

**Setting.** $t=3$, $y=1.5$, with the hash-checked builder and $\alpha\in\{0.5,1,2,4,16,64,128\}$, plus $S$.
Sectors $j\le12$. The slice $S=P^*HP$ uses an orthonormal basis $P$ of $\ker G^*$. The gauge block uses an
orthonormal basis $Q$ of $\operatorname{range}G$, with $C=P^*HQ$ and $K=Q^*GG^*Q\succ0$.

- **GA0 (charges of the gauge range).** In every sector, the largest $|$charge$|$ present in
  $\operatorname{range}G$ is $l+1$, and the twist's projection onto $\operatorname{range}G$ is below $10^{-12}$.
- **GA1 (the twist does not move).** At $x\in\{-4,-3,-1,0\}$ and every $\alpha$, the twist eigenvalue of $A(\alpha)$
  equals that of $S$ and the closed form $(x+(j+2)/\sqrt t)^2+2\sqrt t\,x-y^2$, to $10^{-10}$ relative, in every
  sector.
- **GA2 (competitors move at order $1/\alpha$, from below).** Take the lower-edge competitor (sector 0, the
  charge-±1 doublet) and the upper-edge competitor (sector 4, the lowest charge-0 level), each at its own slice edge.
  - **The prediction:** $\lambda(\alpha)<\lambda_S$ for every $\alpha$, and $\alpha(\lambda(\alpha)-\lambda_S)\to c$,
    with $c=-v^*CK^{-1}C^*v$ (first-order Schur complement, $v$ the slice eigenvector).
  - **The gate:** the Richardson value from $\alpha=64,128$ agrees with $c$ to 1%, and $c<0$.
  - **The exception:** if $Cv=0$ for a competitor, for example by a charge or reflection rule I have not found, its
    $c$ is 0 and its eigenvalue is $\alpha$-independent. That would be reported as a failure of this prediction and a
    new protected direction.
- **GA3 (the edges move inward, monotonically, as $1/\alpha$).**
  - **The two edges:** the lower edge (sector 0, near $x\approx-4.6$) and the upper edge (sector 4, near
    $x\approx-0.37$), for each $\alpha$ and for $S$.
  - **The predictions:**
    - Both edges of $B(\alpha)$ lie inside those of $B_S$: the lower edge to the right, the upper edge to the left.
    - They move monotonically toward the slice edges as $\alpha$ grows.
    - At large $\alpha$ the gap is $-c/(\alpha\,|\partial_x\Delta_S|)$, with $\Delta_S$ the competitor-minus-twist
      slice gap. The Richardson value from $\alpha=64,128$ agrees to 2%.
  - **At $\alpha=1$:** the lower edge must reproduce *By Enough*'s $-4.6115842483$ to $10^{-10}$, and the upper edge
    $-0.3715817251504504$.
- **GA4 (report).**
  - **The observer's share:** the slice band's edges, and the width difference $B_S\setminus B(1)$ in $x$ at each
    edge. That is how much of *By Enough*'s band edges is the gauge observer.
  - **Small $\alpha$:** whether a gauge-type level becomes the floor in any sector. Theorem 2 still holds; such a band
    is just small.

**What would count against me.**
- **Against the theorems:** a GA0 or GA1 failure would mean the charge bookkeeping is wrong.
- **Against the asymptotics:** a competitor rising above its slice value, or a non-monotone edge, would contradict
  interlacing or Weyl monotonicity. That would point to a coding error, since both are theorems.
- **Against the observer picture:** the meaningful risk is GA2. A competitor with $c=0$ would mean a protected
  direction I have not named.

**Not claimed.** Neither operator is declared the physical one. The point is that Helike's own eigenvalue is the same
for both, and the difference between their bands is the observer's, with a sign and an order. Results will go in a
separate note.
