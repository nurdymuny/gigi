# Small-volume Yang–Mills on the Berger–Poincaré sphere: Stage 0

Bee Rosa Davis · 6 December 2026 · Private working note. It follows draft 2 of the registration
(`poincare-small-volume-prereg-2026-12-06.md`). The registration is **not frozen**, so the observations below
can still shape it. Scripts and receipts: `research/poincare-small-volume-20261206/`.

## Status

| Item | Status | One line |
|---|---|---|
| P0.1 descent | **proved** | The nine modes descend. The flat members are exactly $M=0$ ($\theta$) and $M\in SO(3)$ ($\alpha$). |
| P0.2 factor 120 | **proved** | Volume $2\pi^2/120$; the action normalisation is confirmed numerically through P0.4. |
| P0.3 identifications | **proved** | Members of the family are gauge-equivalent only by a constant colour rotation. |
| P0.4(a) bound | **proved** (standard) | $S\ge8\pi^2/(120g^2)$ for every path from $\theta$ to $\alpha$, for every metric. |
| P0.4(b) $t=1$ | **proved** | The descended symmetric instanton is $M=\lambda(\tau)\mathbb 1$ with $\lambda=1/(1+e^{2(\tau-\tau_0)})$. |
| P0.4(c) $t\ne1$ | **proved, positively** | For every $t>0$ an ASD instanton from $\alpha$ to $\theta$ lies in the family, in the plane $\operatorname{diag}(a,b,b)$. It is not the round path. |
| P0.4(d) reduced action | **passed** | The flow-line action from the energy density equals $8\pi^2/120$ to $\le6\times10^{-14}$ at ten values of $t$. |
| P0.5 separation | **computed, not certified** | The minimum is at the $\alpha$ end, ratio 1.37–2.50 on the grid. Never below 1. |
| P0.6 simple zeros | **computed; certified secants** | $\partial_t\mathcal E_\alpha=+0.50119$ and $-0.08474$. The derivative certificate is pending. |
| P0.7 matching | **stated** | No bound on the reduction error. Layer C stays closed. |

## Conventions used here

- **Frame.** $e_a=-i\sigma_a$, $[e_a,e_b]=2\epsilon_{abc}e_c$; $\theta^i$ is the dual left-invariant coframe, so
  $d\theta^c=-\epsilon_{abc}\theta^a\wedge\theta^b$.
- **Metric.** $g_t=\operatorname{diag}(t,1,1)$ in $\theta$. The round case $t=1$ has radius 1.
- **Family.** $A=M_{ia}\theta^ie_a$. Colour rotations act by $M\mapsto MQ^T$.
- **Curvature.** The coefficient of $\theta^i\wedge\theta^j$ ($i<j$) in $F$ is
  $2(-\epsilon_{ijk}M_{kc}+\epsilon_{abc}M_{ia}M_{jb})\,e_c$.
- **The cubic.** Write $c(M)=|M|^2-2\det M$ and $G^{-1}=\operatorname{diag}(\sqrt t,1/\sqrt t,1/\sqrt t)$ acting on
  the rows of $M$.
- **The two exact identities**, symbolic in all nine entries and in $t$ (`p0_symbolic.txt`):
  1. Temporal-gauge ASD on $\mathbb R\times M_t$, restricted to the family, is $\dot M=-G^{-1}\nabla c$.
  2. $|F|^2_{\rm orth}=t^{-1/2}\,\langle\nabla c,G^{-1}\nabla c\rangle$. This is *Six Shapes*' $V=\tfrac12|\nabla W|^2$
     with $W\propto c$.
- **Builder mapping.** In the hash-checked builder the background rows are $2M_i/\sqrt{g_i}$, because its gauge basis
  is $e_a/2$. Checked: zero energy at both wells; the nine $\theta$ frequencies are $2\sqrt t$ (×3) and $2/\sqrt t$
  (×6); the six $\alpha$ frequencies are the holonomy paper's at $t=1$ and $2.5$; the $j=12$ floor at $\alpha$ is the
  paper's first exterior frequency (`builder_check.txt`).

## P0.1 Descent

1. Left translation by $\gamma\in2I$ preserves $\theta$, because $(\gamma x)^{-1}d(\gamma x)=x^{-1}dx$. So every
   constant $M$ defines a connection on the trivial bundle over $2I\backslash S^3_t$.
2. By identity 2, $F=0$ if and only if $\nabla c=0$, that is, $M=\operatorname{cof}M$.
3. Then $MM^T=\operatorname{cof}(M)M^T=(\det M)\mathbb 1$. So either $M=0$, or $(\det M)^2=(\det M)^3$, which gives
   $\det M=1$ and $M\in SO(3)$.
4. $M=0$ is $\theta$. $M=\mathbb 1$ is $x^{-1}dx$, whose holonomy downstairs is the inclusion (holonomy paper, §1), so it
   is $\alpha$. Every $Q\in SO(3)$ is a colour rotation of $\mathbb 1$.
