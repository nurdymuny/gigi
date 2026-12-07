# Small-volume Yang–Mills on the Berger–Poincaré sphere: registration

Bee Rosa Davis · 6 December 2026 · **Draft registration.** It becomes binding when I commit it unchanged
before Stage 1 runs. Follows [*Flat Holonomy and the Six-Mode Band on the Berger–Poincaré
Sphere*](../papers/berger-poincare/paper.tex) (the *holonomy paper*).

## The question

The holonomy paper shows that the one-loop energy of the inclusion sector $\alpha$ crosses the trivial sector
$\theta$ twice on the Berger family. The crossings are near $t=0.4822$ and $t=2.1117$. Throughout, its six
homogeneous modes stay strictly isolated. It also shows that the six modes alone cannot decide the order: their
relative half-sum $\sqrt{t+8}-\sqrt t$ is positive for every $t$. That is a Gaussian statement about two separate
wells.

I want the quantum statement. At small volume, what is the low-lying spectrum of SU(2) Yang–Mills on
$2I\backslash S^3_t$, with both wells, the barrier between them and the tunnelling through it in one Hamiltonian?
And in which sector does the ground state live?

The template is the small-volume programme: Lüscher on $T^3$, and van Baal and van den Heuvel on $S^3$. They reduce
to the lowest modes, integrate out the rest at one loop, and solve the quantum mechanics with certified bounds. On
the Poincaré sphere that programme becomes cleaner, and the reason is structural (Stage 0).

## What is known (checked 6 December 2026)

