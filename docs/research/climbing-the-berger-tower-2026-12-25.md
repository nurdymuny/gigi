# Climbing the Berger Tower

**The finite static anisotropy left by Theorem B.6, and the independent checks of 25 December 2026**

Bee Rosa Davis · Davis Geometric · working mathematics · 25 December 2026

Every claim carries its kind: **PROVED** (with a proof in the cited manuscript), **COMPUTED** (checked by an independent
computation whose script is in [`scripts/`](../../scripts/) under the prefix `lowest_note_` and whose output is in
[`research/berger-tower-20261225/`](../../research/berger-tower-20261225/README.md)), **CONJECTURE** or **OPEN**.

## Where this sits

From today the work goes into *The Lowest Note* itself, not into a new series of papers. The 25 December revision of the
manuscript proves, in Theorem B.6, that the divergent parts of the two normalized static curvatures of the fast
zero-point energy cancel, including the motion of the gauge slice. It leaves one number unevaluated. This note records
that number, how it was computed, and the other independent checks made on the revision today. It continues
[What the Square Root Keeps](what-the-square-root-keeps-2026-12-25.md).

## 1. The number

Write $U_i=e_i\otimes T_0$ for a homogeneous background along the axial ($i=1$) or a transverse ($i=2$) frame direction,
with a unit colour $T_0$, and take the proper-time fast zero-point energy

$$E_\sigma(M)=-\frac1{4\sqrt\pi}\int_\sigma^\infty r^{-3/2}\,\mathrm{tr}_{\rm fast}\,e^{-rK(M)}\,dr,\qquad \mathcal H_i(\sigma)=\partial_\varepsilon^2E_\sigma(\varepsilon U_i)\big|_{\varepsilon=0},$$

in Yang–Mills frequency units on the Berger sphere of radius one, with $k_i=c_i^2$. Theorem B.6 says

$$\frac{\mathcal H_i(\sigma)}{k_i}=\frac{(22/3)\,\mathrm{Vol}}{16\pi^2}\log\sigma+h_i^{\rm fin}+O_t(\sqrt\sigma)\qquad(\sigma\downarrow0).$$

**COMPUTED.** At $t=3$,

$$h_1^{\rm fin}-h_2^{\rm fin}=-0.93265,$$

with fits of different orders agreeing to $2\times10^{-5}$. Separately, in this prescription, $h_1^{\rm fin}=1.8941$ and
$h_2^{\rm fin}=2.8268$. Only their difference is free of the choice of common coupling.

The fast vacuum stiffens the transverse magnetic direction more than the axial one, so $a<b$ in the residual weights
$A=1+ag^2$, $B=1+bg^2$. Since $\gamma=8g^2$, $a-b=8(h_1^{\rm fin}-h_2^{\rm fin})$, and the explicit reweighting
coefficient of the ruler relation (Proposition C.2 of the revision) is

$$\frac{4(a-b)}t=\frac{32}t\big(h_1^{\rm fin}-h_2^{\rm fin}\big)=-9.948\qquad(t=3).$$

It favours the neutral state, like every other term computed so far.

**The scan over the stretch. COMPUTED.** I ran the same computation at seventeen stretches and extrapolated each one
the same way, without reference to any analytic prediction.

| $t$ | $h_1^{\rm fin}-h_2^{\rm fin}$ | $4(a-b)/t$ |
| ---: | ---: | ---: |
| $1$ | $0$ | $0$ |
| $1.02$ | $-0.009218$ | $-0.2892$ |
| $1.05$ | $-0.023156$ | $-0.7057$ |
| $1.1$ | $-0.046619$ | $-1.3562$ |
| $1.2$ | $-0.094110$ | $-2.5096$ |
| $1.5$ | $-0.237482$ | $-5.0663$ |
| $2$ | $-0.472004$ | $-7.5521$ |
| $2.5$ | $-0.702075$ | $-8.9866$ |
| $3$ | $-0.932657$ | $-9.9483$ |
| $4$ | $-1.409662$ | $-11.2773$ |
| $4.25$ | $-1.533778$ | $-11.5485$ |
| $4.4$ | $-1.609328$ | $-11.7042$ |
| $4.5$ | $-1.660158$ | $-11.8056$ |
| $4.6$ | $-1.711367$ | $-11.9052$ |
| $4.75$ | $-1.788899$ | $-12.0515$ |
| $6$ | $-2.469916$ | $-13.1729$ |
| $10$ | $-5.072857$ | $-16.2331$ |