5. Hence no member of the family is $\beta$.

## P0.2 The factor 120

- For a left-invariant field, the Lagrangian density is constant on the quotient. Integration multiplies it by
  $\operatorname{vol}=2\pi^2\sqrt t/120$.
- Kinetic and potential terms carry the same factor. So the reduced Hamiltonian is the one on $S^3_t$ with $g^2$
  replaced by $120g^2$.
- The action computed in P0.4(d) uses exactly this volume and lands on $8\pi^2/120$, which fixes the normalisation
  numerically as well.

## P0.3 No hidden identifications

Suppose a gauge transformation of the quotient relates $A$ to $A'$ in the family. Lift it to $\tilde g$ on $S^3$.
Gauge equivalence preserves the holonomy type, so the cases separate.

- **Flat.** $\theta$ and $\alpha$ have different holonomy downstairs. Within $\alpha$, every member is a colour
  rotation of $\mathbb 1$ (P0.1).
- **Non-flat with $\operatorname{rank}M\ge2$: irreducible.**
  1. For left-invariant $X,Y,Z$, $\nabla_XF(Y,Z)=[A(X),F(Y,Z)]$ plus values of $F$. So the holonomy algebra
     (Ambrose–Singer) contains every value $v$ of $F$, and every $[u,v]$ with $u$ in the image of $X\mapsto A(X)$.
  2. That image has dimension at least 2, so it contains some $u$ not parallel to a nonzero $v$.
  3. $v$ and $[u,v]$ generate $\mathfrak{su}(2)$. The stabiliser of $A'$ is therefore $\{\pm1\}$.
  4. Left translations $L_h$ fix $A$ and $A'$, so $\tilde g\circ L_h$ also relates them. Then
     $\tilde g(hx)\tilde g(x)^{-1}$ lies in the stabiliser, depends continuously on $h$, and equals $1$ at $h=e$.
  5. So $\tilde g$ is left-invariant, hence constant, and acts by $M\mapsto MQ^T$.
- **Non-flat with rank 1: reducible.**
  1. Write $M=mn^T$. Then $F=-2\,\epsilon_{ijk}m_k\,\theta^i\wedge\theta^j\otimes n$, which is injective in $m$.
  2. $F'=\tilde g^{-1}F\tilde g$ forces $m'=\pm m$ and $n'=\pm\operatorname{Ad}(\tilde g^{-1})n$ pointwise.
  3. So $M'=MQ^T$ for a constant rotation sending $n$ to $\pm n'$.

The argument never used invariance under $2I$, so it holds on $S^3$ as well. That is consistent with van den
Heuvel: his identifications pair the "c" family with the "d" family, never two members of the "c" family. Stage 2
therefore needs **no boundary conditions** beyond colour invariance.

## P0.4 The action

- **(a) The bound.** Pointwise, $|F|^2\,d{\rm vol}\ge|{\rm tr}\,F\wedge F|$ for the Hodge star of any metric. That
  gives $S\ge8\pi^2|\Delta CS|/g^2=8\pi^2/(120g^2)$, with equality only for (anti-)self-dual solutions.
- **(b) $t=1$.** The symmetric instanton on $\mathbb R\times S^3$ in temporal gauge is
  $A=\lambda(\tau)\,x^{-1}dx$, which is left-invariant, so it descends. In the family it is $M=\lambda\mathbb 1$.
  The reduced ODE below gives $\lambda'=-2\lambda(1-\lambda)$.
- **(c) Every $t>0$.** The Berger metric is left-invariant, so $*F_A$ is left-invariant whenever $A$ is. Hence the
  temporal-gauge ASD flow never leaves the family (identity 1). On $\operatorname{diag}(a,b,b)$ it is
  $$a'=-2\sqrt t\,(a-b^2),\qquad b'=-\tfrac{2}{\sqrt t}\,b\,(1-a),$$
  and the off-diagonal entries stay zero.

  **Claim.** The inner branch of the unstable manifold of $(1,1)$ converges to $(0,0)$.

  1. **Invariant square.** On the boundary of $[0,1]^2$ the field points inward or along the edge:
     - at $a=0$, $a'=2\sqrt t\,b^2\ge0$;
     - at $a=1$, $a'=-2\sqrt t(1-b^2)\le0$;
     - $b=0$ is invariant;
     - at $b=1$, $b'=-\tfrac{2}{\sqrt t}(1-a)\le0$.
  2. **Critical points.** In the square they are only $(0,0)$ and $(1,1)$.
  3. **Linearisation at $(1,1)$.** The rates are $-\sqrt t\pm\sqrt{t+8}$. The unstable one,
     $\sqrt{t+8}-\sqrt t$, is twice the *Six Shapes* breathing frequency. Its eigenvector has both components of the
     same sign, so the inner branch enters the open square.
  4. **Limit.** $c=a^2+2b^2-2ab^2$ decreases strictly along non-stationary orbits, and $c(1,1)=1$. So the
     $\omega$-limit is a critical point with $c<1$, which is $(0,0)$.

  So for every $t$ there is an ASD instanton from $\alpha$ to $\theta$ inside the family. Its action is exactly
  $8\pi^2/(120g^2)$.
  - It is not the round path: for $t\ne1$, $a\ne b$ along it.
  - Index: $\alpha$ has index 1 for $c$ in the family. So up to colour rotation and translation in $\tau$, this is the
    only connecting orbit in the family.
  - The opposite duality runs from $\theta$ to $\alpha$. Its outward branch from $\alpha$ escapes to infinity
    (`p04_flow.txt`).
