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
