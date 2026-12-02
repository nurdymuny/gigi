# The observer in the equation

### One selection rule across the programme: geometry, theorems, tests and results

Bee Rosa Davis · 2 December 2026 · Research note

**PROVED / COMPUTED / STRUCTURAL / OPEN.** This note gathers one day's work into one place. It states the
mathematics once, then applies it to each paper and project it touched, with every registered result, including the
ones that failed. Credits and full references for the data, implementations and earlier mathematics are in §10. Some
supporting receipts live in private repositories; where that is so, this note gives derived numbers only.

---

## Headline results

1. **A line and its arrow are different things, and a half-turn tells them apart.** Throughout, a measurement that
   sees a *line* (a projector, a moment ellipse, an unsigned amplitude) is blind to the *arrow* (the sign or
   orientation a lift would carry). A half-turn symmetry acts on the line trivially and on the arrow by $-1$. Every
   result below is a case of that sentence.
2. **A selection rule decides first order, second order, or never.**
   - **Parity:** if a symmetry sends a small parameter $\tau\mapsto-\tau$ and multiplies the observable by
     $\varepsilon=\pm1$, the observable is odd or even in $\tau$ accordingly.
   - **Step counting:** a parameter of charge $s$ connects charges $q,q'$ first at order $|q'-q|/s$, or never.
   - **Before computing,** this predicted the order of every effect below. It failed only where I counted the
     symmetry-breaking elements incompletely.
3. **The observer is a parameter like any other.** A camera's tilt, the chief ray to an off-centre object, a
   discretization, a closure at a cutoff, a target set and a projector reading each transform under the symmetry, so
   the same rule predicts what the observer contributes.
4. **A theorem with a fixture.** If a periodic motion carries a half-turn in time, and mirroring the observer gives the
   opposite observer, then an aligned observer sees equal half-periods. A tilted observer sees an alternation that is
   **odd** in the tilt, so **linear** at small tilt. It is proved in §3 and pinned in GIGI by
   `tests/observer_symmetry.rs`, including COMPARE_PATHS through the engine.
5. **The headline numbers:**
   - **Helike:** her half-turn sign splits a tie a projector reading could not split, to a principal sine of
     $5\times10^{-16}$. Her amplitude moves her lower edge by $0.64727\,|a|$, predicted to $6\times10^{-7}$. The
     sector rule got every sector's edge speed right, 13 of 13.
   - **A recorded spheroid:** its first projected turn is open in space by $88.3°$. The return alternation of
     $+2.595$ frames is predicted, with nothing fitted, by the particle's off-axis position: $+1.25$ to $+2.88$.
   - **A mop:** its handle rolls by exactly the solid angle it sweeps, to $2\times10^{-9}$ rad.
   - **The end-length draft:** the cutoff's mirror sits where the end lengths say, and a derived asymmetric cap
     forecast every gate blind, to $10^{-5}$.
   - **A pair of parametric resonators:** they are exactly symmetric under the common-channel half-turn, with mirror
     escape routes of equal action.

---

## 1. Geometry: lines, arrows and three ways of not coming back

### 1.1 The line and the arrow

A symmetric $2\times2$ matrix with positive trace, $\begin{pmatrix}a&b\\b&c\end{pmatrix}$, carries an *axis* (a
line), and nothing distinguishes one end of that line from the other. Encode it by
$$
w=\frac{a-c+2ib}{a+c}.
$$
$|w|$ is the eigenvalue gap over the trace, and $\arg w$ is **twice** the axis angle. A square root $\xi$ with
$\xi^2=w$ recovers an angle that names one end: the arrow. Off $w=0$, on a small disc, $\xi$ is holomorphic and its
real and imaginary parts are harmonic, coupled by the Cauchy–Riemann equations. Carried once around $w=0$, $\xi$
changes sign; twice around, it returns. **One turn of the line reverses the arrow.**

**Two kinds of zero.**
- **A zero component** of a projected vector still leaves a visible line.
- **A zero projection,** $w=0$, is a round section with no axis at all. Near it, a small error $\delta w$ moves the
  axis angle by $\tfrac12\operatorname{Im}(\delta w/w)$, which is unbounded as $|w|\to0$.

**A projection can hide an opening, but not change the parity of a closed path.** Lift a closed spatial line to a
continuous vector. If its projection never vanishes, the projected lift inherits the endpoint sign. So an odd
projected return means either an odd spatial return or a spatial path that is **not closed**.

The exact control: put a unit vector's tip on a circle at height $h$. Half a turn reverses its horizontal part and
keeps $h$. From above, the line returns with the arrow reversed. In space the two end lines are $2\arcsin h$ apart.

### 1.2 Three ways of not coming back

**PROVED / COMPUTED.**

