# Beyond nine modes: the soft sector-12 multiplet and tunnelling on the Berger–Poincaré sphere

Bee Rosa Davis · 7 December 2026 · **Registration draft. Not frozen.** Stage E0 below is classical and may run now.
Everything from E1 on waits for a frozen version of this document. Companion to the nine-mode registration
([`poincare-small-volume-prereg-2026-12-06.md`](poincare-small-volume-prereg-2026-12-06.md)) and its draft
Amendment 1.

## Why a second study

The nine-mode study can only be controlled at couplings where tunnelling is invisible. Draft Amendment 1 shows why:
- The nine-mode ground state at $\theta$ has variance $G/2=60g^2$ in every Frobenius direction.
- Fast–slow separation fails beyond $|M|_F\approx2$, and a tower mode goes unstable near $|M|\approx3$–$5$.
- So any controlled nine-mode calculation has a tunnelling action of at least about 500.

To see tunnelling between $\theta$ and $\alpha$, the slow space must contain the directions that soften there.

**What enlarging the space cannot do.** The $\alpha\to\theta$ instanton lies in the nine-mode family for every $t$ and
saturates the topological bound $8\pi^2/(120g^2)$ (Stage 0, P0.4). No enlarged space has a cheaper tunnelling path.
What enlargement buys is *validity at larger $G$*: wells, barrier shape and prefactor computed with the directions
that matter, at couplings where $8\pi^2/G$ is tens, not thousands.

## First look (computed, floating point, not certified)

These come from `research/poincare-small-volume-20261206/e0_firstlook.py` and `e0_firstlook.json`.

**Where the nine-mode picture ends.** The table gives the first $\lambda$, along the ray $M=\lambda u$, at which the
lowest sector-12 eigenvalue of $H+GG^*$ (a) falls below the largest nine-mode $|$eigenvalue$|$, and (b) becomes
negative. $\lambda=1$ on the first ray is $\alpha$.

| ray $u$ | $t=0.4822$ | $t=1$ | $t=2.1117$ | $t=3$ |
|---|---|---|---|---|
| $\mathbb 1$ (through $\alpha$) | 1.9 / 3.1 | 2.1 / 3.3 | 1.9 / 3.1 | 1.6 / 3.0 |
| $-\mathbb 1$ | 1.4 / 3.0 | 1.6 / 3.3 | 1.2 / 2.6 | 1.0 / 2.3 |
| $\operatorname{diag}(1,0,0)$ | 2.5 / 5.4 | 2.7 / 4.9 | 2.4 / 4.1 | 2.2 / 3.7 |
| $\operatorname{diag}(0,1,1)$ | 2.0 / 4.2 | 2.1 / 4.3 | 1.8 / 4.1 | 1.5 / 3.7 |

The ray $\operatorname{diag}(1,-1,-1)$, which is a colour rotation of $\mathbb 1$, reproduces the first row exactly.

**A nine-fold multiplet with an exact linear law** (round sphere). On $M=\lambda\mathbb 1$ at $t=1$, a nine-fold
sector-12 multiplet has eigenvalue
$$
144-44\lambda
$$
to $3\times10^{-14}$ at ten values of $\lambda$ between $-2$ and $4$.
- It passes through $12^2$ at $\theta$ and $10^2$ at $\alpha$, the holonomy paper's first exterior frequency.
- It is the softest sector-12 mode for $\lambda\ge0$.
- It reaches zero at $\lambda^\ast=36/11$.
- There is no $\lambda^2$ term.

**What softens.**
- The soft sector-12 modes carry circle charge $\pm8$ in doubled units, not the Helike twist charge $\pm16$. This is a
  different mode from the one in the floor papers.
- Sector 20 stays well above them on the symmetric ray: its floor is at least 134 up to $\lambda=3.5$.
- The number of sector-12 modes below the sector-20 floor falls from 117 at $\theta$ to 20–33 near the instability.

A slow space of the nine modes plus the soft sector-12 modes, about 18 to 40 real directions, is the natural
candidate. The count of 18 also appears in van den Heuvel's slow space on $S^3$. The physics differs: his extra nine
are $j=2$ modes, which do not survive the Poincaré quotient.

## Stage E0: classical structure (may run now)

- **E0.1 Prove the linear law.**
  - Identify the nine-fold multiplet under the symmetry of $M=\lambda\mathbb 1$ at $t=1$, the diagonal $SO(3)$.
  - Show its eigenvalue is exactly $144-44\lambda$, and so $\lambda^\ast=36/11$.
  - Then find its continuation off the round metric and off the symmetric ray. A closed form in $(a,b,t)$ on the
    plane is the target.
  - Failing a proof, certify it with interval arithmetic on a grid with a Lipschitz bound.
