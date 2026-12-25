# What the Square Root Keeps

**The matching question at the origin of The Lowest Note: a record of 24–25 December 2026**

Bee Rosa Davis · Davis Geometric · working mathematics · 25 December 2026

Every claim below carries its kind: **PROVED** (with a proof here or in the cited note), **COMPUTED** (checked by an
independent computation, with the scripts in [`scripts/`](../../scripts/) under the prefix `lowest_note_` and their
outputs in [`research/square-root-keeps-20261225/`](../../research/square-root-keeps-20261225/README.md)),
**CONJECTURE**, **OPEN**, or **STRUCTURAL** for a bridge between ideas. The three working notes this record
summarizes are archived unchanged beside it:
[What Survives the Projection?](what-survives-the-projection-2026-12-24.pdf),
[Does the Matching Survive?](does-the-matching-survive-2026-12-25.pdf) and
[A Ruler in Charge Four](a-ruler-in-charge-four-2026-12-25.pdf).

## Christmas morning

It is Christmas morning, and I want to write this down while it is still warm.

Last night, a little before midnight, Version 2 of *What the Passage Remembers* went out
([doi:10.5281/zenodo.25623621](https://doi.org/10.5281/zenodo.25623621)), with Part VI, *The Same Price, a Different
Route*, folded into it. It is ninety-six pages, and it is a win for me. Its new part proves that in random 3-SAT at
clause density 4.2 there are, with high probability, many faces on which each trip is free by itself while the shared
route costs exactly one. I worked hard for that, and I am going to enjoy it. Merry Christmas.

Then I did what I do after a win: I carried the lesson somewhere else. The passage taught me to find what two objects
share, remove it, and study the first thing that can tell them apart. The Lowest Note has exactly that shape at its
origin: two pair states tied at the same harmonic energy, and the question of which one is lower. This record is the
two days I spent asking that question the passage way. The bridge is **STRUCTURAL**: the same move, not an
identification of a graph obstruction with a gauge field.

It ended with a present I did not expect. One of the two states does not move at all.

## 1. The question

I work in the reduced homogeneous SU(2) model of [The Lowest Note](../papers/ym-theory-statement/the-lowest-note-draft.pdf)
(version 10 source on this branch; Zenodo concept record
[doi:10.5281/zenodo.17846520](https://doi.org/10.5281/zenodo.17846520)), unsourced ($s=1$), on the Berger sphere of
radius one with stretch $t>1$. Units are reduced: frequencies are half the Yang–Mills ones. The three rows
$q_1$ (axial) and $q_2,q_3$ (transverse) are colour vectors in $\mathbb R^3$, the bracket is the cross product, and

$$F_i=\omega_i q_i-g\thinspace q_j\times q_k\ \ \text{(cyclic)},\qquad \omega=\Big(\sqrt t,\ \tfrac1{\sqrt t},\ \tfrac1{\sqrt t}\Big),\qquad H=-\tfrac12\Delta+\tfrac12\sum_i\lvert F_i\rvert^2$$

on colour singlets. At the origin two pair states share the harmonic energy $2v$, $v=1/\sqrt t$: **Helike**, the
charge-two pair built from $q_+\cdot q_+$ with $q_+=(q_2+iq_3)/\sqrt2$, and the **neutral breathing pair**. Write
$\Delta=E_{\rm neutral}-E_{\rm Helike}$. At second order

$$\Delta=-4\Big(1+\frac1t\Big)g^2+O(g^4),\qquad -\frac{16}{3}g^2\ \text{at}\ t=3,$$

so the neutral pair is lower (The Lowest Note, Section 5). The question of these two days: does that ordering survive
the fast modes (everything nonconstant on the sphere) and the renormalization of the coupling?

For the weighted family I use

$$V=\tfrac12\big(A\lvert F_1\rvert^2+B\lvert F_2\rvert^2+B\lvert F_3\rvert^2\big),\qquad T=\tfrac12\big(C\lvert\dot q_1\rvert^2+D\lvert\dot q_2\rvert^2+D\lvert\dot q_3\rvert^2\big),$$

$$u=\sqrt{At/C},\qquad v=\sqrt{B/(tD)},\qquad p=\sqrt A/D,\qquad q=\sqrt{B/(CD)}.$$

## 2. What survives the projection (24 December)

Working note: [What Survives the Projection?](what-survives-the-projection-2026-12-24.pdf) (12 pages).

- **Weighted chord decomposition (Theorem 2.1). PROVED; COMPUTED.** For a unitary product $W=U_1\cdots U_m$ with
  partial products $P_i$, chords $D_i=P_i-P_{i-1}$, cost $w(U)=1-N^{-1}\mathrm{Re\thinspace tr}\thinspace U$ and weights
  $\alpha_i>0$, $\sum\alpha_i=1$,

  $$w(W)=\sum_i\frac{w(U_i)}{\alpha_i}-\frac1{2N}\sum_{i<j}\alpha_i\alpha_j\Big\lVert\frac{D_i}{\alpha_i}-\frac{D_j}{\alpha_j}\Big\rVert_F^2 .$$

  It is a variance identity: no commutativity, no smallness. Checked on 2,000 random products ($N=2$ to $5$, $m=2$ to
  $8$): largest error $1.6\times10^{-13}$.
- **Curvature matching (Proposition 3.1, Theorem 4.1). PROVED.** A two-face mixed term $C(U,V)=h^4f^2+O(h^8)$ cannot be
  removed by support alone, and on shrinking loops the quadratic curvature coefficient is the oriented area tensor
  $M=\sum_\gamma c_\gamma b_\gamma b_\gamma^{T}$, not a count of plaquettes. This corrects Lemma A of my June one-step
  tail note, a local working note, not a theorem of The Lowest Note.
- **Best reciprocal fit (Proposition 5.1). PROVED.** $\min_{K=K^T}\lVert KQ-Y\rVert_F=\lVert\tfrac12(Q^TY-Y^TQ)\rVert_F$.
- **Matching (Section 6). PROVED.** In kinetic coordinates $V=\tfrac12\lvert f\rvert^2$ with
  $f_1=ux-gp\thinspace y\times z$, $f_2=vy-gq\thinspace z\times x$, $f_3=vz-gq\thinspace x\times y$, and $f$ is a gradient exactly when $p=q$,
  that is $AC=BD$. The mismatch is $d=(p-q)^2/(pq)$.
- **The local carrier at the Maurer–Cartan well (Theorem 7.1). PROVED; COMPUTED.** With $L=\sqrt{u^2+2uvd}$ and
  $J=(u+v)^2+uvd$, the six frequencies there are $c_\mp=(\sqrt{L^2+8uv}\mp L)/2$ (neutral), $\sqrt J$ twice
  ($\lvert m\rvert=1$) and $2v$ twice (Helike). $c_-$ is the unique lowest, and the harmonic offset between the wells
  obeys $Z-c_-=(L-u)/2+\sqrt J-(u+v)\ge0$, with equality exactly at $AC=BD$. Checked on 500 random weight sets to
  about $10^{-9}$.
- **The origin coefficients (Theorem 8.1). PROVED; COMPUTED.** With $\kappa_{\rm ad}=2$,

  $$\delta_H=\frac{\kappa_{\rm ad}(p-q)^2}{2v(u+2v)},\qquad \delta_H-\delta_C=\frac{2\kappa_{\rm ad}\thinspace q}{uv}\Big(p+\frac vu\thinspace q\Big)>0 .$$

  At unit weights $\delta_H=0$ and the splitting is $4(1+1/t)$, so $16/3$ at $t=3$. Both discrepancies, $Z-c_-$ and
  $\delta_H$, vanish exactly at matching.

*A correction for the record.* An early reading took $AC=BD$ to be the condition for the force to be a gradient. It is
not: the force is $-\nabla V$ for every choice of weights. Matching is about the square root $f$ of the potential.

## 3. Does the matching survive? (25 December)

Working note: [Does the Matching Survive?](does-the-matching-survive-2026-12-25.pdf) (12 pages).

- **The Berger curl spectrum and its polarization. COMPUTED.** The block spectrum is classical (Capoferri and
  Vassiliev, Appendix D, crediting Gibbons). I rebuilt the blocks for $j=1$ to $7$ at five stretches: every
  eigenvalue matches the list to $1.6\times10^{-14}$. In the extreme $j=1$ doublet the axial weight is 2 and the
  transverse weight is 0, giving $\mathcal W_1=32(t+3)^2/t$ and $\mathcal W_2=0$, and the vertex of the bottom $b$
  branch vanishes.
- **An axial pole (Theorem 4.1). PROVED.** The first nonzero pair pole in the axial response sits at $\zeta_\ast=36/t$
  (squared Yang–Mills frequency), with residue $4\sqrt t(t+3)^2/27$. At $t=3$, $\zeta_\ast=12=k_1$: the bare axial
  coordinate is exactly resonant with a fast pair.
- **Matching is not an identity of the shells (Theorems 5.1, 6.1). PROVED.** With proper-time kernels the matching
  defect is never constant on an interval of cutoffs for $t>1$. At $t=3$ its sign at large proper time is negative
  with the $\mathrm{erfc}$ contact profile and positive with the normalized $\Gamma(3/2,\cdot)$ profile. I read that as
  a regulator sensitivity, not a second physical prediction.
- **The same second-order shift (Theorem 7.1). PROVED under vertex conditions (i)–(iii) of that note.** The fast
  contribution to the second-order effective matrix on the two pair singlets is scalar, so the $-4(1+1/t)$ survives
  without any appeal to matching. The mechanism:
  - a product of two constant fields is constant, so it cannot couple to a nonconstant fast mode; that removes every
    slow-slow-fast vertex (and, by the same argument, the slow–slow Coulomb charge);
  - every remaining fast vertex has at most one slow leg, so at second order it produces only one-body operators
    $a^\dagger a$;
  - colour and the transverse $O(2)$ (rotations and the half-turn) make those operators proportional to the
    transverse number, which is 2 on both pair states.

What I keep from it: the direction in which $AC/BD$ moves is regulator-dependent, so I build nothing on it, and the
protection is second order, since at $g^4$ a fast loop can connect two different slow quanta.

## 4. The free pair is isolated (25 December)

**PROVED; COMPUTED.** In the colour-singlet, left-invariant free oscillator space, remove the eigenspace at $2v_0$
($v_0=1/\sqrt t$). The rest of the spectrum keeps the distance

$$\delta(t)=\min\Big\lbrace \sqrt{t+8}-\sqrt t-\frac2{\sqrt t},\ \frac1{\sqrt t}\Big\rbrace >0,\qquad \delta(3)=\frac{\sqrt{33}-5}{\sqrt3}\approx0.430 .$$

The vacuum is $2v_0$ away, two axial quanta $2(t-1)v_0$, an axial and a transverse quantum $(t-1)v_0$, three or more
quanta at least $v_0$, and two fast quanta at least $2(f-v_0)$ with $f=\tfrac12\min(\sqrt{t+8}-\sqrt t,\thinspace 3/\sqrt t)$.
The comparison uses $(2t+1)^2-(t^2+8t)=(3t-1)(t-1)>0$. A single slow quantum with a single fast one cannot be left
invariant. The bound is attained by two fast quanta, and for $t\ge9/2$ by two $j=1$ quanta at $3v_0$. The free
reduced resolvent at $2v_0$ is therefore bounded by $1/\delta(t)$ whatever the cutoff. That controls denominators, not
the size of the interaction vertices, and it is not uniform as $t\to1$ or $t\to\infty$. I checked the minimum over every
class at seven stretches.

*Two corrections for the record.*
- Three transverse quanta cannot form a colour singlet. The only cubic invariant of the adjoint is $\epsilon_{abc}$,
  which needs three different spatial labels, and there are only two. An early check had named that level as the one
  attaining the distance.
- The $t=3$ resonance is between intermediate states, not between an intermediate state and the pair. Since the pair
  stays isolated and each of its levels is simple in its charge sector, the Rayleigh–Schrödinger expansion of the pair
  levels needs no degenerate treatment. An early caution said otherwise.

## 5. What the splitting depends on (25 December)

**PROVED; COMPUTED (symbolic).**

$$\Delta_{\rm wt}=-4g^2\Big(\frac{pq}{uv}+\frac{q^2}{u^2}\Big)=-\frac{4g^2}{D}\Big(1+\frac{B}{At}\Big).$$

The axial kinetic weight $C$ drops out exactly. A common factor $Z$ in all four weights is absorbed by
$g_R^2=g_0^2/Z$ (rescale the rows by $\sqrt Z$). With the residual weights $A=1+ag_R^2$, and so on,

$$\Delta=-\frac{16}{3}g_R^2+\frac43\thinspace (4d+a-b)\thinspace g_R^4+O(g_R^6)\qquad(t=3).$$

The splitting and the matching are different measurements: $AC/BD$ against $D^{-1}(1+B/(At))$. Two cautions kept me
honest here.
- The $g_R^4$ coefficient moves by $-16z/3$ when the common factor changes by $1+zg^2$, while the total does not
  move. So $g_R$ has to be pinned by an independent physical measurement, never by the splitting itself.
- In the matching note's definitions $D=1+\gamma(\mathcal P_2-\mathcal C_2)$, and the transverse Gauss contact
  $\mathcal C_2$ is the term whose profile flipped the sign in Theorem 6.1.

## 6. A ruler in charge four (25 December)

Working note: [A Ruler in Charge Four](a-ruler-in-charge-four-2026-12-25.pdf) (6 pages).

**The observable.** I flow the field by the Yang–Mills gradient flow on the product $d\tau^2/4+ds_t^2$, at flow time
$s=1/32$, and observe at reduced Euclidean times $\tau_1=1$, $\tau_2=2$. On a time slice I keep the constant part of
the transverse magnetic field without choosing a colour frame:
$Z_i=-c_i^{-1}\chi(2L_s/\lambda_1)\mathcal B_i$ for $i=2,3$, with $c_2=c_3=2v_0$ and
$\chi(x)=e^{-x/(1-x)}$ on $[0,1)$, zero beyond. To first order $Z_i$ is the homogeneous row $M_i=2gq_i$ after linear
flow. With $Z_+=(Z_2+iZ_3)/\sqrt2$ and the complex bilinear adjoint product,

$$\mathcal O_4=\Big(\frac1{\mathrm{Vol}}\int Z_+\cdot Z_+\thinspace dV\Big)^2,\qquad \mathcal G(\tau)=\big\langle\overline{\mathcal O_4(\tau)}\thinspace \mathcal O_4(0)\big\rangle .$$

It is gauge invariant, carries axial charge four, and uses neither of the two levels being ordered. Times are fixed,
with no large-time limit, because two extreme $j=2$ fast quanta of equal sign make a charge $\pm4$ singlet at exactly
$4v_0$, the energy of four equal-helicity slow quanta.

**Theorem 4.1 (independent harmonic calibration). PROVED; COMPUTED.** With

$$K_s(m,\tau)=2\int_{\mathbb R}\frac{d\xi}{2\pi}\thinspace \cos(\xi\tau)\thinspace \frac{e^{-8s(\xi^2+v_0^2)}}{\xi^2+m},\qquad \mathcal G_{\rm harm}(\tau)=120\Big[2\thinspace \frac{g^2}{D}\thinspace K_s(m,\tau)\Big]^4,\quad m=v^2,$$

the equation $K_s(\hat m,\tau_1)/K_s(\hat m,\tau_2)=(\mathcal G_1/\mathcal G_2)^{1/4}$ has at most one root, because
the kernel ratio increases strictly in $m$, from 1 to $\exp[(\tau_2^2-\tau_1^2)/(32s)]=e^3$. For harmonic data the
root is $\hat m=m$, and $x=(\mathcal G_1/120)^{1/4}/(2K_s(\hat m,\tau_1))=g^2/D$. So

$$g_{\rm ref}^2=\frac{g^2}{D},\qquad \Delta_{\rm wt}=-4g_{\rm ref}^2\Big(1+\frac B{At}\Big).$$

$C$ dropped out with the algebra, and $D$ drops out with the calibration. My checks:
- the proper-time form of $K_s$ matches its Fourier definition to $6\times10^{-13}$;
- the 120 is an exact Wick count ($8n(n+2)$ at $n=3$), and Monte Carlo gives $120.00\pm0.29$;
- the ratio is strictly increasing on $10^{-4}\le m\le10^4$, approaching $e^3$;
- inverting exact weighted data returns $x=g^2/D$ and $\hat m=B/(tD)$ to $10^{-15}$;
- the inversion is well conditioned: $l_1-l_2=0.759$ at $t=3$.

**Proposition 5.1 (the subtraction to check). PROVED; COMPUTED (symbolic).** Write $y=g^2$ and $L=4(1+1/t)$, with
$\Delta=-Ly+J_\Lambda y^2+o(y^2)$, relative corrections $h_{i}y$ to $\mathcal G(\tau_i)$ and
$l_i=\partial_m\log K_s(v_0^2,\tau_i)$. Then

$$\Delta=-Lx+\mathcal I_\Lambda x^2+o(x^2),\qquad \mathcal I_\Lambda=J_\Lambda+L\thinspace r_\Lambda,\qquad r_\Lambda=\frac{l_1h_2-l_2h_1}{4(l_1-l_2)},$$

which is unchanged by $y=y'+zy'^2$. For constant reweightings $r_{\rm wt}=-d$ and $\mathcal I_{\rm wt}=4(a-b)/t$, so at
$t=3$

$$\mathcal I_\Lambda=\frac43(a-b)+J_{\rm rest}+\frac{16}3\thinspace r_{\rm rest}.$$

A third time $\tau_3=3$, kept out of the fit, gives a residual $\mathcal N_\Lambda$ that vanishes for every harmonic
datum. Rescaling the observable by $1+\alpha y$ shifts $\mathcal I_\Lambda$ by $L\alpha/2$, so the filter, flow,
metric, observable and times are fixed together. For the ordering alone, holding $x$ fixed by the ruler as the cutoff
changes, it suffices that

$$\limsup_{x\downarrow0}\ \limsup_{\Lambda\to\infty}\ \frac{\Delta_\Lambda(x)+Lx}{x}<L .$$

## 7. What the square root keeps (25 December)

This is the present.

**Proposition. PROVED (to all orders in $g$); COMPUTED.** Let

$$\Phi=\tfrac12\sum_i\omega_i\lvert q_i\rvert^2-g\thinspace \det(q_1,q_2,q_3),\qquad w=q_+\cdot q_+ .$$

Then $\nabla\Phi=(F_1,F_2,F_3)$, so $V=\tfrac12\lvert\nabla\Phi\rvert^2$, and $\Delta\Phi=3(t+2)/\sqrt t$ is a
constant. For every $n\ge0$,

$$H\big(w^n e^{-\Phi}\big)=\big(E_0+2nv\big)\thinspace w^n e^{-\Phi},\qquad E_0=\tfrac12\Delta\Phi=\tfrac12(3u+6v).$$

*Proof.* For $\psi=fe^{-\Phi}$, $H\psi=e^{-\Phi}\big(-\tfrac12\Delta f+\nabla\Phi\cdot\nabla f+\tfrac12(\Delta\Phi)f\big)$.
The function $w$ is harmonic and null ($\nabla w\cdot\nabla w=0$), so $\Delta w^n=0$. The quadratic part of
$\nabla\Phi\cdot\nabla$ is the weighted Euler operator, which multiplies $w^n$ by $2nv$. The cubic part sends $w$ to a
multiple of $q_+\cdot(q_1\times q_+)$, a triple product with a repeated entry, which is zero. $\square$

- **What "exact" means here.** $e^{-\Phi}$ is not normalizable (the cubic), so this is a statement to all orders of
  perturbation theory around the origin. It says nothing about tunnelling to the winding-one well. The square root
  itself is classical: the magnetic energy is the squared gradient of the Chern–Simons functional, and $e^{-CS}$ is a
  formal zero-energy state (Witten, [arXiv:gr-qc/0306083](https://arxiv.org/abs/gr-qc/0306083), and references
  there). In the full theory $e^{-CS}$ is not the perturbative vacuum, because nonconstant modes come in both curl
  signs. On the homogeneous rows every curl eigenvalue has one sign, so $e^{-\Phi}$ is exactly the perturbative vacuum
  there. What I record is the small consequence that the holomorphic dressings $w^ne^{-\Phi}$ are exact too.
- **$n=1$ is Helike's origin state.** In the slow sector her level does not move: $E_{\rm Helike}-E_0=2v$ at every
  order. At matched weights the same proof runs in kinetic coordinates, so $\delta_H=0$ at matching holds to all
  orders, not just at $g^2$.
- **The neutral pair is not of this form.** The cubic drift sends $q_+\cdot q_-$ to $-2g\det(q_1,q_2,q_3)\ne0$. All of
  $-4(1+1/t)$ is the neutral pair moving down. In the slow sector the vacuum energy has no perturbative correction
  either.
- **$n=2$ is the ruler's state.**
- **Checks.** Sympy verifies $H\psi_n=(E_0+2nv)\psi_n$ identically for $n=0$ to $3$, with symbolic $t$ and $g$. Plain
  second-order Rayleigh–Schrödinger in the nine-oscillator Fock space, at $t=1.5,3,4.5,7$, gives:
  - vacuum (absolute): 0;
  - charge two: 0;
  - charge four: 0;
  - neutral: $-4(1+1/t)$, which is $-16/3$ at $t=3$.

**What it buys the ruler.**
1. *The slow sector cannot fake a frequency shift.* The linear part of $\mathcal O_4$ is $(2g)^4w^2$, which carries the
   exact vacuum exactly onto the ruler's state.
   - Without flow, the slow correlator is a pure $e^{-4v\tau}$: exactly for the linear observable, and through relative
     order $g^2$ with the full homogeneous magnetic field.
   - So the two-time fit returns $\hat m=v^2$ exactly, and the slow sector moves $x$ only through the amplitude, like an
     operator normalization $\alpha$.
   - With the flow on, the decay rate at large $\tau$ is still exactly $4v$, because that is a property of the spectrum.
     Only the amplitude and the short-time transients move.
2. *No binding energy at the order Proposition 5.1 needs.*
   - The slow sector is exact.
   - Under the vertex conditions of Theorem 7.1 the one-loop fast effects are one-body, so they shift each quantum, which
     the harmonic form absorbs.
   - A mismatch is itself of order $g^2$, so it reaches these energies at $g^4$ at the earliest.
3. *The fourth-order program gets simpler.* Helike's origin level has no slow correction at any order, so the slow part
   of $J$ is exactly the neutral pair's fourth-order shift.

## 8. The contact leaves the reweighting part

**PROVED (immediate from the definitions).** In the matching note,

$$A=1+\gamma\frac{\mathcal H_1}{k_1},\qquad B=1+\gamma\frac{\mathcal H_2}{k_2},\qquad C=1+\gamma(\mathcal P_1-\mathcal C_1),\qquad D=1+\gamma(\mathcal P_2-\mathcal C_2),$$

with $\gamma=8g^2$, $k_i=c_i^2$, $\mathcal H$ the curvature of the fast zero-point energy, $\mathcal P$ the pair
inertia and $\mathcal C$ the Gauss contact. The contact lives only in $C$ and $D$. $C$ drops out of the splitting, and
the ruler cancels $D$. So the explicit reweighting coefficient

$$\frac43(a-b)=\frac{32}3\Big(\frac{\mathcal H_1}{k_1}-\frac{\mathcal H_2}{k_2}\Big)\qquad(t=3)$$

contains no Gauss contact at all, and the $\mathrm{erfc}\to\Gamma(3/2,\cdot)$ swap of Theorem 6.1 cannot reach it. The
caution about $d$ in Section 5 is answered.

**CONJECTURE (not yet computed).** I expect $a-b$ to stay finite as the cutoff is removed. In the heat-kernel
expansion the field-dependent logarithm is proportional to the magnetic energy $\sum_i\lvert F_i\rvert^2$. Its second
derivative in direction $i$ is $k_i$, so the logarithms of $\mathcal H_1/k_1$ and $\mathcal H_2/k_2$ should be equal
and cancel. This needs checking on the Berger tower.

## 9. One weak spot, and its fix

The third time is weak exactly where it is needed.
- **Without flow it sees nothing.** $\mathcal N$ is identically blind to any log-linear change, that is, to a shifted
  decay rate.
- **At $s=1/32$ it sees very little.** A rate change $h(\tau)=-e\tau$ that shifts $x$ by a relative $0.484\thinspace e\thinspace y$
  moves $\mathcal N$ by only $0.034\thinspace e\thinspace y$, about fourteen times weaker.
- **What it misses is what matters.** After Section 7, the only rate-changing effect left at this order is the frequency
  dependence of the one-loop transverse self-energy, and that is what could spoil the cancellation of $d$.

**The fix.** Compute the ruler's one-loop $r$ directly from the pair response $P_2(\zeta)$ (equation (4) of the
matching note) on the Euclidean axis, and compare it with $-d$. If they agree up to a small nonlocal piece, the
cancellation holds for the actual self-energy, not only for constant weights.

## 10. Where it stands

| result | status | source |
| --- | --- | --- |
| Weighted chord decomposition | PROVED; COMPUTED | Projection, Thm 2.1 |
| Curvature coefficient = oriented area tensor | PROVED | Projection, Thm 4.1 |
| Matching ⇔ the square root is a gradient ⇔ $AC=BD$ | PROVED | Projection, §6 |
| $Z\ge c_-$ at the well, equality exactly at matching | PROVED; COMPUTED | Projection, Thm 7.1 |
| Origin coefficients $\delta_H$, $\delta_C$ | PROVED; COMPUTED | Projection, Thm 8.1 |
| Berger blocks, $\mathcal W_1=32(t+3)^2/t$, $\mathcal W_2=0$ | COMPUTED | Matching, §3 |
| Axial pair pole $\zeta_\ast=36/t$, resonance at $t=3$ | PROVED | Matching, Thm 4.1 |
| Matching not an identity of shells; large-σ sign regulator-sensitive | PROVED | Matching, Thms 5.1, 6.1 |
| $-4(1+1/t)$ survives the fast modes at second order | PROVED under (i)–(iii) | Matching, Thm 7.1 |
| Free isolation $\delta(t)$, cutoff-independent | PROVED; COMPUTED | Ruler, Prop 2.1; §4 here |
| $\Delta_{\rm wt}=-(4g^2/D)(1+B/(At))$; $C$ drops out | PROVED; COMPUTED | §5 here |
| Charge-four ruler $g_{\rm ref}^2=g^2/D$, unique inversion | PROVED; COMPUTED | Ruler, Thm 4.1 |
| $\mathcal I=J+Lr$ invariant; reweighting part $4(a-b)/t$ | PROVED; COMPUTED | Ruler, Prop 5.1 |
| $w^ne^{-\Phi}$ exact: Helike's origin level and the ruler's state do not move | PROVED (all orders); COMPUTED | §7 here |
| Reweighting part contains no Gauss contact | PROVED | §8 here |
| $a-b$ finite as the cutoff is removed | CONJECTURE | §8 here |
| Uniform remainder, continuum limit, the physical ordering | OPEN | — |

## 11. Next

- $\mathcal H_1/k_1-\mathcal H_2/k_2$ on the Berger tower: the logarithm test and the number.
- The neutral pair's fourth-order slow shift, which is now the whole slow part of $J$.
- The flowed slow amplitude of the ruler.
- The ruler's one-loop $r$ from $P_2(\zeta)$ against $-d$ (Section 9).
- The connected four-slow-leg term at $g^4$: the first thing beyond second order that can tell the two pairs apart.

## Receipts

The scripts are in [`scripts/`](../../scripts/), each named `lowest_note_<name>.py`, and their outputs are in
[`research/square-root-keeps-20261225/`](../../research/square-root-keeps-20261225/README.md) as
`lowest_note_<name>.log`. [`scripts/lowest_note_square_root_keeps_run_all.sh`](../../scripts/lowest_note_square_root_keeps_run_all.sh)
regenerates every log. No script reads anything but its own code.

| `<name>` | what it checks |
| --- | --- |
| `projection_checks` | Projection Thms 2.1 and 7.1 on random instances, and Thm 8.1 at $t=3$ |
| `berger_blocks_isolation` | Berger curl blocks $j\le7$, $\mathcal W_1$, $\mathcal W_2$, the $b$-branch vertex, and $\delta(t)$ at seven stretches |
| `splitting_algebra` | $\Delta_{\rm wt}$, the absence of $C$, the $g_R^4$ expansion and its convention shift |
| `ruler_theorem41` | $K_s$, the 120, monotonicity and range, inversion, the $l_i$, and the third-time sensitivity |
| `ruler_ratio_monotone` | monotonicity at high precision, and $\mathbb E_{\tau_2}r-\mathbb E_{\tau_1}r>0$ |
| `ruler_prop51` | Section 5 and Proposition 5.1, symbolically |
| `ruler_weighted_roundtrip` | $x=g^2/D$ and $\hat m=B/(tD)$ from exact weighted data |
| `square_root_exact_states` | the Proposition of Section 7, symbolically, for $n=0$ to $3$ |
| `square_root_fock_pt2` | second-order Rayleigh–Schrödinger in Fock space at four stretches |

## References

1. B. R. Davis, *The Lowest Note*, version 10 source on this branch (6b6176e3),
   [`docs/papers/ym-theory-statement/`](../papers/ym-theory-statement/); Zenodo concept record
   [doi:10.5281/zenodo.17846520](https://doi.org/10.5281/zenodo.17846520).
2. B. R. Davis, *What Survives the Projection?*, working mathematics, 24 December 2026 ([archived](what-survives-the-projection-2026-12-24.pdf)).
3. B. R. Davis, *Does the Matching Survive?*, working mathematics, 25 December 2026 ([archived](does-the-matching-survive-2026-12-25.pdf)).
4. B. R. Davis, *A Ruler in Charge Four*, working mathematics, 25 December 2026 ([archived](a-ruler-in-charge-four-2026-12-25.pdf)).
5. B. R. Davis, *What the Passage Remembers*, Version 2, [doi:10.5281/zenodo.25623621](https://doi.org/10.5281/zenodo.25623621).
6. E. Witten, *A Note on the Chern–Simons and Kodama Wavefunctions*, [arXiv:gr-qc/0306083](https://arxiv.org/abs/gr-qc/0306083) (2003).
7. M. Capoferri and D. Vassiliev, *Beyond the Hodge theorem: curl and asymmetric pseudodifferential projections*, Appendix D.
8. M. Lüscher and P. Weisz, *Perturbative analysis of the gradient flow in non-abelian gauge theories*, [arXiv:1101.0963](https://arxiv.org/abs/1101.0963).
9. P. Fritzsch and A. Ramos, *The gradient flow coupling in the Schrödinger Functional*, [arXiv:1301.4388](https://arxiv.org/abs/1301.4388).

Merry Christmas.