| Kind | Example | What it depends on |
| --- | --- | --- |
| **Monodromy around a hole** (flat, with a puncture) | the sign of $\sqrt w$; the period $\oint{*d}\log\lvert w\rvert=2\pi$ of a harmonic conjugate | only the winding number |
| **Holonomy of curvature** | a mop handle carried without spin returns rolled by the **solid angle** its direction swept (Gauss–Bonnet on $S^2$) | the enclosed area |
| **The group's own cover** | the plate trick, $SU(2)\to SO(3)$: one turn twists the arm, two untwist it | parity of the turn count |

Verified numerically: a handle carried with exact minimal rotations (200,000 steps a loop) returned rolled by

| Stroke of the handle direction | Roll | Solid angle |
| --- | --- | --- |
| circle tilted 30° from vertical | 48.2309° | 48.2309° |
| tilted 45° | 105.4416° | 105.4416° |
| tilted **60°** | **180.0000°** | 180.0000° |
| tilted 60°, twice around | 0.0000° | 0 |
| figure eight, opposite lobes | 0.0000° | 0 |

All to under $2\times10^{-9}$ rad. **At 60° the curvature holonomy lands exactly on the cover's half-turn:** the handle
returns with its arrow reversed, and twice around restores it.

---

## 2. The selection rule

**Setting.** A symmetry $g$; a small parameter $\tau$ on which $g$ acts; an observable $A(\tau)$ on which $g$ acts by
a sign or a phase. The parameter may be physical or **may be the observer**: a camera's tilt, the off-axis angle of
the ray that sees an object, a discretization, a closure, a target set.

**Rule 1 (parity).** If $A(-\tau)=\varepsilon A(\tau)$ with $\varepsilon=\pm1$:
- **$\varepsilon=-1$:** $A$ is odd, so it is linear at small $\tau$.
- **$\varepsilon=+1$:** $A$ is even, so it goes as $\tau^2$. Or as $|\tau|$ where a degenerate level is split at
  first order: an ordered eigenvalue of $A_0+\tau A_1$ restricted to a multiplet is $\lambda_0\pm|\tau|\mu$.

*Proof.* Taylor expansion with the relation imposed. $\square$

**Rule 2 (counting steps).** For an abelian symmetry with integer or half-integer charges, a parameter of charge $s$
changes charge by $\pm s$ per power. A matrix element between charges $q$ and $q'$ therefore appears first at order
$$k=|q'-q|/s,$$
and never if this is not an integer. Two consequences:
- **A degenerate pair $\pm q$** splits at order $2|q|/s$.
- **A crossing between charges whose difference is not a multiple of $s$** stays exact at every order.

*Proof.* Charge conservation, power by power. $\square$

**Two cautions, both learned by failing.**
1. **The rule needs the whole multiplet and every symmetry-breaking element.** Twice today I counted part of the
   symmetry and the forecast missed (§5.4 and §6.3). When I counted all of it, the forecast held blind.
2. **The rule gives the order, not the coefficient.** An effect allowed at first order can still have a near-zero
   first-order coefficient for a particular observable. A power check belongs before registration (§5.6).

**Not new:** Curie's symmetry principle, selection rules from representation theory, and the von Neumann–Wigner
crossing rule. **New here:** putting the observer in the parameter slot, measuring the record's departure from
symmetry as a signed first-order quantity, and the record of using the counting *before* computing.

---

## 3. The spatiotemporal theorem: a symmetry the observer breaks

**Setting.**
- **The motion:** a flow with an involution $g$, and a periodic orbit with $\gamma(t+T/2)=g\gamma(t)$.
- **The observers:** a family $h_\tau$, read through an invariant $Q$ (here the line $qq^{\mathsf T}$), with
  $$Q\circ h_\tau\circ g=Q\circ h_{-\tau}.\tag{$\ast$}$$
- **The events:** times $E_\tau$ when the recorded reading crosses a **fixed phase** transversally, twice per period.

**Theorem.**
1. **The shift law:** $E_{-\tau}=E_\tau+T/2$.
2. **An aligned observer sees equal halves:** at $\tau=0$ every interval is exactly $T/2$.
3. **The alternation is odd:** $\Delta(\tau)=2(e_1-e_0-T/2)$ satisfies $\Delta(-\tau)=-\Delta(\tau)$, so
   $\Delta=c\tau+O(\tau^3)$.

**Proof.**
- **Part 1:** by the time symmetry and $(\ast)$, the $\tau$ observer's record at $t+T/2$ equals the $-\tau$
  observer's record at $t$.
- **Part 2:** at $\tau=0$, part 1 gives $E_0=E_0+T/2$, and there are exactly two events per period.
- **Part 3:** by the implicit function theorem the events continue smoothly; part 1 gives
  $e_0(-\tau)=e_1(\tau)-T/2$ and $e_1(-\tau)=e_0(\tau)+T/2$. $\square$