The extrapolation spread grows from $10^{-7}$ near the round sphere to $7\times10^{-5}$ at $t=6$ and $3\times10^{-4}$ at
$t=10$.
- **The sign.** The difference is negative at every sampled $t>1$.
- **The onset.** It leaves zero linearly at the round sphere: $h_1^{\rm fin}-h_2^{\rm fin}=-0.462\thinspace(t-1)+O((t-1)^2)$.
  The ratio to $t-1$ runs from $-0.4609$ at $t=1.02$ to $-0.4706$ at $t=1.2$.
- **The exchange at $t=9/2$.** Nothing happens there. The six values on $4\le t\le4.75$ lie on one cubic to
  $5\times10^{-7}$, two orders below the extrapolation spread. Adding a corner term $\kappa\lvert t-9/2\rvert$ to that
  cubic gives a slope jump $2\kappa=-2\times10^{-5}$, consistent with zero. For scale, the free neutral isolation distance
  jumps in slope by $-\sqrt2/27-\sqrt2/135=-0.063$ there. The lowest frequency has a corner; the integrated static
  difference does not.

## 2. How it was computed

- **The blocks.** I built every fast block $j=2l\ge1$ from the curl and the gradient of the Berger sphere, in the colour
  sector of charge $+1$ under $\mathrm{ad}\,T_0$. The charge $-1$ sector is its conjugate and the neutral one is inert, so
  each block counts twice its $2l+1$ left copies. Three checks fix every convention:
  - the curl of a gradient vanishes;
  - $\Gamma^\dagger\Gamma$ has the Berger scalar spectrum $4[l(l+1)-(1-1/t)r^2]$;
  - gauge covariance $H(M)\Gamma(M)=[k_i\varepsilon U_i,\cdot\,]$ holds to machine precision at the finite background
    $\varepsilon=0.37$, in both directions. That identity pins every sign in the Hessian.
- **Three layers, each checked against the last.**
  - Brute force: the eigenvalues of $P(M)H(M)P(M)$ on the moving slice $\ker\Gamma(M)^\dagger$, differentiated by central
    differences.
  - The Daleckii–Krein formula with $K'$ from equation (3) and $K''$ from equation (7) of *Does the Matching Survive?* It
    agrees with the brute force to about $10^{-8}$, with and without the regulator, so equation (7), including the slice
    motion, is independently confirmed.
  - The same formula sector by sector. A sector $m$ (form helicity plus axial weight) has at most three states, the axial
    direction keeps $m$, and the transverse direction couples only neighbouring sectors. It matches the dense formula to
    ten digits.
- **The sums.** All blocks up to $l=480\max(1,\sqrt{t/3})$, which is $j=960$ at $t=3$, at seven proper-time cutoffs from
  $\sigma=10^{-2}$ down to $1.5625\times10^{-4}$. The largest block term near the cut is below $10^{-18}$.
- **The extrapolation.** The difference is fitted as a series in $\sqrt\sigma$, with three to five terms, on the smallest
  three to seven cutoffs.

| $\sigma$ | $\mathcal H_1/k_1$ | $\mathcal H_2/k_2$ | difference |
| ---: | ---: | ---: | ---: |
| $1.0000\times10^{-2}$ | $-5.33490$ | $-4.44901$ | $-0.88589$ |
| $2.5000\times10^{-3}$ | $-7.55299$ | $-6.65552$ | $-0.89747$ |
| $6.2500\times10^{-4}$ | $-9.78044$ | $-8.86918$ | $-0.91126$ |
| $1.5625\times10^{-4}$ | $-11.99945$ | $-11.07855$ | $-0.92090$ |
| $\to0$ | | | $-0.93265$ |

## 3. What it confirms about Theorem B.6