- **E0.2 The instability locus.** *Done 7 December 2026, computed with certified lower bounds: [E0.2](poincare-e02-instability-locus-2026-12-07.md).*
  - Map $\Sigma_t=\{M:\lambda_{\min}(\text{sector }12)=0\}$ in the nine-dimensional family, modulo symmetry, at the
    grid $t$.
  - Report its distance from both wells and from the instanton.
  - Certify the part of $\Sigma_t$ nearest the valley.
- **E0.3 The enlarged classical potential.** *First pass done 7 December 2026 (round sphere, sectors 0+12): [E0.3](poincare-e03-enlarged-potential-2026-12-07.md). Sectors 20 and 24 still to come.*
  - Write the Yang–Mills energy on $S=(\text{nine modes})\oplus(\text{soft sector-12 modes})$, with the omitted
    sectors eliminated at tree level to a declared order.
  - The truncation is not dynamically closed, because products of sector-12 modes source sectors 0, 12, 20, 24, and
    so on. It is a declared model, and the elimination order is part of the registration.
  - Find its critical points near the valley, including any new saddle or minimum past $\Sigma_t$.
  - Check that the $\alpha\to\theta$ instanton remains a solution with the same action.
- **E0.4 Choose the slow set.**
  - Fix a rule before any quantum computation, for example: every sector-12 mode whose frequency comes within a
    factor 1.3 of the slow set's largest anywhere in the region E2 will need.
  - Record the resulting dimension.

## Stage E1: separation and the one-loop potential for the enlarged slow set

- **E1.1** Certify a new ratio $\rho_E$ (the lowest frequency outside the slow set over the largest inside it) on the
  region E2 will need, with the threshold carried over: $\rho_E>1.3$.
- **E1.2** Compute the one-loop potential of everything outside the slow set, reusing the Stage 1 machinery with the
  slow modes excluded from the trace. Use the same controls: $\log\mu$ coefficient, the well offsets, convergence and
  fit errors.

## Stage E2: tunnelling

- **Couplings** are fixed after E1 by a rule stated now: $G=120g^2\in\{1,2,5,10\}$, kept only where the validity cut
  passes on the E1 region.
- **Methods**, two independent ones:
  - **Semiclassical.** The tunnelling splitting $\Delta(G,t)$ from the instanton and its fluctuation determinant in
    the slow space. It is valid while $S=8\pi^2/G\gg1$, which means $S\ge8$ on this grid.
  - **Nonperturbative.** Path-integral Monte Carlo for the ground state and the lowest gap.

  The two must agree where both apply.
- **The question:** for which $(t,G)$ is $\Delta$ comparable to the well-energy difference, so that the ground state
  is genuinely shared between $\theta$ and $\alpha$? Within the window of Theorem 3, does tunnelling or the soft
  multiplet change which sector hosts the ground state?

## Predictions

Q1 is registered now. The others are to be fixed before E2.

- **Q1** (classical; registered now). At $t=1$, $\lambda^\ast=36/11$ exactly, with a nine-fold multiplet.
  **Proved 7 December 2026** ([E0.1](poincare-e01-linear-law-2026-12-07.md)): $E_j(\lambda)=j^2-4(j-1)\lambda$ for
  every $j\ge4$, with multiplicity $j-3$ per copy, gauge-orthogonal; for $j=12$ this is $144-44\lambda$,
  $\lambda^\ast=36/11$.
  Off the round sphere (same note): an exact operator formula on the whole plane $\operatorname{diag}(a,b,b)$ for every
  $t$, and the first-order charge splitting. Extreme charges soften first for $t>1$, the neutral charge for $t<1$.
- **Q2** (consistency). For $G\to0$ the enlarged model reproduces the nine-mode results, R1 and the Stage 1½ slopes,
  within the stated numerical tolerance.
- **Q3** (tunnelling scale). The coupling $G_c(t)$ at which $\Delta$ equals the well-energy difference is reported
  with semiclassical and Monte Carlo values. No window is predicted; it is exploratory until E1 is done.
- **Q4** (ordering). Whether, at $G$ near $G_c$, the ground state's weight in the $\alpha$ well differs from the
  nine-mode prediction by more than the stated error. Exploratory.

## Validity, carried over

The frozen nine-mode rules carry over: the cut $\rho>1.3$ (now $\rho_E$), and less than $10^{-3}$ of the ground
state's weight outside the certified region. They apply to the enlarged slow set.

## What this does not claim

- That the soft sector-12 multiplet is physically "the" missing degree of freedom. It is the first one the spectrum
  identifies.
- That the truncated classical potential is the Yang–Mills energy. It is a declared model with a stated elimination
  order.
- Anything about the interacting vacuum beyond the stated slow-space model.
- Anything about $\beta$. It remains outside the family.

## Decisions before freezing

1. The slow-set rule (E0.4) and the tree-level elimination order (E0.3).
2. The coupling rule and grid for E2.
3. Whether Path-integral Monte Carlo is in scope, or the first version is semiclassical only.