**Scope.** The theorem assumes symmetric motion. A record alone cannot say whether the observer or the motion broke
the symmetry. Moving one observer can: an observer asymmetry changes that observer's alternation linearly and with
sign, and leaves the others alone. Events must be at a fixed phase; counting "half a turn after the last" makes the
oddness only approximate, about a 1% mismatch at 1° on a test orbit.

**The GIGI fixture**, `tests/observer_symmetry.rs`, on a synthetic Jeffery orbit:

| Test | Result |
| --- | --- |
| upright intervals | $T/2$ to $10^{-9}$ |
| shift law at 0.5°, 2° and 5° | to $10^{-9}$ |
| oddness | to $10^{-9}$; $\Delta/\tau$ drifts under 0.1% from 0.25° to 2° |
| through the engine | **COMPARE_PATHS** finds the two half-periods of the moment trace the same route upright, different routes at 5°, and the second half at $+5°$ the same route as the first half at $-5°$ |
| control | a deliberately tilt-blind observer fails the two tilt tests |

---

## 4. Helike: *By Enough, But Not Too Much*, the *Floor Theorem* and *Six Shapes*

### 4.1 The arrow has charge one

**PROVED.** In the affine normal slice of *Six Shapes*, the measured anisotropy of the projected Gram block is
$$N=(G_{22}-G_{33})+2iG_{23}=4bz+u^2v^2.$$
Here $z$ is the Helike pair, $v$ the tilt pair, $u=1/\sqrt t$ and $b$ the common scale. Under the compensated
rotation by $\phi$, $z$ turns by $2\phi$ (charge 2) and $v$ by $\phi$ (charge 1). The **line** $N$ has charge 2.
The **arrow** $\xi=\sqrt N$ is $\pm uv$ at $z=0$: it **is** the tilt, at charge 1. A half-turn acts as $(-1)^q$:
Helike, and the line, return; the tilt, and the arrow, reverse. The double cover sits between Helike and the thing
whose square has her charge, not between Helike and breathing, which has charge 0 and the same parity.

**COMPUTED** (the published $j=0$ operator $A=H+GG^{\mathsf T}$, $t=3$, $y=1.5$):
- **Which rotation is a symmetry:** only the rotation of coframe and gauge *together* in the $(1,2)$ plane commutes
  with $A$, to 0.0. Counter-rotation and single-factor rotations do not.
- **The charges:** Helike's doublet has charge 2, and the charge-1 rival's doublet charge 1.
- **The half-turn:** it acts as $+1,+1$ on Helike and $-1,-1$ on the rival.
- **The tie at $x=-4.6115842483$:** TRACK_MODE correctly refused to split the four-fold cluster, because a projector
  reading is invariant under $-1$. The half-turn splits it $2+2$, and its $+1$ half is the analytic Helike plane, to
  a largest principal sine of $5\times10^{-16}$.

### 4.2 Helike touches her rival at cubic order

**COMPUTED** (registered). The cubic term of the Yang–Mills energy about the background, from its exact
quartic-polynomial form:
- **The selection rule holds:** every block forbidden by charge ($\mathcal{HHH}$, $\mathcal{HHV}$, $\mathcal{HVB}$,
  $\mathcal{HBB}$, $\mathcal{VVV}$, $\mathcal{VBB}$) vanishes to $\le1.7\times10^{-17}$ relative.
- **The allowed coupling is present:** $\bar z\,v^2$, with $\kappa$ of 0.8% to 9% of $\lVert T\rVert$. It is present
  on the gauge-orthogonal directions too.
- **What it does:** a Helike amplitude $\varepsilon$ splits the rival's degenerate doublet by $\pm c\varepsilon$, at
  the predicted slope to better than $10^{-8}$ ($c\approx1.44$ at the tie).
- **One gate failed:** a sum gate at $x=-3$ ($1.4\times10^{-6}$ against $10^{-6}$; it scales with $\varepsilon$).
  It stays scored as a failure.

### 4.3 The two edges answer her amplitude differently

**COMPUTED** (registered, from the selection rule).

| | Lower edge (sector 0) | Upper edge (sector 4) |
| --- | --- | --- |
| who meets | Helike ($\pm2$) and the rival ($\pm1$) | the twist pair ($\pm4$) and a charge-0 state |
| half-turn | opposite signs: stays a true crossing | same sign: may avoid |
| rule | rival pair splits at order $2\cdot1/2=1$, an $\lvert a\rvert$ kink | coupling at order $4/2=2$, an avoided crossing $\propto a^2$ |
| measured | edge moves by $\kappa\lvert a\rvert$, $\kappa=0.64727$, Richardson $6\times10^{-7}$; same for $\pm a$ and both directions to $10^{-14}$ | avoided gap $2\lvert w_b\rvert a^2=0.1911\,a^2$; floor hands over across $\tfrac{16}{3}\lvert w_b\rvert a^2/\lvert\partial_x\Delta\rvert$ |

