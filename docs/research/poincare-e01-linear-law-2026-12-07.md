# E0.1: the soft multiplet's linear law

Bee Rosa Davis · 7 December 2026 · Result for Stage E0.1 of the enlarged-slow-space registration
([`poincare-enlarged-slow-space-prereg-2026-12-07.md`](poincare-enlarged-slow-space-prereg-2026-12-07.md)).
Script and receipt: `research/poincare-small-volume-20261206/e01_identity.py`, `e01_identity.json`.

**Status:** proved. The operator identity is checked in exact arithmetic and extended to every spin by the argument
in Step 2. The spectral statement follows from it by angular-momentum algebra.

## Theorem

On the round sphere ($t=1$), at the homogeneous background $M=\lambda\mathbb 1$ (the van den Heuvel valley, with
$\theta$ at $\lambda=0$ and $\alpha$ at $\lambda=1$), let $A_j(\lambda)=H+GG^*$ be the background Feynman-gauge
operator in sector $j\ge4$. Then $A_j(\lambda)$ has the eigenvalue
$$
E_j(\lambda)=j^2-4(j-1)\lambda,
$$
with multiplicity $j-3$ in each copy of $V_j$. Its eigenvectors are orthogonal to the gauge directions, so it is also
an eigenvalue of the Yang–Mills Hessian $H$ on the Coulomb slice. It vanishes at
$$
\lambda^\ast_j=\frac{j^2}{4(j-1)},
$$
and is negative beyond. On the Poincaré quotient the first surviving sector is $j=12$, with $m_0(12)=1$. So the
multiplet is nine-fold, its eigenvalue is $144-44\lambda$, and $\lambda^\ast=36/11$.

**Consistency checks.**
- At $\theta$, $E_j(0)=j^2$: the free lower interior branch $\sqrt{1+j(j+2)}-1=j$, squared.
- At $\alpha$, $E_j(1)=(j-2)^2$: the inclusion's twisted sector $j-2$. For $j=12$ this is the holonomy paper's
  first exterior frequency, $10$.

## Proof

**Step 1. The operator, in angular-momentum form.**

Write the sector's carrier space as frame $\otimes$ colour $\otimes V_j$, with three spin operators:
- $J$ on $V_j$, spin $s=j/2$, with $\rho(e_k)=-2iJ_k$;
- $L$ on the frame index, spin 1;
- $S$ on the colour index, spin 1;

where $(L_k)_{ab}=(S_k)_{ab}=-i\epsilon_{kab}$. Then
$$
A_j(\lambda)=(2J+L+2\lambda S)^2+2-8(\lambda^2-\lambda)\,L\cdot S. \tag{1}
$$

Here is where each term comes from:
- The covariant derivative of the background is $-2i(J+\lambda S)$.
- The Levi-Civita connection on one-forms on the unit round $S^3$ contributes $-iL$.
- The Ricci curvature contributes $2$.
- The field strength of $A=\lambda\vartheta$ is proportional to $(\lambda^2-\lambda)$. Through the $2[F_{ij},\cdot\,]$
  coupling of the background Feynman operator, it acts as $L\cdot S$.

The constants are fixed, and (1) is verified, as follows.

**Step 2. Equation (1) holds exactly, for every spin.**

- **Exact check.** The script transcribes the builder (`hessian_and_gauge` at metric $(1,1,1)$, $M_i=2\lambda e_i$,
  frame brackets $2\epsilon$, gauge structure constants $\epsilon$) in exact arithmetic with radicals. For $j=4,6,12$
  and $\lambda=0,1,2$, every entry of the difference between the builder and (1) simplifies to exactly $0$.
- **The transcription is the builder.** Against the hash-checked floating-point builder itself, (1) agrees entry by
  entry to $1.1\times10^{-13}$ for $j=4,6,8,12,20,24$ at six values of $\lambda$.
- **Extension in $\lambda$.** Both sides are polynomials in $\lambda$ of degree two. Agreement at three values gives
  agreement for all $\lambda$.
