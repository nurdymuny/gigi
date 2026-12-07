# Small-volume Yang–Mills on the Berger–Poincaré sphere: registration

Bee Rosa Davis · 6 December 2026 · **Frozen 6 December 2026, before any Stage 1 computation.** This is binding
from the commit that adds this line. Changes after it go in dated amendments below. Follows *Flat Holonomy and the
Six-Mode Band on the Berger–Poincaré Sphere* (the *holonomy paper*). Stage 0 results:
[`poincare-small-volume-stage0-2026-12-06.md`](poincare-small-volume-stage0-2026-12-06.md).

## The question

The holonomy paper shows that the one-loop energy of the inclusion sector $\alpha$ crosses the trivial sector
$\theta$ twice on the Berger family. The certified brackets are $(0.48220,0.48222)$ and $(2.11166,2.11168)$.
Throughout, its six homogeneous modes stay strictly isolated. It also shows that the six modes alone cannot decide
the order. That is a Gaussian statement about two separate wells.

I want to know what a nine-mode effective Hamiltonian says when both wells, the barrier and tunnelling are in one
quantum problem. I keep three layers apart:

- **(A) What follows from the classical action.** These are statements about flat classes, Chern–Simons values,
  action bounds and the tree-level reduced model. They are proved, or quoted from proofs.
- **(B) What the effective Hamiltonian can test.** This is the two-well spectrum of a stated nine-mode Hamiltonian,
  with one-loop tower corrections, at small coupling. These are computed results about that Hamiltonian.
- **(C) What would need a claim about the full theory.** This means the ground-state sector of Yang–Mills itself,
  the $\beta$ well, and an error bound for the reduction. Nothing here is claimed. Each item says what it would need.

The template is the small-volume programme: Lüscher on $T^3$, and van Baal and van den Heuvel on $S^3$.

## What is known (checked 6 December 2026)