**The upper edge, in more detail.**
- **A registered gate failed.** The sector-4 twist has an exact partner at charge $-4$. The rival couples to one
  combination with strength $\sqrt2\,|w|$, so my registered gap was off by $\sqrt2$, and that gate stays failed.
- **A second half-turn appeared.** The other combination is protected by a half-turn about axis 1, which survives the
  amplitude: it is exactly decoupled ($3\times10^{-17}$) and sits midway between the avoided pair.

**Every sector, $j\le12$.**
- **Edge speed:** the rule predicted it in **13 of 13** sectors; it is first order exactly where the competitor is a
  $\pm1$ pair ($j=2,6$).
- **Sharp or soft:** right in 11 sectors. Sector 2's window exponent failed (0.66 against 1), and sector 11's order
  is too high to see.
- **The top edge changes hands:** sector 4 holds it to $a=0.2$; by $a=0.5$, sector 2, moving at $0.226|a|$, takes it.
  So her amplitude narrows the band from both ends, paced by the charge-$\pm1$ competitors.

### 4.4 What changes in the papers

- ***By Enough*:** the edges have a selection rule. The band responds to a Helike amplitude at an order set by
  charge counting, and it is not symmetric between the edges: sharp below, soft above.
- ***Floor Theorem*:** the shape that carries an eigenvalue is identified by its half-turn sign when eigenvalue
  readings tie.
- ***Six Shapes*:** the round point's displacement $-u^2v^2/(4b)$ is the measurement-level image of the
  charge-2/charge-1 competition. Its avoided crossing (same charge) and the *By Enough* true crossing (different
  charge) are the same rule.

---

## 5. A turning spheroid seen by two cameras

**Data.** Two synchronized-by-light camera films, from above and from the side, of an oblate ellipsoid (ELL06,
aspect about 0.56) turning in viscous shear at particle Reynolds number 0.02. They were supplied for review by Davide
Di Giusto (see §10). Only derived numbers appear here.

### 5.1 The camera's observable

For a body of revolution with axis $n$ and aspect $p$, under orthographic imaging,
$$C/\lambda_{\max}(C)=I-\beta qq^{\mathsf T},\quad q=\Pi n,\quad \beta=1-p^2,$$
$$w=\frac{C_{11}-C_{22}+2iC_{12}}{\operatorname{tr}C}=-\frac{\beta u^2}{2-\beta|u|^2},\qquad u=q_1+iq_2 .$$
The camera records the line $[q]$; one projected turn reverses the lifted arrow (§1.1).

### 5.2 Jeffery's half-turn

At low Reynolds number the axis follows Jeffery's orbits. With $u=\dot\gamma y\hat x$, $n$ is the normalisation of
$a$ with
$$\dot a=\tfrac{\dot\gamma}{1+p^2}\begin{pmatrix}0&p^2&0\\-1&0&0\\0&0&0\end{pmatrix}a,$$
so $(a_x/p,a_y)$ rotates at $\omega=\dot\gamma p/(1+p^2)$, $a_z$ is constant, and $T=2\pi(p+1/p)/|\dot\gamma|$.
Then $n(t+T/2)=R_z(\pi)n(t)$. From above, that reverses the arrow and returns the line. In space the line is back
only if $n_z=0$; otherwise the end lines are $\arccos|\cos2\theta|$ apart.

### 5.3 Results

**COMPUTED** (registered tests; two independent implementations).
- **The first projected turn is open in space.** Frames 43.54 to 75.68 give a line gap of **88.34°**, with
  block-bootstrap refits from 83.4° to 89.9°. It is open under every model tried (upright, tilted, two-camera joint,
  symmetry-breaking dynamics: 84° to 90°). The two implementations agree to $2\times10^{-5}$ degrees. After two
  projected turns the line is back to **1.90°**, and the arrow is restored.
- **The returns alternate, and the theorem says that is the observer.** The above camera's fixed-phase events
  alternate by **$+2.595\pm0.043$ frames** in their strong family. An upright camera on a Jeffery orbit gives 0. A
  fitted effective tilt of 1.78° reproduces it, and out of sample a tilt beat a symmetry-breaking body rotation at
  both lags.