- **Extension in spin.**
  - Both sides are polynomials of degree at most two in $J_1,J_2,J_3$, with $9\times9$ matrix coefficients on frame
    $\otimes$ colour that do not depend on $s$. The builder uses $\rho=-2iJ$ with no explicit $s$, and so does (1).
  - Using $[J_a,J_b]=i\epsilon_{abc}J_c$, the difference reduces to
    $$
    \Delta(s)=Z_0+s(s+1)Z_1+\sum_aY_a\,J_a+\sum_qY_q\,Q_q,
    $$
    where $Q_q$ are the five symmetric traceless quadratic combinations. The only $s$-dependence is through
    $\sum_aJ_a^2=s(s+1)$.
  - For $s\ge1$ the operators $\mathbb 1$, $J_a$ and $Q_q$ are linearly independent on $V_s$. They are the nonzero
    spherical tensor operators of ranks $0$, $1$ and $2$.
  - So $\Delta(s_1)=\Delta(s_2)=0$ at two distinct spins $\ge1$ forces $Y_a=Y_q=0$, and then
    $Z_0+s_1(s_1+1)Z_1=Z_0+s_2(s_2+1)Z_1=0$, so $Z_0=Z_1=0$.
  - The exact check covers three spins, $s=2,3,6$. Hence (1) holds for every spin.

**Step 3. The multiplet.**

- **Symmetry.** Every term of (1) is built from $J^2$, $L^2$, $S^2$, $J\cdot L$, $J\cdot S$ and $L\cdot S$. So $A_j$
  commutes with the total angular momentum $K=J+L+S$.
- **One copy.** Couple $L$ and $S$ first: $1\otimes1=0\oplus1\oplus2$. Then
  $s\otimes0=s$, $s\otimes1=(s-1)\oplus s\oplus(s+1)$, and $s\otimes2=(s-2)\oplus\cdots\oplus(s+2)$. So for $s\ge2$
  the total spin $K=s-2$ occurs **exactly once**, inside $T=L+S$ of spin 2. On that $(2K+1)$-dimensional space
  $A_j$ is a scalar, and its eigenvalue is any diagonal matrix element.
- **The Casimirs.** On it $T^2=6$, so $L\cdot S=\tfrac12(6-2-2)=1$, and
  $J\cdot T=\tfrac12\big(K(K+1)-s(s+1)-6\big)=-2(s+1)$.
- **Splitting $J\cdot T$.** By the projection theorem in the $T=2$ multiplet, $L\to\frac{L\cdot T}{T^2}T=\frac{3}{6}T$,
  and likewise for $S$. So $J\cdot L=J\cdot S=-(s+1)$.
- **Assembly.** Expanding (1), with $J^2=s(s+1)$ and $L^2=S^2=2$:
$$
4s(s+1)+2+8\lambda^2-4(s+1)-8\lambda(s+1)+4\lambda+2-8\lambda^2+8\lambda
=4s^2-(8s-4)\lambda=j^2-4(j-1)\lambda.
$$
  The $\lambda^2$ terms cancel exactly: the $8\lambda^2$ from $(2\lambda S)^2$ against the field-strength term.
- **Multiplicity.** It is $2K+1=j-3$ per copy of $V_j$.

**Step 4. The multiplet is physical.**

- **No gauge component.** The gauge map $G$ takes colour $\otimes V_j$ (total spins $s-1,s,s+1$) into one-forms, so
  its image has no $K=s-2$ component.
- **Hence a Hessian eigenvalue.** For $\psi$ in the multiplet, $G^*\psi=0$, so $GG^*\psi=0$ and
  $H\psi=A_j\psi=E_j\psi$.
- **What that means.** At $\lambda>\lambda_j^\ast$ the Yang–Mills energy decreases quadratically in these
  gauge-orthogonal directions. Since $M=\lambda\mathbb 1$ is not a critical point for $\lambda\ne0,\tfrac12,1$, this
  is a statement about the shape of the energy, not about a classical instability of a solution.

$\blacksquare$

## What the quotient does

On the three-sphere every sector is present. The threshold $\lambda^\ast_j=j^2/(4(j-1))$ increases with $j$ for
$j\ge2$, so among multiplets of this type the first to go soft on $S^3$ is $j=4$, at $\lambda^\ast=4/3$. The Poincaré
quotient keeps only $j\in\{0,12,20,24,\dots\}$, which pushes the first of them out to $\lambda^\ast=36/11\approx3.27$.