**COMPUTED.**
- **The logarithm is the predicted one in both directions.** With $\mathrm{Vol}=2\pi^2\sqrt t$, the coefficient
  $(22/3)\mathrm{Vol}/(16\pi^2)$ is $11\sqrt t/12$. The $22/3$ is the $SU(2)$ value of $b_0=11C_A/3$. After
  subtracting $(11\sqrt t/12)\log\sigma$, both normalized curvatures settle to constants, with corrections shrinking like
  $\sqrt\sigma$ (the step-to-step changes approach the ratio $1/\sqrt2$ per halving of $\sigma$).
- **There is no power divergence.** A $1/\sigma$ term would make those changes double at each halving; they shrink.
- **The round sphere is a clean control.** At $t=1$ the difference is exactly zero at every cutoff, and the subtracted
  curvature settles at $1.823$.

## 4. A caution about regulators

Do not check this with a sharp mode cutoff. Each block's unregulated contribution levels off at a constant instead of
decaying, so plain block sums grow like $J^2$. Only the gauge-covariant proper-time regulator of Theorem B.6 gives the
finite limit, and the number is fixed within that class of profiles (by dominated convergence, since the difference of
the integrands is integrable at $r=0$). It is not fixed for mode cutoffs.

## 5. The other checks of 25 December

**The fourth-order neutral shift, equation (5.5). COMPUTED.** Plain fourth-order Rayleigh–Schrödinger perturbation theory
in the nine-oscillator Fock space, independent of the polynomial recursion of the revision, gives $-55.9388260815$ at
$t=3$, which is $-872/(9\sqrt3)$. It matches the closed form at $t=1.5$, $4.5$ and $7$ to $10^{-13}$. The same run gives
exactly zero at fourth order for the vacuum, for Helike's origin state and for the charge-four state: the protection of
[What the Square Root Keeps](what-the-square-root-keeps-2026-12-25.md), checked directly one order beyond $g^2$.

**The ruler's full unflowed calibration. COMPUTED (symbolic).** The leading polynomial $(2g)^4w^2$ alone gives
$r_{\rm slow}=\sqrt t/2$. The actual observable has two more terms that are present without flow: the commutator in the
magnetic field and the filter, which is not the identity on constants over a nonzero homogeneous background. Both
multiply the same polynomial $S_1=\lvert q_1\rvert^2w-(q_1\cdot q_+)^2$, whose mean over the axial row is $w/\omega_1$,
and the filter's transverse terms cancel identically. The result is

$$r_{\rm slow}=-\frac{\sqrt t\thinspace(2t+33)}{2(2t+1)},$$

so at $t=3$ the recalibrated slow coefficient is $-8912/(63\sqrt3)\approx-81.6722$, against
$-800/(9\sqrt3)\approx-51.3200$ for the leading polynomial alone. The slow correction to the ruler changes sign: it now
adds to the neutral state's advantage. The revision has adopted this, and its Proposition C.4 extends it to every flow
time as an amplitude-only change of $-(4A_t/u)\thinspace\mathrm{erfc}(u\sqrt{8s})$. At $s=1/32$ and $t=3$ the change in
$r$ is $-(23\sqrt3/7)\thinspace\mathrm{erfc}(\sqrt3/2)\approx-1.2558$. The flowed axial variance
$\mathrm{erfc}(u\sqrt{8s})/(2u)$ it rests on matches direct quadrature to twelve digits. The filtered product also has a
relative $g^3$ cross term, $-32u\thinspace w\det(q_1,q_2,q_3)/\lambda_1$, so the remainder starts at $g^5$; it does not
touch the coefficient.

**The sourced global minimum. COMPUTED (a sanity check).** The route to Statement 15 (the fold costs only
tunnelling) needs the background to be the unique global minimum, up to colour rotation, on the whole window
$1<s<(t+2)/(t+1)$. A multi-start minimization of the sourced potential, 300 random starts at each of twelve points at
$t=1.5$, $3$ and $6$, ends every time on the background's colour orbit, and nothing else reaches the background value.
The proof is now Proposition 4.1 of the fold and switch revision, below.

## 6. The fold and switch revision

The 61-page revision of 25 December turns Statements 15, 22 and 23 into theorems. I rechecked each by hand and the
computable parts by machine.