- **The tilt is the chief ray.** A small object off the optical axis is seen along its chief ray. To first order
  that is an observer tilted by the ray's angle inside the fluid,
  $$\theta_f=\arcsin\!\big(\sin\theta_a/n\big),\qquad \theta_a=\arctan(r_{\rm sensor}/v),\qquad v=f(1+m).$$
  The particle sits 160 to 780 px off-centre, so the ray is **1.0° to 3.9°** off-axis. With the recorded optics,
  nothing fitted, and 675 combinations of the uncertain inputs, the forecast is **$+1.25$ to $+2.88$ frames**
  against **$+2.595$**, with the right sign. The free fit's "lean" matches it: 1.78° about an axis at 114°, against
  about 1.56° about 90°. Refraction's astigmatism is of order $\theta^2\approx0.005$.
- **The clock is favoured, not verified.** At the thesis's shear rate for this case ($3.64\ \mathrm{s^{-1}}$),
  Jeffery's period is 4.05 s (3.91 s at $p=0.60$). The fitted 63.81 frames is 4.25 s at 15 fps and 8.51 s at
  7.5 fps. Any whole-turn sampling alias would need $|\dot\gamma|\gtrsim109$ or $218\ \mathrm{s^{-1}}$. This is
  conditional on the capture's actual shear rate.
- **What is not explained.**
  - **The side camera.** Its large first values were noise ($|t|<0.8$ against a drift-aware error). A consistent
    alternation of about $+0.5$ frames remains (8 of 8 non-adjacent families, $p=0.008$, post hoc), and neither the
    optics nor any model produces it.
  - **The above weak family.** The optics give $-0.25$ to $+0.38$ frames against $+0.56$.
  - **The calibration grid** cannot see a lean this small: it has no flow reference, and the signal is far below
    its noise.

### 5.4 Failures kept as scored

- **The fitted-tilt size:** registered at ≥2°, measured 1.78°.
- **Side discriminator, version 1:** events with a near-zero coefficient. A design error; no power.
- **Version 2:** unresolved, because the side alternated too.
- **The joint model's side alternations:** failed for every model.
- **The side reality check:** unresolved, because an incomplete level inflated the pooled error. A design flaw.

### 5.5 What changes in *The shape comes back before the arrow does*

That note's open 3D question has an answer under Jeffery dynamics: **the first turn is an open path, not an odd
spatial return.** Its call to "put the observer in the equation" has a concrete term: the chief ray, already in the
film.

---

## 6. *By the Length of Its Ends*: odd phases, observer bias, and the cutoff's mirror

### 6.1 Parity in the end-length law

**PROVED** (in the draft).
- **The law:** for an end with phase $\delta(k)=\ell k-ck^3+O(k^5)$,
  $$k^2=\frac{\pi^2}{W^2}+\frac{2(c_{\rm in}+c_{\rm out})\pi^4}{W^5}+O(W^{-7}),\qquad W=Y+\ell_{\rm in}+\ell_{\rm out}.$$
  The phase is **odd** in $k$ (the sheet flip $k\mapsto-k$), so the first correction to the shifted law is at
  $W^{-5}$, not $W^{-4}$. Rule 1 applied to the phase.
- **On $\mathbb H^n$:** $\ell_n=\psi(1)-\psi(\alpha)$ and $c_n=(\psi''(1)-\psi''(\alpha))/6$, with
  $\alpha=(n-1)/2$. The disk gives $2\ln2$ and $4\zeta(3)\pi^4/W^5$.
- **The discretization is an observer.** A radius-linear basis carries a threshold lift of $3h^2/64$, **even** in
  $h$ because reversing the grid is a symmetry. More width never removes it; a log-envelope basis does.

### 6.2 The cutoff's mirror

**PROVED / COMPUTED** (registered, two amendments).
- **The question.** A plasma resonance is cut off at distance $a_\pm=\delta_Je^{-Y_\pm}$ on its two sides. Reflecting
  across the resonance swaps the arms, and it is a **local** symmetry: the frozen operator is the same on both sides,
  and the shared-cap matrix is swap-invariant.
- **The ends break it.** The outer intercepts differ: $y_{o,-}=-0.36276$ (axis) and $y_{o,+}=-0.43910$ (edge).
- **The mirror moves.** Each arm enters through its effective length $L_\pm=Y_\pm+y_{o,\pm}$, so the mirror sits at
  $$\varepsilon^*=y_{o,-}-y_{o,+}=0.07634,\qquad \varepsilon=Y_+-Y_-.$$
- **Pinned ends** (Amendment 26): the threshold's cusp is at **0.07606** against 0.07634, the slopes within 0.2%, all
  values within $10^{-5}$. The centred cutoff has a clear linear slope, as the rule says.
- **The shared cap first failed.** It was smooth, with a linear term at the centre, but the slope sign and the
  curvature were reversed. The cap's own asymmetry dominated.