This is a precise sense in which the quotient stiffens the valley. Two cautions:
- It concerns this family of multiplets along this ray only. Other modes and other directions are not covered by the
  theorem. The first-look map shows earlier softening along $-\mathbb 1$.
- The claim that the multiplet is the *softest* sector-12 mode for $\lambda\ge0$ is computed, not proved.

## Consequences for the enlarged study

- **The natural candidate.** The soft multiplet in sector 12 is nine-dimensional and physical. With the nine
  homogeneous modes it gives an 18-dimensional slow space.
- **A closed form.** Along the round valley, $E_{12}(\lambda)=144-44\lambda$, with no fitting.
- **Q1 is settled.** It is proved for the round metric, including the multiplicity. Its continuation to $t\ne1$ and
  off the symmetric ray is the rest of E0.1: the circle symmetry replaces $SO(3)$, and $K$ is replaced by its circle
  component.

---

## Off the round sphere (7 December 2026)

Scripts and receipts: `e01b_berger.py`, `e01b_berger.json`, `e01c_softpoints.py`, `e01c_softpoints.json`.

### Theorem 2 (the Berger operator on the plane)

On the Berger sphere $g_t=\operatorname{diag}(t,1,1)$, at $M=\operatorname{diag}(a,b,b)$, in every sector $j$,
$$
H+GG^*=\sum_i\big(2J_i/s_i+\gamma_iL_i+2\mu_iS_i\big)^2+2t+(4-4t)L_0^2-2\sum_k\phi_kL_kS_k, \tag{2}
$$
where
- $s=(\sqrt t,1,1)$ are the frame scale factors;
- $\gamma=\big((2-t)/\sqrt t,\sqrt t,\sqrt t\big)$ is the Levi-Civita connection on one-forms;
- $\mu=(a/\sqrt t,\,b,\,b)$ is the background;
- $\phi=\big(4(b^2-a),\ 4b(a-1)/\sqrt t,\ 4b(a-1)/\sqrt t\big)$ are the field strength's components,
  $F_{ij}=\phi_k\epsilon_{ijk}e_k$;
- $2t+(4-4t)L_0^2$ is the Berger Ricci tensor $\operatorname{diag}(2t,4-2t,4-2t)$ written in $L$.

At $t=1$, $a=b=\lambda$ this reduces to (1).

**Proof.**
- **Exact, symbolic.** In exact symbolic arithmetic in $a$, $b$ and $u=\sqrt t$, the difference between the
  transcribed builder and (2) is identically zero for $j=4$ and $6$.
- **Extension to every spin.** For fixed $(a,b,u)$ both sides are polynomials of degree at most two in $J$, with
  coefficients independent of $s$. The argument of Step 2 then extends the identity to every spin.
- **Independent exact check at $j=12$.** Both sides have degree at most 2 in $a$ and in $b$, and $u^2\times$(each side)
  is a polynomial of degree at most 4 in $u$. Exact agreement on a $4\times4\times5$ rational grid therefore covers
  $j=12$ directly.
- **The transcription is the builder.** Against the hash-checked builder, (2) agrees entry by entry to
  $2.3\times10^{-13}$ at random $(t,a,b)$ for $j=4,\dots,24$.

$\blacksquare$

### Corollary (symmetries)

- **Circle charge.** (2) commutes with $K_0=J_0+L_0+S_0$, so it is block-diagonal in the circle charge $k$.
- **Reflection $k\to-k$.** The rotation by $\pi$ about axis 1, applied to all three spins at once, reverses the signs
  of the axis-0 and axis-2 components of $J$, $L$ and $S$. Every term of (2) is invariant under that: the axis-0 and
  axis-2 brackets are squared, and each $L_kS_k$ is a product of two flipped components. So the spectrum is
  symmetric under $k\to-k$.

### Theorem 3 (first-order splitting of the soft multiplet)