- **The whole minimum set (Proposition 4.1). PROVED; COMPUTED.** With $w=\lvert p_2\times p_3\rvert$ and $p_1=x\nu+z$
  split along the oriented normal of rows 2 and 3, completing the square in $x$ gives an exact identity whose last
  factor is at least $(t+2)(s-1)/(ts)$. I verified the $w$-part symbolically, and the full identity on 20,000 random real
  matrices to $2\times10^{-15}$, including collinear rows, a vanishing row and both orientations. The remainder
  $\mathcal E$ is never negative. The minimum $m_s=-\frac{t+2}{2t}s^3(s-1)$ is attained on $D_s\thinspace SO(3)$, the
  origin joins the minimum set exactly at $s=1$, and the potential is nonnegative on the whole sheet $\det p\le0$.
- **The fold costs only tunnelling (Statement 15). PROVED.** Each step holds for fixed $t\ge1$ and $1<s<(t+2)/(t+1)$:
  - the Dirichlet form domain sits inside the natural one;
  - the Agmon distance $d_0$ to the fold is positive;
  - invariant quasimodes of fixed charge push the first $k$ levels to zero;
  - the Agmon tail bound holds uniformly on the whole $k$-dimensional trial span;
  - the cutoff stays on the positive sheet, because any path to the other sheet crosses $\Sigma$.

  The factor two comes from the product of two small factors, and dividing by $h$ costs only the slack in the exponent.
- **A crossing at each control (Statement 22). PROVED (by deduction).** The two endpoints use the same natural operator,
  zero-based energies $E_{j,m}$ and couplings $g^2=0.002$, $0.004$: the registered neutral-first theorem at $s=1$ and
  Statement 14 at $s=1.15$.
- **One switch at small coupling (Statement 23). PROVED; COMPUTED.**
  - The six normal modes at $D_s$ match a direct Hessian to $4\times10^{-8}$ at five values of $s$ across the window,
    and $\det(M-b^2I)$ matches $\tfrac89s^2(6s^2+15s-25)$, whose root is $s_0^*=1.14357$.
  - The two-well table is right in every regime of $\ell=-m_s/h$, so for $s-1$ much smaller than, comparable to or much
    larger than $g^2$.
  - The proof uses the natural operator throughout, never Statement 15.
- **Uniqueness and transversality. PROVED.** The fixed-orbit dilation makes the potential affine in $s$. Nonnegativity
  at $s\pm\delta$ then bounds $\lvert\partial_sB_s\rvert\le B_s/\delta$, independently of $h$, and the semiconcavity
  bound traps the derivative. There is no room for a second zero: the ordering is strict outside a neighbourhood of
  the root, and the difference is strictly increasing inside it.

## 7. Checks on the exchange revision

The 66-page revision (committed as `c66100ad`) adds the exchange of the two bottom fast branches at $t=9/2$. These are the
computed checks I made on it. They complement the analytic review, which is still being compared.

- **The free competitors. COMPUTED.** I enumerated every two-quantum, colour-singlet, left-invariant free state from the
  Berger mode list, for left spins up to 10. Three or more quanta were handled by the bounds in the proof.
  - The neutral distance from the $2v_0$ level equals $\delta(t)$ at $t=1.5$, $3$, $4.5$, $6$ and $10$, with maximum
    $\sqrt2/3$ at $t=9/2$.
  - It is attained by the $b,b$ pair below $9/2$, by the $w,w$ pair above, and by exactly those two at $9/2$.
  - The charge-two distance is $b(t)/2$ throughout, attained by the $j=2$ pair of weights $2$ and $0$, with no corner.
  - The detuning slopes are $-\sqrt2/15$ and $-\sqrt2/9$.
- **The inputs of the low-end sign theorem. COMPUTED.** The table of $R_i$, $q_i^*$ and $T_i$ for the $j=2$, $m=0$
  eigenvector matches the validated block operators of the tower code to ten digits at $t=1.5$, $3$ and $4.5$. The rational
  reduction in $p=\sqrt t\thinspace b$ holds symbolically. At the tie, $6(A_1^{\rm st}-A_2^{\rm st})=-3061/462$. The true
  maximum of the ratio in the sign test is $25/77$, inside the stated bound $25/66$.
- **The static difference through the exchange. COMPUTED.** See the scan in §1: no corner at $t=9/2$.

## 8. Where it stands