**PROVED (the asymmetric cap).** Two P1 elements $[-a_-,0]$ and $[0,a_+]$ meet at one centre value. With
$\lambda_\pm=e^{\mp\varepsilon/4}$, eliminating the centre gives
$$
G(D,\varepsilon)=\Big[\tfrac{1-D}{3}+\tfrac12\Big]I-\frac{(2+D)^2}{12(1-D)(\lambda_-^2+\lambda_+^2)}\lambda\lambda^{\mathsf T}.
$$
At $\varepsilon=0$ this is the old cap exactly, with eigenvalues $3/16$ and $3/4$. Away from 0, swapping the arms
is the same as $\varepsilon\mapsto-\varepsilon$.

**COMPUTED, blind** (Amendment 27; forecasts committed before solving).

| | $m=101$, $Y=120$ | $m=98$, $Y=100$ |
| --- | --- | --- |
| shared values | $\le2.3\times10^{-6}$ | $\le4.7\times10^{-6}$ |
| shared curvature, forecast → mesh | $1.51625\to1.51624\ (\times10^{-5})$ | $2.56181\to2.56177$ |
| shared minimum | $0.02549\to0.02542$ | $0.02613\to0.02603$ |
| pinned cusp, $\varepsilon^*$ → mesh | $0.07634\to0.07615$ | $0.07820\to0.07791$ |

**The cap is part of the observer:** it is the rule I chose for how the two sides meet.

### 6.3 What changes in the paper

The certified results use centred cutoffs, and none of them change. The end lengths do more than shift a threshold:
**they locate a mirror.** A remark in the plasma section, with these two amendments as its record, would say so.

---

## 7. A pair of parametric resonators

**Model.** The Eichler–Zilberberg pair of coupled parametric resonators, at fixed drive (see §10). The slow flow
acts on four quadratures $a=(a_1,a_2)$. The channels are $c=(a_1+a_2)/\sqrt2$ (common) and
$d=(a_1-a_2)/\sqrt2$ (opposite).

**PROVED (symmetry).**
- **The pump half-turn** $P:a\mapsto-a$ is a symmetry of any parametric slow flow.
- **The exchange** $X$ is one for identical resonators.
- **Their product** $PX:(c,d)\mapsto(-c,d)$ is the **common channel's half-turn**.

If $f$ commutes with $PX$:
1. **The plane $c=0$ is invariant.**
2. **The common channel is odd in $c$:** amplified, never sourced.
3. **The opposite-phase state A is fixed,** and its Jacobian splits into blocks.
4. **Every route out of A has a mirror route of equal action** into the mirrored C.

The wake amplitude $|c|$ is the line, and which mirror it reaches is the arrow.

**COMPUTED** (registered; run on the reference implementation).
- **The symmetry is exact:** $P$, $X$ and $PX$ commute with the drift with zero measured residual over 1,000 probes.
- **Invariance and oddness** hold with zero residual.
- **The common-block rate at A** is $-0.0201406$, with off-block term $1.3\times10^{-17}$.
- **The mirror saddle** lands in A and in the mirrored C ($2.7\times10^{-11}$ and $4.1\times10^{-8}$).
- **The two routes' actions** are both **1764.05288958**.
- **The earlier bounded search** found zero held arrivals in every well, including both mirrors, over 28,668
  correlated segments.
- **Next:** a paired search over both mirrors is registered; an eight-epoch pilot found no arrivals.

---

## 8. GIGI

- **TRACK_MODE** reads projectors, so it is a line observer by design. It cannot split a tie between charges of
  different parity, which is correct behaviour. A `SYMMETRY` clause that accepts a commuting operator would let it
  split one (proposed, not built).
- **COMPARE_PATHS** compares routes regardless of timing. In the fixture it is the engine-level witness that the two
  half-periods are the same route, and that the second half of one observer is the first half of its mirror.
- **`tests/observer_symmetry.rs`** pins the theorem of §3.
- ***Reading the Curve* and *The Geometry of Sameness*.** The invariant reading $Q$ is "what we have in common". A
  chart that does not commute with the symmetry is a translator, and the selection rule prices the translator: first
  order, with a sign.

---

## 9. Ledger of registered tests