Near the round sphere, on the ray $a=b=\lambda$, with $\delta=t-1$ and $K=j/2-2$, the $2K+1$ states of the soft
multiplet split by charge $k$ as
$$
E_k(\lambda,t)=E_j(\lambda)\big(1-\tfrac\delta3\big)+\delta\,\beta_j(\lambda)\,\big(3k^2-K(K+1)\big)+O(\delta^2),
\qquad
\beta_j(\lambda)=-\frac{4j^2-8(2j+1)\lambda+24\lambda^2}{3(j-1)(j-2)}.
$$
The formula holds wherever the multiplet is isolated from other levels of the same charge at $t=1$, which is the
generic case.

**Proof.**
- **Why the first-order shift has this form.** By the Corollary, first-order degenerate perturbation theory on the
  multiplet is already diagonal in $k$. The perturbation $\partial_tA|_{t=1}$ is quadratic in the vector operators
  $J$, $L$ and $S$, so it contains tensors of rank at most 2. By Wigner–Eckart its diagonal elements are
  $\alpha+\beta(3k^2-K(K+1))$. A rank-1 term, odd in $k$, is excluded by the reflection.
- **The two coefficients exactly.** They are traces against the exact projector onto total spin $K$, a polynomial in
  $K^2$:
  $\alpha=\operatorname{Tr}(P_K\,\partial_tA)/(2K+1)$ and
  $\beta=\operatorname{Tr}\big(P_K(3K_0^2-K(K+1))\,\partial_tA\big)\big/\sum_k(3k^2-K(K+1))^2$.
  - Computed exactly in a rational basis of $V_s$ (traces are similarity-invariant), they equal $-E_j/3$ and
    $\beta_j$ for $j=6,8,12$ at $\lambda=0,1,2$.
  - Both are polynomials in $\lambda$ of degree at most 2, so three values fix them.
  - For $j=10,14,16,20$ the same closed forms reproduce floating-point values.
- **Status.** The general-$j$ formula is therefore proved for $j=6,8,12$, including the case needed, and checked for
  four more sectors. A proof for every $j$ needs the reduced matrix elements in closed form.

$\blacksquare$

### Consequences

- **$\beta_j<0$ for every $\lambda$.** The numerator's discriminant is $64(-2j^2+4j+1)<0$ for $j\ge3$.
  - For $t>1$ the extreme charges $k=\pm K$ soften first.
  - For $t<1$ the neutral charge $k=0$ softens first.

  This is what the first look saw.
- **For $j=12$.** With $K=4$,
  $E_k=(144-44\lambda)(1-\tfrac\delta3)+\delta\,\frac{-288+100\lambda-12\lambda^2}{165}(3k^2-20)$. The soft points
  move as
  $$
  \lambda^\ast_k(t)=\frac{36}{11}-(t-1)\,\frac{180}{14641}\,(3k^2-20)+O\big((t-1)^2\big).
  $$
- **Non-perturbative check** (`e01c_softpoints.json`; floating point; lowest eigenvalue of each 9×9 charge block on
  $a=b=\lambda$):

| $t$ | $\lambda^\ast_0$ | $\lambda^\ast_{\pm2}$ | $\lambda^\ast_{\pm4}$ | softest |
|---|---|---|---|---|
| 0.4822 | 3.0789 | 3.1978 | 3.5293 | $k=0$ |
| 0.95 | 3.2600 | 3.2676 | 3.2904 | $k=0$ |
| 1 | 36/11 | 36/11 | 36/11 | all |
| 1.05 | 3.2846 | 3.2775 | 3.2560 | $k=\pm4$ |
| 2.1117 | 3.4253 | 3.3304 | 3.0276 | $k=\pm4$ |
| 3 | 3.4679 | 3.3398 | 2.9215 | $k=\pm4$ |

  At $t=0.95$ and $1.05$ the first-order formula agrees to about $5\times10^{-4}$, as $O(\delta^2)$ requires. Further
  out it gives the right ordering and direction, but not the values.

### What remains open in E0.1

- That the multiplet is the **softest** sector-12 mode (computed, not proved).
- The general-$j$ proof of $\beta_j$.
- The soft locus **off the ray** $a=b$. Theorem 2 gives the exact operator on the whole plane, so the remaining work
  is 9×9 charge blocks, not a new derivation.
- The quotient-specific direction $-\mathbb 1$, which softens earlier, at about $\lambda\approx2.3$–$3.3$, and lies
  outside this multiplet's description.