| result | status | source |
| --- | --- | --- |
| Common static logarithm, coefficient $(22/3)\mathrm{Vol}/(16\pi^2)$ | PROVED; COMPUTED | revision, Thm B.6; §3 here |
| $h_1^{\rm fin}-h_2^{\rm fin}=-0.93265$ at $t=3$ | COMPUTED | §1 here |
| Reweighting coefficient $4(a-b)/t=-9.948$ at $t=3$ | COMPUTED | §1 here |
| $h_1^{\rm fin}-h_2^{\rm fin}<0$ at every sampled $t>1$, linear onset $-0.462\thinspace(t-1)$ | COMPUTED | §1 here |
| No corner in the static difference at $t=9/2$ | COMPUTED | §1 here |
| Free competitors at the exchange; charge-two distance $b/2$ | COMPUTED | §7 here |
| Fourth-order neutral shift $-872/(9\sqrt3)$ at $t=3$ | PROVED; COMPUTED | revision, (5.5); §5 here |
| Full unflowed calibration $-8912/(63\sqrt3)$ at $t=3$ | PROVED; COMPUTED | revision, C.5; §5 here |
| Commutator and filter at every flow time, amplitude only | PROVED; COMPUTED | revision, Prop C.4 |
| Background is the unique sourced global minimum | PROVED; COMPUTED | fold and switch revision, Prop 4.1; §6 here |
| The fold costs only tunnelling | PROVED | fold and switch revision, Statement 15 |
| A crossing at each of the two controls | PROVED (by deduction) | fold and switch revision, Statement 22 |
| One switch at small coupling, unique and transverse | PROVED; COMPUTED | fold and switch revision, Statement 23 |
| Remaining flowed terms, two-body fast term, uniform remainder | OPEN | revision, App. C |
| Physical H8, the continuum gap | OPEN | revision |

## Receipts

| script | what it checks |
| --- | --- |
| `lowest_note_berger_tower.py checks` | the conventions, brute force against equations (3) and (7), and the sector code against the dense formula |
| `lowest_note_berger_tower.py sums T` | the regulated tower at seven cutoffs for stretch $T$ |
| `lowest_note_berger_tower.py extrap` | the fits that give $h_1^{\rm fin}-h_2^{\rm fin}$ |
| `lowest_note_square_root_fock_pt4.py` | fourth-order Rayleigh–Schrödinger in Fock space |
| `lowest_note_ruler_slow_unflowed.py` | the full unflowed calibration, symbolically |
| `lowest_note_ruler_flowed_axial_variance.py` | the flowed axial variance against quadrature |
| `lowest_note_berger_tower_scan.py` | the scan over $t$: extrapolation, the onset at $t=1$ and smoothness through $9/2$ |
| `lowest_note_sourced_global_min.py` | the multi-start sanity check of the sourced global minimum |
| `lowest_note_sourced_minimum_set.py` | the completed-square identity of Proposition 4.1, symbolically and on random matrices |
| `lowest_note_sourced_normal_modes.py` | the six normal modes of Statement 23 against a direct Hessian |
| `lowest_note_free_competitors.py` | the free two-quantum competitors, neutral and charge two |
| `lowest_note_exchange_b5_table.py` | the low-end table $R_i$, $q_i^*$, $T_i$ against the block operators |
| `lowest_note_exchange_b5_rational.py` | the rational reduction of the low-end sign test, symbolically |

## References

1. B. R. Davis, *The Lowest Note*, revision of 25 December 2026 (working manuscript; version 10 source on
   [`docs/lowest-note-h1`](../papers/ym-theory-statement/)); Zenodo concept record
   [doi:10.5281/zenodo.17846520](https://doi.org/10.5281/zenodo.17846520).
2. B. R. Davis, *Does the Matching Survive?*, working mathematics, 25 December 2026
   ([archived](does-the-matching-survive-2026-12-25.pdf)).
3. B. R. Davis, *What the Square Root Keeps*, 25 December 2026 ([note](what-the-square-root-keeps-2026-12-25.md)).
4. D. V. Vassilevich, *Heat kernel expansion: user's manual*, [arXiv:hep-th/0306138](https://arxiv.org/abs/hep-th/0306138).
5. M. Capoferri and D. Vassiliev, *Beyond the Hodge theorem: curl and asymmetric pseudodifferential projections*, Appendix D.