- **$S^3$.**
  - B. van den Heuvel, *Glueballs on the three-sphere*, Nucl. Phys. B488 (1997) 282–334,
    [hep-lat/9608101](https://arxiv.org/abs/hep-lat/9608101). It uses 18 low modes, a one-loop effective action
    from the tower, Rayleigh–Ritz with Temple bounds, and $\theta$ through boundary conditions at the sphalerons.
    The model is stated to fail for $R>0.2$ fm.
  - Van Baal and van den Heuvel, Nucl. Phys. B417 (1994) 215.
  - Van Baal and Hari Dass, Nucl. Phys. B385 (1992) 185.
- **$T^3$.** Lüscher, Nucl. Phys. B219 (1983) 233; Lüscher and Münster, Nucl. Phys. B232 (1984) 445; Koller and
  van Baal, Nucl. Phys. B302 (1988) 1.
- **Flat classes and the round instanton.**
  - The three flat classes are $\theta$, $\alpha$ and $\beta$, with $CS=(0,1/120,49/120)$ for the orientation
    $\partial(-E_8)$.
  - On the round cylinder there is an instanton from $\alpha$ to $\theta$ of energy $1/120$.
  - Sources: Fintushel and Stern, Proc. LMS 61 (1990) 109; Daemi, Lidman and Miller Eismeier,
    [arXiv:2410.21248](https://arxiv.org/abs/2410.21248); Daemi, [arXiv:1810.08176](https://arxiv.org/abs/1810.08176).
- **Casimir energies.** Dowker, Class. Quantum Grav. 21 (2004) 4247; Ju,
  [arXiv:2311.18223](https://arxiv.org/abs/2311.18223) ($\mathcal N=4$, sector-degenerate). Shatto, SSRN 6968698,
  was checked against the full PDF (gap theorem and round multiplicities).
- **Priority.** No small-volume effective Hamiltonian on any $S^3/\Gamma$ was found.

## Conventions (fixed now)

- **Units.** $R=1$; energies in units of $1/R$. *Paper units* follow the holonomy paper. *BVQ units* halve them.
- **Orientation.** $\partial(-E_8)$.
- **Gauge.** Background Feynman gauge, with ghosts.
- **Scheme.** $\zeta$-function at $\mu=1/R$. The coupling is $g^2(\mu)$.
- **Invariant coordinates.** Colour rotations act by $M\mapsto MQ^{T}$. Write $s_1\ge s_2\ge|s_3|$ for the signed
  singular values of $M$, with $\operatorname{sign}s_3=\operatorname{sign}\det M$. They are invariant under colour
  rotations. Define
  $$d_\theta(M)=|s|,\qquad d_\alpha(M)=\min_{Q\in SO(3)}\|M-Q\|=|s-(1,1,1)|.$$
  These are gauge-invariant distances to the two wells. Their separation is $d_\theta+d_\alpha\ge\sqrt3$.

## Stage 0: the gate (layer A, and the reduction's own justification)

Nothing in Stages 1 and 2 runs until Stage 0 is complete. Each item is proved, certified or marked failed.

- **P0.1 (descent).** The nine constant left-invariant modes descend to the trivial bundle on
  $2I\backslash S^3_t$. $M=0$ is $\theta$, $M\in SO(3)$ is $\alpha$, and $\beta$ is not in the family.
  - *Numerical consistency at $t=1$, 6 Dec:* the potential vanishes at both wells, and the Hessian frequencies equal
    the holonomy paper's, halved.
  - This consistency check is not a proof.
- **P0.2 (factor 120).** At tree level, the reduced Hamiltonian on the quotient equals the BVQ / *Six Shapes*
  Hamiltonian with $g^2\to120\,g^2$.
- **P0.3 (no hidden identifications).** On the quotient, two members of the family are gauge-equivalent only by a
  constant colour rotation. If this fails, an amendment adds the boundary conditions before Stage 2.
- **P0.4 (action, by layer).**
  - **(a) Full theory, every $t$.** For any finite-action path from $\theta$ to $\alpha$ on $\mathbb R\times M_t$,
    $S\ge 8\pi^2/(120\,g^2)$. Equality holds only for an ASD solution in that metric. This is the topological bound,
    valid for any metric.
  - **(b) $t=1$.** The symmetric round instanton lies in the family and attains (a). Quoted from the round-cylinder
    results; the descent of the symmetric solution is to be proved.
  - **(c) $t\ne1$.** It is **not assumed** that the round one-parameter path, or any path in the family, is ASD.
    *Resolved in Stage 0: for every $t>0$ an ASD instanton from $\alpha$ to $\theta$ lies in the plane
    $\operatorname{diag}(a,b,b)$ of the family. It is not the round path.*
    - The Berger Hodge star weights the curvature components differently.
    - Whether the bound is attained inside the family is an open question, reported either way.
  - **(d) Reduced model, every $t$.** With $V=\tfrac12|\nabla W|^2$ (*Six Shapes*), every reduced Euclidean path
    between the wells has action at least $|W(\alpha)-W(\theta)|$. Equality holds on a gradient line of $W$.
    - **Quantitative test (registered):** the minimal reduced action, computed by path minimisation, equals
      $|\Delta W|$ to $10^{-8}$ relative for every $t$ on the grid.
    - At $t=1$ it equals $8\pi^2/(120\,g^2)$ in the same normalisation.
    - A mismatch at $t=1$ means the reduced model's normalisation is wrong.
- **P0.5 (separation along the path, not at the endpoints).**
  - Along the minimal reduced path of P0.4(d), at every $t$ on the grid, certify three quantities:
    - a lower bound on the lowest tower frequency, over all Poincaré sectors with the nine modes excluded;
    - an upper bound on the largest $|$frequency$|$ of the nine-mode Hessian;
    - the minimum, along the path, of their ratio $\rho(t)$.
  - The endpoint ratios are not evidence for the path: 6 at $\theta$ and 2.5 at $\alpha$, at $t=1$.
  - **Gate:** $\rho(t)>1$ with a certified margin. Values of $t$ where it fails are dropped from Stage 2.
- **P0.6 (simple zeros).** Certify that $\partial_t\mathcal E_\alpha\ne0$ on each of the two brackets, by interval
  enclosure of the derivative. A failed bracket is reported, and R2 is not run there.
- **P0.7 (matching, layer C, stated now).**
  - The $-173/90$ and $b_0=22/3$ controls (Stage 1) check the code. They are **not** finite matching, and they are
    not an error bound for the reduction.
  - The reduction's error is the difference between the nine-mode Hamiltonian's levels and the full theory's.
  - It is unbounded in this registration. Any claim beyond layer B needs either a finite matching computation, the
    order-$g^2$ well energies of the full theory at two loops compared with the effective Hamiltonian's, or a proved
    bound.
  - That is a separate registration.

## Stage 1: the tower's effective potential (layer B input)

$V_1(M)$ is half the $\zeta$-regularised sum of tower frequencies, minus the ghosts. It runs over the Poincaré
sectors $j\in\{0,12,20,24,30,32,36,\dots\}$ with multiplicities $m_0(j)$, and excludes the nine modes.

- **Built with** the hash-checked builder.
- **Evaluated on** the invariant coordinates.
- **Grid:** $t\in\{0.40,0.4822,0.60,1,1.5,2,2.1117,2.5,3\}$, minus any $t$ excluded by P0.5.
- **Tails.** Certified at the flat points. Elsewhere they use the local heat coefficients with a stated truncation
  error, and are labelled **computed, not certified**.

**Code controls (must pass; not matching).**

- **C1.** $V_1(\alpha)-V_1(\theta)=-173/90$ in paper units at $t=1$, to $10^{-9}$. It equals
  $\mathcal E_\alpha(t)-(\sqrt{t+8}-\sqrt t)$ at the thirteen replay values of $t$.
- **C2.** The $\log\mu$ coefficient of $V_1$ equals $b_0=22/3$ times the classical potential, to $10^{-6}$ relative.
- **C3 (reported).** The same code on $S^3$, compared with van den Heuvel's valley potential after scheme conversion.

**Stage 1 specification, fixed at freeze.**

- **Definition.** In background Feynman gauge,
  $V_1(M)=\tfrac12\sum_{j\ge12}m_0(j)\big[\operatorname{tr}\sqrt{(H+GG^*)_j}-\operatorname{tr}\sqrt{(G^*G)_j}\big]$,
  $\zeta$-regularised at $\mu=1/R$. It is reported relative to $V_1(\theta)$.
  - $(H+GG^*)_j$ is the vector operator in sector $j$. $(G^*G)_j$ is the ghost operator. The temporal component
    cancels one ghost.
  - The $j=0$ sector is excluded on both sides. Its one-forms are the nine modes. Its scalars are the constant gauge
    transformations, which Gauss's law handles in Stage 2.
- **Regularisation.**
  - Split the Mellin integral at $T$. Above $T$, use the computed spectra.
  - Below $T$, use the identity term of the heat trace, $\tfrac{1}{120}$ of the cover's. Its relative coefficients
    are $\Delta A_1=0$, $\Delta A_2\propto\int|F|^2$ from Gilkey's $a_2$, and $c_3$ fitted from the spectra on a
    window above $T$.
  - Subtract the $j=0$ modes' Taylor series exactly.
  - Nonidentity deck terms below $T$ are dropped. Their size is reported.
- **$T$, the spectral cutoff in $j$, and the fit window** are chosen by convergence checks, which are reported. The
  quoted uncertainty is the larger of the convergence spread and $|c_3|$'s fit error times $T$.
- **First evaluation set.** The instanton plane $\operatorname{diag}(a,b,b)\cap\mathcal R_t$ at every grid $t$. The
  off-plane directions needed for Stage 2 come next, by the same code.
- **C2** is checked two ways:
  - Gilkey's $\Delta A_2$ against $-b_0/(8\pi^2)$ times the classical energy, the registered test;
  - $\Delta A_2$ against a fit of the spectral heat trace, reported.
- **C3** is a gate only if van den Heuvel's valley coefficients can be read off unambiguously. Otherwise it is
  reported as not done.

## Stage 1½: the frozen slope (layer B, computed before Stage 2)

1. Define the **unmixed well energies** $E_\theta(t,g)$ and $E_\alpha(t,g)$. Each is the Rayleigh–Schrödinger series
   of $H$ (below) around its own well, to order $g^2$. Tunnelling is excluded by construction.
2. Compute the order-$g^2$ coefficient of $\Delta E=E_\alpha-E_\theta$ analytically. It comes from the cubic and
   quartic terms of the nine-mode potential and from the curvature of $V_1$ at the wells. This is independent of
   the Stage 2 solver.
3. At each simple zero $t_0$ from P0.6, the unmixed crossing moves as
   $t_c(g)=t_0+s\,g^2+O(g^4)$, with $s=-\Delta E^{(2)}(t_0)/\partial_t\mathcal E_\alpha(t_0)$ in matching units.
4. **Freeze $s$ for both zeros, by commit, before any Stage 2 spectrum is computed.** No direction is predicted
   before that.

## Stage 2: the spectrum of the effective Hamiltonian (layer B)

$$H=-\frac{G}{2}\Delta_M+\frac{V(M)}{G}+V_1(M),\qquad G=120\,g^2,$$

- $H$ acts on colour-singlet wavefunctions on the family.
- It is solved by Rayleigh–Ritz with Temple lower bounds, so every level is an enclosure.
- **Couplings:** $g^2\in\{0.01,0.02,0.05,0.1,0.2,0.5\}$ on the surviving $t$-grid.
- **Recorded at each point:**
  - the lowest five levels;
  - the minimum gap between the lowest two;
  - the ground-state probabilities $P_\theta=P(d_\theta<0.4\sqrt3)$ and $P_\alpha=P(d_\alpha<0.4\sqrt3)$;
  - the remainder $1-P_\theta-P_\alpha$.

## Predictions

- **R1 (weak-coupling limit, retrodiction).** As $g\to0$, $E_\alpha-E_\theta\to\mathcal E_\alpha(t)/2$ in BVQ units.
- **R2 (the unmixed crossing).**
  - Near each $t_0$ the actual spectrum has a crossing, or an avoided crossing where tunnelling mixes the wells.
  - Its location, taken as the minimum of the lowest gap, agrees with the frozen $t_c(g)$ to $O(g^4)$.
  - **Gate:** agreement to 5% of $|s|g^2$ at $g^2\le0.02$.
  - The size of the avoided-crossing gap is reported, not predicted.
- **R3 (action, quantitative; crossover, exploratory).**
  - The quantitative test is P0.4(d).
  - The coupling where tunnelling becomes important is **exploratory**: reported, with no registered window. It
    depends on the tunnelling prefactor and on the well-energy difference, not only on the action.
  - A smaller action does not by itself make one loop reliable. That question belongs to P0.7.
- **R4 (localisation in the two-well model).**
  - The ground state is **$\alpha$-localised** at a point if $P_\alpha\ge0.9$. It is **$\theta$-localised** if
    $P_\theta\ge0.9$. Otherwise it is **delocalised**.
  - Prediction: there is an open set of $(t,g^2)$, with $t$ outside the two zeros, where the ground state of $H$ is
    $\alpha$-localised.
  - This is a statement about $H$. It is not about the sector of the full theory's vacuum.
- **R5 ($\beta$): not tested.**
  - The nine-mode model does not contain the $\beta$ well.
  - Excluding $\beta$ needs a separately matched lower bound on the energy near $\beta$. That is layer C and a separate
    registration.
  - Until then, every result here is a **two-well** result.

**Validity cut, fixed at freeze.**
- A point counts only if two things hold:
  - its $t$ has certified separation $\rho>1.3$ (P0.5);
  - its ground state puts less than $10^{-3}$ of its weight outside the region where that bound is certified.
- At freeze, every grid value of $t$ is certified on the instanton region $\mathcal R_t$ of the plane
  $\operatorname{diag}(a,b,b)$. The thinnest is $t=3$, with $\rho\ge1.310$.
- Certifying the same bound off that plane, wherever Stage 2 wavefunctions have weight, is a prerequisite for Stage 2.
  It will be registered as an amendment before Stage 2 runs.

**What would count against me.**

- **Code:** C1 or C2 fails.
- **Reduction model:** P0.3 fails before amendment, or P0.4(d) fails at $t=1$.
- **Separation:** P0.5 fails on most of the grid. The reduction then does not stand.
- **Perturbation theory or the solver:** R2 fails.
- **The idea:** R4 fails, meaning no $\alpha$-localised ground state inside the validity cut.
- **Not claimed:** the full theory's vacuum sector, $\beta$, $\theta$-angle dependence, and large volume.

Results will go in a separate note.

---

## Amendment 1: the coupling grid (DRAFT, 7 December 2026; not adopted)

**Status.** Proposed, not binding. It takes effect only when I adopt it by a commit that changes this line, before
any Stage 1½ slope is frozen or any Stage 2 spectrum is computed.

### Why

Stage 1 showed that no point of the registered grid $g^2\in\{0.01,\dots,0.5\}$ can pass the frozen validity cut. The
cut requires less than $10^{-3}$ of the ground state's weight outside the region where separation is certified. The
two inputs below, both computed and not certified, turn that into numbers.

**Widths** (`research/poincare-small-volume-20261206/amend1_widths.py`, `amend1_widths.json`).
- **The model.** The nine-mode Hamiltonian is $H=-\tfrac G2\Delta_K+V/G$ (BVQ units), with
  $V=\tfrac18\nabla c^TK^{-1}\nabla c$ and $G=120g^2$.
- **Frequency checks.** It reproduces the frequencies $\sqrt t$ ($\times3$) and $1/\sqrt t$ ($\times6$) at $\theta$,
  and the six band frequencies halved at $\alpha$.
- **At $\theta$.** The harmonic ground state is isotropic in Frobenius coordinates, with variance $G/2$, at every
  $t$. So 99.9% of it lies within $3.72\sqrt G$.
- **At $\alpha$.** It is narrower: $2.70\sqrt G$ to $2.94\sqrt G$.
- **The binding constraint** is therefore $\theta$, independent of $t$:

| certified radius $r$ around each well | 0.10 | 0.25 | 0.50 | 1.00 |
|---|---|---|---|---|
| largest $g^2$ with $<10^{-3}$ of the weight outside | $6.0\times10^{-6}$ | $3.8\times10^{-5}$ | $1.5\times10^{-4}$ | $6.0\times10^{-4}$ |
| tunnelling action $8\pi^2/(120g^2)$ at that $g^2$ | $1.1\times10^{5}$ | $1.7\times10^{4}$ | $4.4\times10^{3}$ | $1.1\times10^{3}$ |

**Far from the valley** (`amend1_farfield.py`, `amend1_farfield.json`; sectors 12, 20 and 24, floating point).
- Separation fails well outside the instanton region. At $t\in\{0.4822,1,3\}$, $\rho<1$ at $|M|_F\approx2$–$4$ in
  several directions, for example $-2\cdot\mathbb 1$, $\operatorname{diag}(3,0,0)$, and a random direction of norm 4.
- At $M=4\cdot\mathbb 1$ a tower mode is unstable: $H+GG^*$ has a negative eigenvalue in sector 12.
- So the nine-mode reduction cannot hold beyond $|M|_F\approx2$, whatever certificate is used.

### What follows, before any choice

Inside any region where the reduction can hold, the cut forces $G\lesssim(r/3.72)^2$ with $r\lesssim1.5$. That means
$G\lesssim0.16$ and a tunnelling action of at least about 500. **Under the validity cut, Stage 2 is two independent
perturbative wells.** Tunnelling between $\theta$ and $\alpha$ is suppressed by at least about $e^{-500}$ everywhere
except an exponentially narrow neighbourhood of the crossings. It cannot be observed in a controlled nine-mode
calculation on this quotient. Observing it needs the wavefunction to reach $|M|\sim5$ or more, where this reduction
fails and the tower itself destabilises.

This is the same factor 120 seen from the other side. It makes the tunnelling action small in units of the
four-dimensional coupling. It also makes the nine modes so floppy that keeping them inside the region of validity
requires a coupling at which that small action is still huge.

### Proposed changes

- **A1.1 Coupling grid.** Replace $\{0.01,0.02,0.05,0.1,0.2,0.5\}$ by $g^2\in\{1,2,5,10\}\times10^{-5}$ at every grid
  $t$. All four are below the $r=0.5$ limit $1.5\times10^{-4}$.
- **A1.2 Certified region.** Certify $\rho>1.3$ on the Frobenius balls of radius $0.5$ around $\theta$ and around the
  $\alpha$ orbit, closed under colour rotations and the Berger circle, in all nine directions. Use bounds that are
  second order in the transverse displacement. The first-order tube bounds certify only 0.01–0.25.
  - The instanton tube is **not** required for validity at these couplings, since the weight there is
    $O(e^{-S})$.
  - **Fallback:** if only $r_c<0.5$ certifies at some $t$, that $t$ keeps only the grid points with
    $g^2\le r_c^2/1660$. The rest are reported as outside validity, not run.
- **A1.3 Validity test.** Use the actual Stage 2 ground state, not the harmonic estimate. Report its weight outside
  each certified ball, and apply the frozen $10^{-3}$ cut to that.
- **A1.4 Predictions under the new grid.**
  - **R1** is unchanged and becomes the central test: the weak-coupling limit of each well.
  - **R2.** The unmixed crossing and its frozen slope $s$ are unchanged. The gate is moved from "$g^2\le0.02$" to the
    new grid. The avoided-crossing gap is reported as below numerical resolution, not measured.
  - **R3**, the crossover, is replaced by the structural statement above: no controlled crossover exists in this
    reduction. This is reported as R3's result, not left blank.
  - **R4** is reported. At these couplings it is essentially implied by R1 plus the $O(g^2)$ shift, so it is no
    longer an independent test, and I say so.
  - **R5** is unchanged.
- **A1.5 Stage 2 method.** Because the wells decouple, compute each well's low levels separately:
  - Rayleigh–Schrödinger perturbation theory to $O(g^4)$, checked by Rayleigh–Ritz with Temple bounds in a harmonic
    basis;
  - the colour-singlet condition imposed at each well.

### What this gives up, and the alternative

Adopting A1 turns the registered question, "is the vacuum in the non-trivial sector?", into a sharper but narrower
one. At small volume, does the one-loop ordering survive the first quantum correction in each well, and where exactly
do the crossings move? The tunnelling physics I set out to test is ruled out inside this reduction, by the reduction's
own validity limit, not by a choice.

The alternative is a different study: enlarge the slow subspace to include the sector-12 modes that soften and go
unstable at large $|M|$, and register it separately. That is where both the tunnelling and the tower instability live.

### Decisions needed

1. Adopt A1.1–A1.5 as written, or with a different radius or grid.
2. Whether to register the enlarged-subspace study (the nine modes plus sector 12) as a separate programme.