- **$S^3$, the template.**
  - B. van den Heuvel, *Glueballs on the three-sphere*, Nucl. Phys. B488 (1997) 282–334,
    [hep-lat/9608101](https://arxiv.org/abs/hep-lat/9608101).
    - Uses the 18 lowest modes ("c" and "d"), with the tunnelling plane through the sphaleron.
    - The one-loop effective action comes from the non-zero tower in dimensional regularisation, with the
      potential expanded around the valley.
    - The spectrum is solved by Rayleigh–Ritz with Temple lower bounds.
    - $\theta$ is imposed by boundary conditions at the sphalerons.
    - The model is stated to fail for $R>0.2$ fm.
  - Earlier: van Baal and van den Heuvel, Nucl. Phys. B417 (1994) 215,
    [hep-lat/9310005](https://arxiv.org/abs/hep-lat/9310005); van Baal and Hari Dass, Nucl. Phys. B385 (1992) 185.
- **$T^3$.** Lüscher, Nucl. Phys. B219 (1983) 233; Lüscher and Münster, Nucl. Phys. B232 (1984) 445; Koller and
  van Baal, Nucl. Phys. B302 (1988) 1.
- **The flat sectors.**
  - $\pi_1=2I$ is perfect. So the flat SU(2) connections are exactly $\theta$, $\alpha$ and $\beta$ (Fintushel and
    Stern, Proc. LMS 61 (1990) 109; Boden, Herald, Kirk and Klassen, Geom. Topol. 5 (2001), Ex. 5.11).
  - With the orientation $\partial(-E_8)$: $CS(\alpha)=1/120$ and $CS(\beta)=49/120$ (Daemi, Lidman and Miller
    Eismeier, [arXiv:2410.21248](https://arxiv.org/abs/2410.21248), Ex. 3.7).
  - There is an ASD flow line from $\alpha$ to $\theta$ of energy $1/120$ (Daemi,
    [arXiv:1810.08176](https://arxiv.org/abs/1810.08176), Ex. 3.21).
- **Casimir energies on $S^3/\Gamma$.**
  - Dowker, Class. Quantum Grav. 21 (2004) 4247: free scalar and Maxwell fields, round metric.
  - Ju, [arXiv:2311.18223](https://arxiv.org/abs/2311.18223): per-flat-sector energies in $\mathcal N=4$ SYM,
    which supersymmetry makes degenerate.
- **Priority.** No small-volume effective Hamiltonian on any $S^3/\Gamma$ was found. Neither were non-supersymmetric
  per-sector one-loop energies on a squashed quotient. The searches are listed in the session record.
- **Unverified:** Shatto, SSRN 6968698, which the holonomy paper cites. It must be checked before either document is
  public.

## Conventions (fixed now)

- **Units.** $R=1$; energies in units of $1/R$. *Paper units* follow the holonomy paper: curl frequencies $|\lambda|$,
  each real mode contributing $|\lambda|/2$. *BVQ units* halve them.
- **Orientation.** $\partial(-E_8)$, so $CS(\theta,\alpha,\beta)=(0,1/120,49/120)$.
- **Gauge.** Background Feynman gauge ($\alpha=1$ in *What the Gauge Cannot Reach*), with the ghost determinant.
- **Scheme.** $\zeta$-function, at scale $\mu=1/R$. The coupling is $g^2(\mu)$. Conversion to
  $\Lambda_{\overline{\rm MS}}$ is deferred to the report.

## Stage 0: statements to prove before any numerics

- **P0.1 (descent).** Constant left-invariant connections $A=M_{ia}\,\theta^i\otimes\tau_a$ (nine real coordinates)
  descend to $2I\backslash S^3_t$ on the trivial bundle.
  - $M=0$ is $\theta$. $M\in SO(3)$ (the image of $x^{-1}dx$, up to colour rotation) is $\alpha$.
  - $\beta$ is not in the family.
  - *Checked numerically 6 Dec at $t=1$.* The BVQ potential vanishes at $M=0$ and $M=\mathbb 1$, with the
    sphaleron value $3/32$ at $M=\tfrac12\mathbb 1$.
  - Its Hessian frequencies (BVQ units) are $1^{\times9}$ at $M=0$, and $0^{\times3},1,2^{\times5}$ at
    $M=\mathbb 1$. These are the holonomy paper's homogeneous frequencies halved.
- **P0.2 (factor 120).** At tree level, the reduced Hamiltonian on the quotient is the BVQ / *Six Shapes*
  Hamiltonian with $g^2\to120\,g^2$. Kinetic and potential terms both carry the volume.
- **P0.3 (no hidden identifications).** Two members of the family are gauge-equivalent on the quotient only by a
  constant colour rotation. The colour rotation acts by $M\mapsto MQ^{T}$.
  - **Gate.** If this fails, the extra identifications and their boundary conditions go into an amendment before
    Stage 2.
- **P0.4 (the valley is the flow line).** The CS change along $\lambda\mapsto\lambda\,x^{-1}dx$, $\lambda\in[0,1]$,
  is $1/120$. That matches Daemi's flow line. The symmetric instanton on $\mathbb R\times S^3$ descends inside the
  family.
- **P0.5 (adiabatic gap).** The gap ratio is the lowest tower frequency divided by the largest $|$homogeneous Hessian
  frequency$|$.
  - At $t=1$ it is $6$ at $\theta$ (12 against 2), versus none on $S^3$, where the "d" modes are degenerate with
    the "c" modes.
  - It is $2.5$ at $\alpha$ (10 against 4).
  - It is to be computed along the valley.

## Stage 1: the tower's effective potential

$V_1(M)$ is half the $\zeta$-regularised sum of tower frequencies in background Feynman gauge, minus the ghosts. It
runs over the Poincaré sectors $j\in\{0,12,20,24,30,32,36,\dots\}$ with multiplicities $m_0(j)$, and excludes the nine
homogeneous modes.

- **Built with** the hash-checked sector builder from the floor papers.
- **Evaluated on** the invariant family of $M$, up to the residual symmetry: singular values with the sign of
  $\det M$ at $t=1$, and the corresponding reduced set on the Berger family.
- **Grid:** $t\in\{0.40,0.4822,0.60,1,1.5,2,2.1117,2.5,3\}$.
- **Tails.**
  - At flat points the tail is certified, as in the holonomy paper.
  - Elsewhere the tail uses the local heat coefficients with a stated truncation error. That part is
    **computed, not certified**.

**Controls (must pass).**

- **C1 (wells).** $V_1(\alpha)-V_1(\theta)=7/90-2=-173/90$ in paper units at $t=1$, to $10^{-9}$. At the thirteen
  replay values of $t$, it equals $\mathcal E_\alpha(t)-(\sqrt{t+8}-\sqrt t)$.
- **C2 (running).** The $\log\mu$ coefficient of $V_1$ equals $b_0=22/3$ times the classical potential, in the
  standard normalisation, to $10^{-6}$ relative. That is the one-loop $\beta$ function.
- **C3 (upstairs).** The same code on $S^3$ (all sectors, left multiplicity $j+1$) gives the valley potential.
  Compared with van den Heuvel §3.3 after scheme conversion, this is *reported*. It is a gate only if his
  coefficients can be read off unambiguously.

## Stage 2: the quantum spectrum

The Hamiltonian is

$$H=-\frac{G}{2}\Delta_M+\frac{V(M)}{G}+V_1(M),\qquad G=120\,g^2.$$

- $H$ acts on $SO(3)$-singlet wavefunctions on the family. Its spectrum is computed by Rayleigh–Ritz with Temple
  lower bounds, so every reported level is an enclosure.
- **Couplings:** $g^2\in\{0.01,0.02,0.05,0.1,0.2,0.5\}$ on the Stage 1 $t$-grid.
- **Recorded at each point:**
  - the lowest five levels;
  - the ground state's weight on each side of the sphaleron surface;
  - the $\theta$–$\alpha$ splitting.
- **$\beta$** is not in $H$. It enters as the perturbative level $187/(90R)+O(g^2)$ above $\theta$, in paper units.

## Predictions

- **R1 (weak-coupling limit, retrodiction).** As $g\to0$, the lowest state localised in each well differs by
  $\mathcal E_\alpha(t)/2$ in BVQ units, to $O(g^2)$. Failure means the model or the code is wrong, not the physics.
- **R2 (the crossings move).**
  - The level crossing $t_c(g)$ between the two wells tends to $0.4822$ and $2.1117$ as $g\to0$.
  - Its shift is linear in $g^2$, with the coefficient from second-order anharmonic perturbation theory in the
    nine-mode potential.
  - That coefficient is to be derived in Stage 0 and frozen before Stage 2.
  - **Gate:** Rayleigh–Ritz agrees with the perturbative slope to 5% at $g^2\le0.02$.
  - I do not predict the direction.
- **R3 (tunnelling at weak coupling).**
  - The tunnelling action is $8\pi^2/(120\,g^2)$, against $8\pi^2/g^2$ on $S^3$.
  - The coupling at which the ground state carries 10% weight in the minority well is within a factor of 3 of
    $1/120$ of the corresponding $S^3$ coupling.
  - Equivalently, the non-perturbative valley physics sits at weak coupling, inside the one-loop regime.
- **R4 (the headline).**
  - There is an open region of $(t,g^2)$ with $t<0.48$ or $t>2.11$ where the ground state lives mainly (more than
    50%) in the $\alpha$ well.
  - That would mean the quantum vacuum of small-volume Yang–Mills on the squashed Poincaré sphere sits in the
    non-trivial flat sector.
- **R5 ($\beta$ stays above).** At every valid point, $\beta$'s perturbative level lies above the ground state.

**Validity cut, fixed now.** A point counts only if its ground-state wavefunction stays where P0.5's gap ratio is at
least 2. That means its weight beyond that region is under $10^{-3}$. Otherwise the point is reported and excluded.

**What would count against me.**

- **Code:** a C1 or C2 failure.
- **Model:** a P0.3 failure, before amendment.
- **Perturbation theory or the solver:** an R2 failure.
- **The idea:** an R4 failure, where the ground state never leaves the $\theta$ well inside the validity cut. That
  would mean the anharmonicity of the nine low modes, or tunnelling, always overrides the tower's preference.
- **Not my scope.** It is not $\theta$-angle dependence, which needs paths leaving the family. It is not large volume.
  It is not a lattice comparison.

Results will go in a separate note.