| Test | Prediction | Outcome |
| --- | --- | --- |
| half-turn splits Helike's tie | yes | **pass** (first run before registration; disclosed) |
| cubic coupling $\bar zv^2$ | present | **pass**; one Q2 gate failed at $x=-3$ |
| lower edge moves $\kappa\lvert a\rvert$ | $\kappa=c_A/\partial_x\Delta>0$ | **pass**, $6\times10^{-7}$ |
| upper edge softens | gap $2\lvert w\rvert a^2$ | **fail** on the $\sqrt2$ (partner missed); softening confirmed |
| every sector | edge speed and sharpness by charge | speed 13/13; sharpness 11 pass, 1 fail, 1 unresolved |
| top edge holder | sector 4 to $a=0.5$ | **fail**: sector 2 takes it |
| mop solid angle | roll equals swept solid angle | **pass**, $2\times10^{-9}$ |
| mop gyroscope | wrist pays the twist | registered; not yet recorded |
| Jeffery first turn | open | **pass**, 88.34° |
| camera tilt | ≥2°, explains alternation | size **fail** (1.78°); alternation **pass** |
| grid sees the lean | no | **pass** (it cannot) |
| side discriminators, v1/v2 | observer-specific | **unresolved** (v1 no power; v2 side alternates) |
| joint two-camera model | tilts beat dynamics; all four alternations | out-of-sample **pass**; alternations **fail** |
| side reality | noise | **unresolved** (design flaw); post hoc: large values noise |
| optics forward model | chief ray suffices (above) | **pass**; side ruled out |
| resonator symmetry | $PX$ exact, mirror routes equal | **pass** |
| cutoff mirror, pinned | cusp at $\varepsilon^*$ | **pass** |
| cutoff mirror, shared | maximum near $\varepsilon^*$ | **fail**, cap asymmetry dominates |
| asymmetric cap, blind | forecast tables | **pass**, every gate, two configurations |

---

## 10. Credits and citations

### Data and implementations used here

