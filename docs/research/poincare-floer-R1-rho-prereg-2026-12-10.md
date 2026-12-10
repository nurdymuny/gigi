# Registration R1: the rho invariant of α on the Poincaré sphere, from the room spectra

Bee Rosa Davis · 10 December 2026 · **Registered before any code for this measurement is written or run.**
- F2 was running when this was written. Its log showed rooms up to 88; its verdict was not yet written.
- Auckly's value (below) was found after F2 was registered, and is known as this is written.

## What the rho invariant is

**Definition.** For a flat connection $\alpha$, the Atiyah–Patodi–Singer rho invariant compares the spectral
asymmetry of the twisted operator with the untwisted one:
$$\rho(\alpha)=\eta(K_\alpha)-\eta(K_\theta),\qquad \eta(K)=\Big[\sum_{\lambda\neq0}\operatorname{sign}(\lambda)\,|\lambda|^{-s}\Big]_{s=0},$$
continued analytically to $s=0$. $K$ is F2's operator on $(\Omega^0\oplus\Omega^1)\otimes\mathfrak{su}(2)$, and its
kernel is excluded from $\eta$. Because $\alpha$ is flat, the local terms cancel, so $\rho$ is a finite, exact
number.

**Auckly's value** (arXiv:math/9712222, §"The first example"). For the fundamental representation of $\Sigma(2,3,5)$:
> "ρ_Σ(2,3,5)(α) = 28/15 + 3 = 73/15 … CS_Σ(2,3,5)(α) = 1/120. Filling in Lemma 1 gives the final answer:
> SF(θ, α) = 1."

**His Lemma 1:**
$$\mathrm{SF}(\alpha_0,\alpha_1)=8\big(\mathrm{CS}(\alpha_1)-\mathrm{CS}(\alpha_0)\big)+\tfrac12\big(\rho(\alpha_1)-\rho(\alpha_0)-h(\alpha_1)-h(\alpha_0)\big),$$
with $h(\theta)=3$ and $h(\alpha)=0$. Its sign and zero-mode conventions are those of [FS90], which are F2's.

## The predictions

**P1, internal consistency, single-valued once F2 is scored.** Lemma 1, applied to my own numbers, with
$\mathrm{SF}_{F2}$ the integer F2 counts (not reduced mod 8) and $\mathrm{CS}(\alpha)=1/120$:
$$\rho_{\rm mine}(\alpha)=2\big(\mathrm{SF}_{F2}-8\cdot\tfrac1{120}\big)+3 .$$
- If $\mathrm{SF}_{F2}=1$: $\rho=73/15$.
- If $\mathrm{SF}_{F2}=4$: $\rho=163/15$.
- Whatever F2 returns, P1 is fixed by it before R1 runs.

**P2, against the literature.** $\rho_{\rm mine}(\alpha)=73/15$, Auckly's value, in his orientation. If F2 places my
sphere in the reversed orientation, the prediction is $-73/15$, and P2 is read with that sign.

## What is computed

1. **Exact room spectra.**
   - At $\theta$, room $j$ (each value three times, for the internal directions): $\pm\sqrt{j(j+2)}$, $j+1$ times
     each; $-(j+2)$, $j+3$ times; $+j$, $j-1$ times; and in room 0, $0$ once and $-2$ three times. This is F2's
     control C2, which held to $10^{-12}$.
   - At $\alpha$, room $j$: closed forms obtained from the representation theory. The covariant derivative at the
     Maurer–Cartan connection is the tensor representation spin-$j/2$ $\otimes$ spin-1.
   - Each closed form is checked against F2's numerical operator in every room $j\le120$, to $10^{-10}$.
2. **The exact η.**
   - The $\pm$ pairs cancel exactly.
   - What remains, in each of $\theta$ and $\alpha$, is a sum over rooms of integer (or closed-form) eigenvalues,
     weighted by the Molien multiplicity $m_j$.
   - $m_j$ is a quasi-polynomial in $j$ of period 60, so each sum is a finite combination of Hurwitz zeta
     functions $\zeta(s,a)$, continued to $s=0$ exactly, in rational arithmetic (sympy).
   - $\rho(\alpha)=\eta(K_\alpha)-\eta(K_\theta)$, as an exact rational.
3. **A numerical cross-check, not a gate.** Smooth cutoffs, $\sum m_j\sum\operatorname{sign}(\lambda)\,e^{-\epsilon|\lambda|}$
   and $\sum m_j\sum\operatorname{sign}(\lambda)\,e^{-(\epsilon\lambda)^2}$, as differences between $\alpha$ and
   $\theta$, extrapolated to $\epsilon\to0$. They must agree with the exact value to $10^{-6}$.

## Gates

- **R1-a:** the closed-form room spectra match F2's operator in every room $j\le120$, to $10^{-10}$.
- **R1-b:** the exact $\rho(\alpha)$ equals P1. That is internal consistency of my own spectral flow, CS value and
  rho through Lemma 1.
- **R1-c:** the exact $\rho(\alpha)$ equals P2, $\pm73/15$ with the sign set by F2's orientation.
- **R1-d:** the two cutoff estimates agree with the exact value to $10^{-6}$.

**R1 passes** if all four hold. If R1-b holds and R1-c does not, my numbers are self-consistent but disagree with
the literature; the conventions are then compared in the open. If R1-b fails, something in F2, the CS
normalisation or the η evaluation is wrong, and the report says which.

## How it will be read

- **A pass** gives an exact, rational rho invariant of the Poincaré sphere, computed from its vibrations room by room
  through the Molien series, and agreeing with a value obtained in 1997 by a cobordism and the G-signature theorem.
- It is a finer test than a spectral flow: an exact fraction, not a residue mod 8.
- It is exact by construction, because the spectra are closed forms and the zeta continuation is symbolic. It does
  not need interval arithmetic.
- **Related prior work:** Degeratu (2008) relates eta invariants on $S^{2n-1}/\Gamma$ to Molien series, for the Dirac
  operator. Gilkey (1984), as cited, computed eta invariants of twisted signature operators on spherical space forms.
  R1's route is the same family of ideas, applied to this operator at this flat connection.