- **(d) Registered quantitative test.**
  - **Computed:** I integrated the ASD flow (DOP853, rtol $10^{-13}$) at
    $t\in\{0.4,0.4822,0.6,1,1.5,2,2.1117,2.5,3,10\}$. I evaluated the action from the energy density
    $|\dot A|^2+|F|^2$, not from $c$.
  - **Result:** it equals $8\pi^2/120$ with relative deviation at most $6\times10^{-14}$. The registered tolerance was
    $10^{-8}$.
  - **Departure from the registration:** the registration said "path minimisation". Minimality is Bogomolny's
    inequality in (a), so I evaluated the action on the flow line instead of running a separate discrete
    minimisation.

## P0.5 Separation along the path (computed)

- **Quantity.** The ratio $\rho$ is the square root of the lowest eigenvalue of $H+GG^*$ over the Poincaré sectors
  $j\in\{12,20,24,\dots,60\}$, divided by the largest $\sqrt{|{\rm eig}|}$ of the nine-mode Hessian.
- **Sampling.** Each $t$ uses 60 points, uniform in arclength along the P0.4(c) path (`p05_sep.json`).
- **Result.** At every $t$ the minimum sits at the $\alpha$ end. There it is the holonomy paper's ratio of the first
  exterior frequency to the band top, which equals 1 exactly at $t=1/7$ and $9/2$.

| $t$ | 0.40 | 0.4822 | 0.60 | 1.0 | 1.5 | 2.0 | 2.1117 | 2.5 | 3.0 |
|---|---|---|---|---|---|---|---|---|---|
| min $\rho$ | 1.635 | 1.785 | 1.977 | 2.500 | 2.039 | 1.764 | 1.716 | 1.574 | 1.372 |

The tower floor is in sector 12 everywhere.

**Still needed for a certificate.**
- Interval eigenvalue bounds.
- A Lipschitz bound in the path parameter between samples.
- A bound for sectors $j>60$.

The $\alpha$-end value is already exact, by the holonomy paper's theorem.

**This matters for Stage 2.** Draft 1's cut "$\rho\ge2$" would pass only $0.6\lesssim t\lesssim1.5$. Draft 2's
$\rho>1$ with a margin passes the whole grid, but the margin is thin near $t=3$.

## P0.6 Simple zeros (computed)

- **Certified secant slopes**, from the receipt's endpoint enclosures: $+0.5012$ on $(0.48220,0.48222)$ and
  $-0.0847$ on $(2.11166,2.11168)$.
- **Computed derivatives** (finite sum in double precision, which matches the certified endpoints to
  $3\times10^{-12}$; `p06_deriv.json`): $\partial_t\mathcal E_\alpha=+0.501186$ and $-0.084743$, with
  $\partial_t^2\mathcal E_\alpha\approx-2.82$ and $+0.005$.
- **What a certificate needs.** Any certified bound $|\partial_t^2\mathcal E_\alpha|<2.5\times10^4$ on the first
  bracket and $<4.2\times10^3$ on the second makes the zeros simple and unique in their brackets. That is a margin of
  at least $10^3$.
- **Missing step.** A bound for the $t$-derivatives of the small-$\tau$ deck remainder. The $\tau\ge T$ sum
  differentiates term by term.

## P0.7

Unchanged from the registration. The controls $-173/90$ and $b_0=22/3$ check code only. Nothing here bounds the
reduction error.

## Consequences for the registration (not yet frozen)

1. **P0.4(c)** is no longer an open question. The tunnelling path at every $t$ is a genuine instanton of the full
   theory, and it lies in the family. That is stronger than I registered, and it makes layer A carry the action for
   every $t$.
2. **The validity cut** should use the computed $\rho(t)$. I suggest certifying P0.5 first and then fixing the
   margin, before Stage 1.
3. **Stage 1's grid** can stay as it is. Every grid value passed P0.5 (computed).
4. **P0.6** needs the derivative certificate before Stage 1½ freezes the slopes.