- **The spheroid recordings.** D. Di Giusto, L. Bergougnoux and É. Guazzelli, *Orientation of flat bodies of
  revolution in shear flows at low Reynolds number*, J. Fluid Mech. **1017** (2025) A41,
  [doi:10.1017/jfm.2025.10421](https://doi.org/10.1017/jfm.2025.10421).
  - **What this note used:** the full-frame above and side films of an ELL06 run at $Re_p=0.02$, their two
    measurement tables and the calibration photographs. Dr. Davide Di Giusto supplied them privately for review.
    Only derived numbers appear here; no footage, images or tables are reproduced.
  - **The public clips** of the earlier note: the authors' deposit
    [ddg93/LeRing_JFM_experiments](https://huggingface.co/datasets/ddg93/LeRing_JFM_experiments) on Hugging Face,
    pinned at revision `95e8b244330ed81db4b37be5c242706c6f2ea080`, CC BY 4.0.
- **Experimental methods, shear rates and optics.** D. Di Giusto, *Dynamics of fibres in viscous and turbulent
  flows: an experimental and numerical study*, PhD thesis, Università degli Studi di Udine and Aix-Marseille
  Université (cotutelle, 2023). This source gave:
  - the cell's shear rates, Table 2.2;
  - the ELL06 example at $Re_p=0.02$, with $\dot\gamma=3.64\ \mathrm{s^{-1}}$ and $\mu=1.2$ Pa·s;
  - the cameras and the 55 mm optics, §2.1.5.
- **Small-inertia comparison.** D. Di Giusto, L. Bergougnoux, C. Marchioli and É. Guazzelli, *Influence of small
  inertia on Jeffery orbits*, J. Fluid Mech. **979** (2024) A42,
  [doi:10.1017/jfm.2023.1007](https://doi.org/10.1017/jfm.2023.1007); corrigendum
  [doi:10.1017/jfm.2025.10815](https://doi.org/10.1017/jfm.2025.10815).
- **The resonator model and reference implementation.** A. Eichler and O. Zilberberg, *Classical and Quantum
  Parametric Phenomena*, Oxford Graduate Texts (Oxford University Press, 2023), ISBN 978-0-19-286270-9.
  - **What this note used:** the coupled parametric-resonator model and its simulator, from a reference
    implementation supplied privately by Dr. Alexander Eichler. Only derived numbers appear here; no code or
    trajectories are reproduced.

### Mathematics and physics this note rests on

- **Jeffery's orbits:** G. B. Jeffery, *The motion of ellipsoidal particles immersed in a viscous fluid*,
  Proc. R. Soc. Lond. A **102** (1922) 161–179, [doi:10.1098/rspa.1922.0078](https://doi.org/10.1098/rspa.1922.0078).
- **Curie's symmetry principle:** P. Curie, *Sur la symétrie dans les phénomènes physiques, symétrie d'un champ
  électrique et d'un champ magnétique*, J. Phys. Théor. Appl. **3** (1894) 393–415,
  [doi:10.1051/jphystap:018940030039300](https://doi.org/10.1051/jphystap:018940030039300).
- **Level crossings:** J. von Neumann and E. Wigner, *Über das Verhalten von Eigenwerten bei adiabatischen
  Prozessen*, Phys. Z. **30** (1929) 467–470.
- **Geometric phase:** M. V. Berry, *Quantal phase factors accompanying adiabatic changes*, Proc. R. Soc. Lond. A
  **392** (1984) 45–57, [doi:10.1098/rspa.1984.0023](https://doi.org/10.1098/rspa.1984.0023).
- **Holonomy of shape loops:** A. Shapere and F. Wilczek, *Geometry of self-propulsion at low Reynolds number*,
  J. Fluid Mech. **198** (1989) 557–585, [doi:10.1017/S002211208900025X](https://doi.org/10.1017/S002211208900025X).
- **Lifting, covers and monodromy:** A. Hatcher, *Algebraic Topology* (Cambridge University Press, 2002), §1.3.
- **The chief ray and refraction at a plane interface:** M. Born and E. Wolf, *Principles of Optics*, 7th ed.
  (Cambridge University Press, 1999).
- **The hyperbolic end-length constants** build on:
  - S. Park, *Effective angular asymptotics and the sharp $D^{-3}$ horoconvex gap scale*, preprint (June 2026),
    [arXiv:2606.10416](https://arxiv.org/abs/2606.10416v1), which gives the zero-energy length, the shifted-radius
    law and the Gamma-ratio phase;
  - A. Kristály, *New features of the first eigenvalue on negatively curved spaces*, Adv. Calc. Var. **15** (2022)
    475–495, [doi:10.1515/acv-2019-0103](https://doi.org/10.1515/acv-2019-0103);
  - J.-P. Anker and V. Pierfelice, *Wave and Klein–Gordon equations on hyperbolic spaces*, Anal. PDE **7** (2014)
    953–995, [doi:10.2140/apde.2014.7.953](https://doi.org/10.2140/apde.2014.7.953).
- **The plasma model's pressure term:** W. A. Newcomb, *Hydromagnetic stability of a diffuse linear pinch*,
  Ann. Phys. **10** (1960) 232–267.
- **GIGI's COMPARE_PATHS:** T. Eiter and H. Mannila, *Computing discrete Fréchet distance*, Technical Report
  CD-TR 94/64, Christian Doppler Laboratory for Expert Systems, TU Wien (1994).
- **GIGI's TRACK_MODE:** Å. Björck and G. H. Golub, *Numerical methods for computing angles between linear
  subspaces*, Math. Comp. **27** (1973) 579–594,
  [doi:10.1090/S0025-5718-1973-0348991-3](https://doi.org/10.1090/S0025-5718-1973-0348991-3).

### My own work referred to

- B. R. Davis, *By Enough, But Not Too Much* (2026), [doi:10.5281/zenodo.24472820](https://doi.org/10.5281/zenodo.24472820);
  [companion page](https://www.davisgeometric.com/research/papers/by-enough.html).
- B. R. Davis, *The Six Shapes of the Small Room* (2026),
  [doi:10.5281/zenodo.24658553](https://doi.org/10.5281/zenodo.24658553).
- B. R. Davis, *The Floor Theorem*, [davisgeometric.com/research/papers/floor-theorem](https://www.davisgeometric.com/research/papers/floor-theorem).
- B. R. Davis, *Three Ways Across a Turn*, [davisgeometric.com/research/papers/three-ways](https://www.davisgeometric.com/research/papers/three-ways).
- B. R. Davis, *Reading the Curve, Not Counting the Points*, [davisgeometric.com/notebook/reading-the-curve](https://www.davisgeometric.com/notebook/reading-the-curve).
- B. R. Davis, *The geometry of sameness and coordinate translators*,
  [docs/research/coordinate-translations-and-sameness.md](coordinate-translations-and-sameness.md).
- B. R. Davis, *By the Length of Its Ends*, draft in preparation (2026).
- This day's notes:
  - [The shape comes back before the arrow does](the-shape-comes-back-2026-12-02.md);
  - [The arrow has charge one](the-arrow-has-charge-one-2026-12-02.md);
  - [A symmetry the observer breaks](a-symmetry-the-observer-breaks-2026-12-02.md);
  - [The mop does not come back the same way](the-mop-does-not-come-back-the-same-way-2026-12-02.md);
  - the registered edge tests listed in the [research index](README.md).

## 11. Open

- **An independent spheroid recording,** ideally with one camera deliberately moved. It would test the alternation's
  linear, signed dependence on the observer, and settle the side camera's half frame.
- **The mop gyroscope recordings.**
- **The paired resonator search,** with two independent executions.
- **A mesh-free certificate of the cutoff mirror.**
- **A `SYMMETRY` clause for TRACK_MODE.**

## Receipts

- **Public, in GIGI:**
  - `research/charge-parity-20261202/` for the half-turn, cubic, edge, upper-edge and sector scripts and JSON
    receipts.
  - `research/mop-holonomy-20261202/` and `research/mop-gyro-20261202/`.
  - `tests/observer_symmetry.rs`.
  - The dated notes of 2 December in `docs/research/`.
- **Private,** in derived form only above: the spheroid analyses, the resonator parity checks, and the end-length
  amendments 26 and 27. They are available for review on request.
