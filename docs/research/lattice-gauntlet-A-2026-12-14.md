# A lattice that has to earn the smooth answer: gauntlet A

Bee Rosa Davis · 14 December 2026 · Research note with a draft spec.

**Status.** Every prediction in the spec below was fixed before any lattice Hessian was built, and before I read the
results of Square 3 ([the gauge observer on the lattice](the-gauge-observer-on-the-lattice-prereg-2026-12-02.md)).
The spec stays a draft until I have reviewed it. Any change before the measurement runs will be a numbered amendment,
and the results will be a separate note.

## In plain words

**What a lattice does.**
- A lattice replaces a smooth space, here the 3-sphere, with finitely many points and links. On it you can compute
  things the smooth theory cannot hand you in closed form.
- A lattice can also mislead in a way that looks right. It can invent a low mode the smooth theory does not have, or put
  two modes in the wrong order, and a plot of the spectrum will not show it.

**The test.**
- So before I trust a lattice on the hard case, I want it to pass a test where the smooth answers are exact. The hard
  case is the squashed Berger spheres, where Helike lives and where the smooth theory has a certified tie.
- Symmetry gives the test its teeth. The 600-cell's symmetry group sorts the lattice's modes into 81 labelled rooms, and
  the smooth theory says which room each smooth mode must land in.
- A lattice mode in the wrong room is exposed on sight, however good its value looks.
- The right room is not yet the right mode: a room can hold several lattice modes. To name a mode, I map the smooth
  mode onto the links and measure its overlap with the lattice's eigenspaces (Amendment 1).
- Near a tie, where the lattice cannot resolve the order, the honest answer is "unresolved", not a winner.

**The first surprise came from the mathematics alone.**
- On the round sphere, the breathing mode (the direction in which the whole field grows or shrinks along the family)
  has eigenvalue $4-24s(1-s)$. That I prove, in three lines below. That it is the lowest mode is computed, not
  proved: it holds in every sector I computed ($j\le8$, at the sampled $s$), with Helike above it. Excluding the
  sectors I left out needs a bound I do not have yet.
- Square 3 found a lowest gauge-blind mode on the 600-cell and called it a lattice Helike. The labels say that mode
  should be the breathing mode, sitting in a different room from Helike's.
- I have not looked at Square 3's results, so the measurement decides.

## Why I am doing this now

**The bigger Sudoku square.** My work has two halves that do not yet talk to each other:
- **The numerical half:** the lattice. *Reading the Curve* gave a force that converges, and the Davis–Wilson force
  became variational under M1.
- **The spectral half:** *Floor*, *By Enough*, *What the Gauge Cannot Reach* and *When the Symmetry Yields*. These
  separate three things a plot can make look like one: whether the twist exists, whether it wins, and whether a rival
  survives once the gauge directions are removed.

Each half has its own certificates, and the bridge between them is missing. The question underneath is this: can I build
a lattice that gets the same physical answer as the smooth theory, and prove when I can trust it? Another isolated
certificate would not answer it.

**The smooth theory is now strong enough to be the test.** The twist is exact, the floor is proved on a domain, and the
tie of *When the Symmetry Yields* is certified, gap included. So the lattice has to earn the answer instead of looking
right.

**The test has to be on the Hessian itself.** *Reading the Curve* already showed that a better force is not
automatically a better Hessian.

**Why the round sphere comes first.**
- There, both sides are exact.
- The 600-cell is the 3-sphere's own regular lattice, with the largest symmetry group a lattice of it can have.
- Square 3 has already built it.

If the method cannot tell the right mode from a look-alike here, it will not do better on a squashed sphere.

## Order of work

1. **Exact predictions:** symmetry content, two smooth closed forms and one exact lattice curve. That is the draft spec
   below.
2. **One measurement:** the lattice Hessian and slice at $s\in\{0,0.2,0.35,0.5,0.65,0.8\}$. The point $s=0$ sets the scale
   and the resolution, and is used for nothing else.
3. **Then the proof** (stage D).

The content predictions cannot be tuned to data. The convergence order is known from theory, but its constant is not, so
a measurement has to fix the resolution before any ordering claim can be scored.

## The draft spec

### 1. The smooth object

All of this is from *By Enough* (§2–3) unless marked.

- $S^3=SU(2)$ has the left-invariant frame $e_a$ with $[e_a,e_b]=2\epsilon_{abc}e_c$, the coframe $\hat\theta^a$, and
  here the round metric, $t=1$. A field is $A=\sum_iM_i\hat\theta^i$ with $M_i$ constant in $\mathfrak{su}(2)$, and
  $[\tau_a,\tau_b]=\epsilon_{abc}\tau_c$.
- **The family** $A=s\theta$ is $x=y=2s$ at $t=1$, so $M_i=2s\,\tau_i$. Its curvature is
  $F_{ij}=4s(s-1)\,\epsilon_{ijk}\tau_k$ ($B=4s(s-1)$).
- **The operators.**
  - $Q(b)=\sum_{i<j}\lVert D_{ij}b\rVert^2+2\langle F_{ij},[b_i,b_j]\rangle$, with
    $D_{ij}b=\hat e_ib_j-\hat e_jb_i+[M_i,b_j]-[M_j,b_i]-\sum_kc_{ij}^{\,k}b_k$.
  - $H$ is the operator of $Q$ against $\sum_i\lVert b_i\rVert^2$.
  - $G\xi=(\hat e_i\xi+[M_i,\xi])_i$, and the slice is $H$ on $\ker G^*$.
- **Sector $j$.** $b_i\in V_j\otimes\mathfrak{su}(2)$, and the frame fields act on $V_j$ by $\rho_a$.
- **The twist** (*By Enough*, "The twist is exact" and "The closed form"; PROVED).
  - $b=f(\hat\theta^1+i\hat\theta^2)\otimes(\tau_1+i\tau_2)$, with $f$ the top weight of $V_j$. It is gauge-orthogonal.
  - $\lambda=(x+(j+2)/\sqrt t)^2+2\sqrt t\,x-y^2$. At $t=1$, $x=y=2s$ this is
    $$\lambda_j(s)=(j+2s+2)^2+4s(1-s).$$

### 2. Symmetry

**Lemma 1 (left).** For every member of the family and every $t$, each left translation $L_k$ commutes with $H$ and $G$.

*Proof.*
1. $\hat\theta^i$ is left-invariant and $M_i$ is constant, so $L_k^*A=A$.
2. The frame fields $\hat e_i$ are left-invariant vector fields. They generate right translations, which commute with
   left translations.
3. $Q$, the mass and $G$ are built from $A$, $\hat e_i$ and the metric, all left-invariant. $\square$

*Consequence.* Sections in sector $j$ are $V_j^{\rm left}\otimes[V_j\otimes\text{frame}\otimes\text{colour}]$, and $H$
acts only on the bracket. An eigenvalue of multiplicity $k$ in the $9(j+1)\times9(j+1)$ block has $L^2$ multiplicity
$k(j+1)$.

**Lemma 2 (right, at $t=1$ on $A=s\theta$).** For $k\in SU(2)$, right translation $R_k(g)=gk^{-1}$ combined with the
constant gauge rotation $\mathrm{Ad}(k)$ commutes with $H$ and $G$.

*Proof.*
1. $R_k^*\theta=(gk^{-1})^{-1}d(gk^{-1})=k\theta k^{-1}=\mathrm{Ad}(k)\theta$, so $R_k^*(s\theta)=\mathrm{Ad}(k)(s\theta)$:
   a constant gauge transformation.
2. Constant gauge transformations preserve $Q$ and the mass, and conjugate $G$.
3. At $t=1$ the metric is bi-invariant, so $R_k$ is an isometry.
4. So the combined map preserves $A$, the metric, $Q$, the mass and the gauge orbits. $\square$

*Check* (computed, `smooth_round.py`). Of the eight sign choices, exactly one, $(+,+,+)$, makes the generators
$T_a=L^{\rm frame}_a+L^{\rm colour}_a+J^{\rm right}_a$ commute with $H$ to $10^{-12}$ relative and intertwine $G$ with
its gauge-parameter version.

### 3. Sectors, right spin and gauge-blindness

**Proposition 3.** In sector $j$, the bracket $V_j\otimes\text{frame}\otimes\text{colour}$ splits under the right action
into spins $r\in\{j/2-2,\dots,j/2+2\}$. The multiplicity is
$m_j(r)=\#\{c\in\{0,1,2\}:|j/2-c|\le r\le j/2+c\}$. Gauge parameters $V_j\otimes\text{colour}$ carry
$r\in\{|j/2-1|,\dots,j/2+1\}$. Hence:
- **(a)** $H$ is block-diagonal in $r$, with blocks of size $m_j(r)\le3$. Each eigenvalue of such a block has $L^2$
  multiplicity $(j+1)(2r+1)$.
- **(b)** $r=j/2\pm2$ never meets the gauge.
- **(c)** $r=j/2+2$ occurs once, and that state is the twist.

*Proof.*
1. By Clebsch–Gordan, $\text{frame}\otimes\text{colour}=V_2\otimes V_2=V_0\oplus V_2\oplus V_4$, with spins $c=0,1,2$.
2. Tensoring with $V_j$ (spin $j/2$) adds spins $|j/2-c|,\dots,j/2+c$. For gauge parameters, colour is $V_2$ alone.
3. $G$ intertwines the right actions (Lemma 2), so it maps the spin-$r$ part of gauge parameters into the spin-$r$ part of
   fields, and nothing else. This gives (a) and (b).
4. For (c): the top spin $j/2+2$ arises only from $c=2$, and only once. The twist has right weight $j/2+2$, which is its
   charge $l+2$ in *By Enough*. $\square$

### 4. Two closed forms

- **The twist in sector 0:** $\lambda_0(s)=12s+4$ (from §1).

**Proposition 4 (the breathing mode; PROVED).** The direction of the family, $b_i=\tau_i$ (sector 0, $r=0$), has
eigenvalue $\lambda_{\rm br}(s)=4-24s(1-s)$.

*Proof.*
1. $b$ is constant, so the $\hat e$ terms vanish. With $M_i=2s\tau_i$ and $c_{ij}^{\,k}=2\epsilon_{ijk}$ at $t=1$:
   $[M_i,b_j]-[M_j,b_i]=2s([\tau_i,\tau_j]-[\tau_j,\tau_i])=4s\,\epsilon_{ijk}\tau_k$ and
   $\sum_kc_{ij}^{\,k}b_k=2\epsilon_{ijk}\tau_k$. So $D_{ij}b=(4s-2)\,\epsilon_{ijk}\tau_k$.
2. $F_{ij}=4s(s-1)\epsilon_{ijk}\tau_k$ and $[b_i,b_j]=\epsilon_{ijk}\tau_k$, so $2\langle F_{ij},[b_i,b_j]\rangle=8s(s-1)\lVert\tau\rVert^2$.
3. Summing the three pairs: $Q(b)=3\lVert\tau\rVert^2\big((4s-2)^2+8s(s-1)\big)=3\lVert\tau\rVert^2(24s^2-24s+4)$.
4. $\lVert b\rVert^2=3\lVert\tau\rVert^2$.
5. The block $(0,0)$ is one-dimensional ($m_0(0)=1$) and gauge-blind (Proposition 3). So
   $\lambda_{\rm br}=Q(b)/\lVert b\rVert^2=4-24s(1-s)$. $\square$

It is negative exactly for $s\in\big(\tfrac{1-1/\sqrt3}2,\tfrac{1+1/\sqrt3}2\big)=(0.21132\ldots,0.78867\ldots)$, with
minimum $-2$ at $s=\tfrac12$. There the field is the Levi-Civita field, a saddle along the family. *Check* (computed):
the builder's $(0,0)$ eigenvalue equals the formula to 12 decimals at all five $s$.

**Corollary 5 (the smooth floor at $t=1$; computed for $j\le8$).**
- At every $s$ in the grid, the lowest slice cluster is the breathing mode.
- Helike in sector 0 sits at $12s+4$, above it, and is not the floor.

That the larger sectors stay higher is checked only to $j\le8$ (Table 1). This agrees with *By Enough*: at $t=1$ the
family has $x=2s>0$, where Helike is provably not the floor of every sector.

### 5. The lattice and its content

**Square 3's lattice, restated.**
- **Vertices:** $2I$.
- **Links:** $\{g,gh\}$ with $h\in N$: 12 elements of real part $\varphi/2$, each a rotation by $\pi/5$.
- **Action:** Wilson's, on the 1,200 triangles.
- **Background:** $U_{g\to gh}=h^s$.
- **Symmetry:** $\Gamma=2I\times2I$, acting by $g\mapsto agb^{-1}$ with colour rotated by $\mathrm{Ad}(b)$.
- **Coordinates:** $H$ in $U_e\mapsto e^{X_e}U_e$, and $(G\theta)_{xy}=\theta_x-\mathrm{Ad}(U_{xy})\theta_y$.

**Proposition 6 (content; exact characters, `lattice_content.py`).**
- **Multiplicities.** The multiplicity of each irreducible pair $\rho_L\boxtimes\rho_R$ in link fields and in gauge
  parameters is in `lattice_content.json`.
- **The gauge-blind part has dimension 298.** Square 3 reports 298, found by a different method.
- **Copies of the sectors used below:**

  | Pair | Link copies | Gauge copies | Status |
  |---|---|---|---|
  | $1\boxtimes1$ | 1 | 0 | gauge-blind |
  | $1\boxtimes5$, $5\boxtimes1$ | 2 each | 0 | gauge-blind |
  | $2\boxtimes6$, $6\boxtimes2$ | 3 each | 0 | gauge-blind |
  | $3\boxtimes3$ | 4 | 1 | meets gauge |
  | $2\boxtimes2$ | 2 | 1 | meets gauge |
  | $2\boxtimes4s$, $4s\boxtimes2$ | 3 each | 1 | meets gauge |
  | $4s\boxtimes4s$ | 5 | 1 | meets gauge |

- **At $s=0$** the constant gauge parameters lie in $\ker G$ on both sides, the residual symmetry of the trivial
  background, so there the slice keeps the $1\boxtimes3$ copy. For $s>0$, $G$ is injective on each component, and slice
  copies = link copies − gauge copies.

**The correspondence rule.**
- A smooth cluster $(j,r)$ must appear on the lattice inside the $\Gamma$-content $\mathrm{Res}\,V_j\boxtimes\mathrm{Res}\,V_{2r}$.
  This is Lemmas 1 and 2 restricted to $2I\times2I$; the branching is in Table 2.
- A component with $c$ slice copies holds $c$ lattice eigenvalues.
- Lattice eigenvalues with no smooth partner below the cut are aliases of high sectors. For example, $1\boxtimes5$ also
  receives sectors $j\ge12$.

### 6. An exact lattice prediction: the breathing curve

**Proposition 7 (PROVED).** On the 600-cell, the lattice slice eigenvalue in $1\boxtimes1$ is
$\lambda^{\rm lat}_{\rm br}(s)=S''(s)/\lVert v\rVert^2$. Here $v_e=\log h_e$ and
$S(s)=\sum_\triangle\big(1-\tfrac12\operatorname{Re}\operatorname{tr}U_\triangle(s)\big)$.

*Proof.*
1. $1\boxtimes1$ has one link copy and no gauge copy (Proposition 6), so the slice's $1\boxtimes1$ part is
   one-dimensional.
2. $v$ is $\Gamma$-invariant. Under $(a,b)$ the link $g\to gh$ goes to $agb^{-1}\to agb^{-1}(bhb^{-1})$, with colour
   rotated by $\mathrm{Ad}(b)$, and $\log(bhb^{-1})=\mathrm{Ad}(b)\log h$. So $v\in1\boxtimes1$, and its Rayleigh
   quotient is the eigenvalue.
3. In the coordinates $U_e\mapsto e^{X_e}U_e$, the curve $\varepsilon\mapsto e^{\varepsilon v}U(s)$ is
   $U_e=h_e^{\,s+\varepsilon}$, because $\log h_e$ commutes with $h_e^s$. So $\langle v,Hv\rangle=S''(s)$.
4. $\lVert v\rVert^2$ does not depend on $s$. $\square$

**Consequences** (Table 3, 40-digit arithmetic).
- $\lambda^{\rm lat}_{\rm br}(s)/\lambda^{\rm lat}_{\rm br}(0)=S''(s)/S''(0)$.
- It is positive at $s=0.2$ and $0.8$, and negative at $0.35$, $0.5$ and $0.65$.
- It is symmetric under $s\leftrightarrow1-s$ to $4\times10^{-38}$.
- The lattice changes sign at $0.21452$; the smooth curve does at $0.21132$.

### 7. Gates

Scored by the measurement; failures are kept.

**Setup.**
- $s\in\{0,0.2,0.35,0.5,0.65,0.8\}$, on Square 3's construction. It is built afresh in `lattice_measure.py`, fixed before
  the run, using Square 3's definitions above.
- **Scale:** $c=4/\lambda^{\rm lat}_{\rm br}(0)$, since the smooth $\lambda_{\rm br}(0)=4$.
- **Matching:** within each content, smooth clusters (Table 1, $j\le8$) and lattice slice eigenvalues are paired in
  ascending order.
- **Resolution:** $\delta:=\max|c\,\lambda^{\rm lat}-\lambda^{\rm smooth}|$ over the pairs at $s=0$ with smooth value
  $\le9$. It is measured, not predicted.

**The gates.**
- **G0 (controls).** Failures here are coding errors, fixed before scoring.
  - (a) $\lVert[H,R(\gamma)]\rVert$ and $\lVert R(\gamma)G-GR(\gamma)\rVert\le10^{-11}$ for generators of $\Gamma$.
  - (b) The $1\boxtimes1$ eigenvalue equals $S''(s)/\lVert v\rVert^2$ to $10^{-8}$ relative, at every $s$.
  - (c) The multiplicities found by class-sum projection equal Proposition 6.
- **G1 (the floor).**
  - *Prediction:* at $s\in\{0.2,0.35,0.5,0.65,0.8\}$ the lattice slice floor lies in $1\boxtimes1$, with sign $+$ at
    $0.2$ and $0.8$ and $-$ at $0.35$, $0.5$ and $0.65$.
  - *If it passes:* Square 3's gauge-blind floor is the breathing mode, not Helike.
- **G2 (Helike's room).** Let $\mu(s)$ be the lower of the two lattice eigenvalues in $1\boxtimes5$.
  - (a) $\mu$ is gauge-blind: $\lVert G^*v\rVert\le10^{-12}$.
  - (b) $c\,\mu(s)$ increases with $s$ across the grid, as $4+12s$ does.
  - (c) $\mu(s)$ is never the floor.
- **G3 (no bogus low modes).** At each $s>0$:
  - every lattice slice eigenvalue with $c\lambda\le9$ lies in a content that hosts a smooth cluster of value
    $\le9+\delta$ at that $s$;
  - no content holds more such eigenvalues than it has smooth clusters within $\pm\delta$ of them.
- **G4 (left–right mirror).** The lattice slice spectra at $s$ and $1-s$ are equal to $10^{-10}$ relative, with every
  $\rho_L\boxtimes\rho_R$ exchanged for $\rho_R\boxtimes\rho_L$.
- **G5 (ordering where resolved, brackets where not).**
  - Take the lowest eight smooth clusters at each $s$ and their matched lattice eigenvalues.
  - For every pair whose smooth separation exceeds $2\delta$, the lattice orders them the same way.
  - Pairs within $2\delta$ are reported as unresolved brackets and are not scored.

**Reported, not gated.**
- $\delta$ itself.
- The ratio of the lattice breathing curve to the smooth one.
- The higher $1\boxtimes5$ eigenvalue (an alias).
- A proof of $S(s)=S(1-s)$ (Square 3's open item).

### 8. What the outcomes would mean

- **G1 passes.** The lattice recognises which gauge-blind mode is the floor, by symmetry content. Square 3 could not apply
  that test, because it had no smooth partner to compare with.
- **G1 fails with the floor in $1\boxtimes5$.** The lattice puts Helike lowest where the smooth theory provably does not:
  a coarse-lattice artifact, exactly the false positive the bridge must rule out.
- **G3 fails.** That is a bogus low mode on the 600-cell, and the first concrete target for the compatible discretization
  of stage B.
- **G5.** It tells how much of the low spectrum's order the 600-cell resolves, which sets the refinement stage B needs.

### 9. Next stages

- **B: refinements of the 600-cell.** Subdivide the edges and project to $S^3$, with Whitney-form weights (a compatible
  discretization), all $\Gamma$-invariant. The same gates apply at each refinement; the predicted eigenvalue convergence
  order is $h^2$ (lowest-order Whitney forms).
- **C: Berger $t\neq1$.** Only the left $2I$ and a right $\mathbb Z_{10}$ survive, if the long axis is a five-fold axis of
  $2I$. The predictions then carry the charge $q$ mod 10.
- **D: the proof.** Two routes:
  - spectral correctness on the gauge-orthogonal slice, through commuting projections and discrete compactness, with
    explicit constants;
  - or a-posteriori, with Lehmann–Goerisch enclosures built from the lattice's eigenpairs.

### Receipts

- **Scripts and receipts:** `research/lattice-bridge-20261214/`: `smooth_round.py` → `smooth_round.json`;
  `lattice_content.py` → `lattice_content.json`; `breathing_exact.py` → `breathing_exact.json`.
- **Tables:** the tables below are generated from those receipts (`tables.md`); no number in them is retyped.

This registration will not change. Amendments are numbered.

## Amendment 1 (14 December 2026, after review, before any lattice computation)

**Why.** A review of the draft found three problems. Nothing had been computed, so these changes replace the matching
parts of the spec; the original text stays above for the record. With this amendment, the spec is final for the
measurement.
- Some gates can find the right symmetry class but credit the wrong mode.
- The flat calibration is not an error bound away from the flat field.
- One copy count was wrong.

### A1. Rooms are not modes

**G2 becomes a symmetry-class check.**
- $1\boxtimes5$ holds gauge-blind lattice eigenvalues at every $s$ (exact, by the selection rule).
- Its lower eigenvalue is reported, but it is no longer credited as Helike.

**G5's within-class matching is dropped.**
- Sorting both lists before matching makes any within-class ordering true by construction, so it cannot detect a swap of
  identities.
- G5 now compares only clusters that lie in different classes.

**The identification bridge, exact in sector 0.**
- Take a field $b=\sum_ib_i\hat\theta^i$ with constant $b_i$ (sector $j=0$). Along the link path $x\exp(\tau Y)$, with
  $Y=\log h$, the connection has the constant generator $sY+\varepsilon\,b(Y)$, where $b(Y)=\sum_iY^ib_i$.
- So the link variable is exactly $\exp(sY+\varepsilon b(Y))$. In the coordinates $U\mapsto e^XU$, the image of $b$ is
  $$X_e=\int_0^1\mathrm{Ad}\big(h_e^{\,s\tau}\big)\,b(Y_e)\,d\tau ,$$
  with no ordering ambiguity.
- The breathing direction $b_i=\tau_i$ maps to $v_e=\log h_e$, as in Proposition 7.
- The twist subspace ($j=0$, $r=2$: $b_i=\sum_aS_{ia}\tau_a$ with $S$ symmetric and traceless, five real dimensions) maps
  into $1\boxtimes5$, which is gauge-blind, so its slice projection is itself.
- The $1\boxtimes5$ component is (a two-dimensional multiplicity space) $\otimes$ (the irrep). The mapped twist is a line in
  that multiplicity space, and so are the two lattice eigenspaces. The fractions
  $\omega_{\rm low}(s)+\omega_{\rm high}(s)=1$ are the squared cosines between the twist line and the two eigenlines.

**G2′ (registered).**
- The twist's lattice partner is the eigenspace with the larger fraction, provided that fraction is at least $0.75$.
  Otherwise the result is reported as mixed and not credited.
- *Prediction:* at every $s$ in the grid, the partner is the lower eigenspace of $1\boxtimes5$, and its eigenvalue times
  $c$ increases with $s$, as $4+12s$ does.
- The fractions are reported.

### A2. The flat calibration is a benchmark, not a bound

- **$\delta$ is a benchmark tolerance only.** It is measured at $s=0$ and used for $s>0$. It does not certify that an
  unmatched low mode is spurious, nor that a pair is resolved.
- **G3 and G5 are reported as benchmark outcomes,** with the number of pairs actually scored.
- **The opening now separates proved from computed.** The breathing eigenvalue is proved exactly. That it is the lowest
  mode is computed, for sectors $j\le8$ at the sampled $s$. A full low-mode exclusion needs a bound on the omitted
  sectors; that bound is an open item of stage D.

### A3. Copies and ranks

- **At $s=0$.** The constant gauge parameters ($1\boxtimes3$) lie in $\ker G$, so the slice keeps the $1\boxtimes3$ link
  copy. Table 1 listed 0 there; it now lists 1, marked †.
- **At $s=1$.** $G$ is not injective there either. The background $U_{x\to xh}=h=x^{-1}(xh)$ is pure gauge, and
  $\theta_x=\mathrm{Ad}(x^{-1})c$ is covariantly constant.
- **G0(d), the rank condition I will verify.** For the interior: $\operatorname{rank}G=360$ at every
  $s\in\{0.2,0.35,0.5,0.65,0.8\}$, that is, no nonzero gauge parameter satisfies $\theta_x=\mathrm{Ad}(U_{xy})\theta_y$ on
  every link. At $s=0$: $\operatorname{rank}G=357$. "Slice copies = link copies − gauge copies" is used only where the
  condition holds.

### A4. The mirror, proved

This proof came from the review.

**Proposition 8 (the mirror; PROVED).** Let $\iota(g)=g^{-1}$ and $\Omega(g)=g$. For every link $x\to y=xh$,
$$U_s(\iota x,\iota y)=(xh^{-1}x^{-1})^s=xh^{-s}x^{-1}=x\,U_{1-s}(x,y)\,y^{-1}.$$

*Proof.*
1. $\iota$ sends the link $\{x,xh\}$ to $\{x^{-1},h^{-1}x^{-1}\}=\{x^{-1},x^{-1}(xh^{-1}x^{-1})\}$. Since $N$ is closed
   under inversion and conjugation, $xh^{-1}x^{-1}\in N$. So $\iota$ permutes the links, and with them the triangles.
2. The background on the image link is $(xh^{-1}x^{-1})^s=xh^{-s}x^{-1}$, because conjugation commutes with powers along a
   one-parameter subgroup.
3. $x\,U_{1-s}(x,xh)\,(xh)^{-1}=xh^{1-s}h^{-1}x^{-1}=xh^{-s}x^{-1}$. So $\iota^*U_s$ is the gauge transform of $U_{1-s}$ by
   $\Omega$.
4. Wilson's action is gauge invariant and $\iota$ permutes the triangles, so $S(s)=S(1-s)$. This proves what Table 3
   shows to $4\times10^{-38}$.
5. With the uniform link inner product, $\Phi:X\mapsto\mathrm{Ad}(\Omega)\,\iota^*X$ is an isometry of link fields. It
   carries $H_s$ to $H_{1-s}$ and $G_s$ to $G_{1-s}$, with the matching isometry on gauge parameters. So it carries the
   slice at $s$ to the slice at $1-s$, and the two slice spectra are equal.
6. $\iota(agb^{-1})=bg^{-1}a^{-1}$: inversion turns the left action into the right action. So $\Phi$ exchanges
   $\rho_L\boxtimes\rho_R$ with $\rho_R\boxtimes\rho_L$. $\square$

**G4 becomes control G0(e).** The lattice slice spectra at $s$ and $1-s$ must agree to $10^{-10}$, with the labels
exchanged. It now tests the implementation of an exact identity; it is no longer a prediction.

### A5. What is scored, after this amendment

- **Gated predictions:**
  - G1: the floor lies in $1\boxtimes1$, with the registered signs;
  - G2′: the twist is identified by overlap, its partner is the lower $1\boxtimes5$ eigenspace, and it rises with $s$.
- **Controls:** G0(a)–(e).
- **Benchmark outcomes,** reported with counts: G2 (the class check), G3, and G5 (between classes only).

#### Table 1. The smooth slice spectrum at t = 1 on A = sθ (lowest eight clusters at each s)

Generated from `smooth_round.json`. A cluster is one (j, r) eigenvalue of the slice; its L² multiplicity is (j+1)(2r+1). Lattice slice copies are from `lattice_content.json`: link copies minus gauge copies, except where marked †. † At s = 0 the constant gauge parameters (content 1 ⊠ 3) lie in ker G, so the slice keeps the 1 ⊠ 3 link copy (Amendment 1, item 3).

**s = 0.00**

| value | j | r | mult. | gauge | predicted Γ-content | lattice slice copies |
|---:|---:|---:|---:|---|---|---:|
| 4.000000 | 0 | 2 | 5 | blind | 1 ⊠ 5 | 2 |
| 4.000000 | 2 | 1 | 9 | meets | 3 ⊠ 3 | 3 |
| 4.000000 | 0 | 0 | 1 | blind | 1 ⊠ 1 | 1 |
| 4.000000 | 0 | 1 | 3 | blind | 1 ⊠ 3 | 1 † |
| 9.000000 | 1 | 1.5 | 8 | meets | 2 ⊠ 4s | 2 |
| 9.000000 | 3 | 0.5 | 8 | meets | 4s ⊠ 2 | 2 |
| 9.000000 | 1 | 0.5 | 4 | meets | 2 ⊠ 2 | 1 |
| 9.000000 | 3 | 1.5 | 16 | meets | 4s ⊠ 4s | 4 |

**s = 0.20**

| value | j | r | mult. | gauge | predicted Γ-content | lattice slice copies |
|---:|---:|---:|---:|---|---|---:|
| 0.160000 | 0 | 0 | 1 | blind | 1 ⊠ 1 | 1 |
| 4.215060 | 2 | 1 | 9 | meets | 3 ⊠ 3 | 3 |
| 4.415814 | 1 | 0.5 | 4 | meets | 2 ⊠ 2 | 1 |
| 6.400000 | 0 | 2 | 5 | blind | 1 ⊠ 5 | 2 |
| 7.384466 | 1 | 1.5 | 8 | meets | 2 ⊠ 4s | 2 |
| 8.004947 | 3 | 0.5 | 8 | meets | 4s ⊠ 2 | 2 |
| 9.884078 | 3 | 1.5 | 16 | meets | 4s ⊠ 4s | 4 |
| 10.802083 | 2 | 1 | 9 | meets | 3 ⊠ 3 | 3 |

**s = 0.35**

| value | j | r | mult. | gauge | predicted Γ-content | lattice slice copies |
|---:|---:|---:|---:|---|---|---:|
| -1.460000 | 0 | 0 | 1 | blind | 1 ⊠ 1 | 1 |
| 1.997627 | 1 | 0.5 | 4 | meets | 2 ⊠ 2 | 1 |
| 4.811867 | 2 | 1 | 9 | meets | 3 ⊠ 3 | 3 |
| 6.936431 | 1 | 1.5 | 8 | meets | 2 ⊠ 4s | 2 |
| 7.398886 | 3 | 0.5 | 8 | meets | 4s ⊠ 2 | 2 |
| 7.961142 | 2 | 1 | 9 | meets | 3 ⊠ 3 | 3 |
| 8.200000 | 0 | 2 | 5 | blind | 1 ⊠ 5 | 2 |
| 11.124041 | 3 | 1.5 | 16 | meets | 4s ⊠ 4s | 4 |

**s = 0.50**

| value | j | r | mult. | gauge | predicted Γ-content | lattice slice copies |
|---:|---:|---:|---:|---|---|---:|
| -2.000000 | 0 | 0 | 1 | blind | 1 ⊠ 1 | 1 |
| 1.000000 | 1 | 0.5 | 4 | meets | 2 ⊠ 2 | 1 |
| 6.000000 | 2 | 1 | 9 | meets | 3 ⊠ 3 | 3 |
| 6.000000 | 2 | 1 | 9 | meets | 3 ⊠ 3 | 3 |
| 7.000000 | 1 | 1.5 | 8 | meets | 2 ⊠ 4s | 2 |
| 7.000000 | 3 | 0.5 | 8 | meets | 4s ⊠ 2 | 2 |
| 10.000000 | 0 | 2 | 5 | blind | 1 ⊠ 5 | 2 |
| 10.000000 | 4 | 0 | 5 | blind | 5 ⊠ 1 | 2 |

**s = 0.65**

| value | j | r | mult. | gauge | predicted Γ-content | lattice slice copies |
|---:|---:|---:|---:|---|---|---:|
| -1.460000 | 0 | 0 | 1 | blind | 1 ⊠ 1 | 1 |
| 1.997627 | 1 | 0.5 | 4 | meets | 2 ⊠ 2 | 1 |
| 4.811867 | 2 | 1 | 9 | meets | 3 ⊠ 3 | 3 |
| 6.936431 | 3 | 0.5 | 8 | meets | 4s ⊠ 2 | 2 |
| 7.398886 | 1 | 1.5 | 8 | meets | 2 ⊠ 4s | 2 |
| 7.961142 | 2 | 1 | 9 | meets | 3 ⊠ 3 | 3 |
| 8.200000 | 4 | 0 | 5 | blind | 5 ⊠ 1 | 2 |
| 11.124041 | 3 | 1.5 | 16 | meets | 4s ⊠ 4s | 4 |

**s = 0.80**

| value | j | r | mult. | gauge | predicted Γ-content | lattice slice copies |
|---:|---:|---:|---:|---|---|---:|
| 0.160000 | 0 | 0 | 1 | blind | 1 ⊠ 1 | 1 |
| 4.215060 | 2 | 1 | 9 | meets | 3 ⊠ 3 | 3 |
| 4.415814 | 1 | 0.5 | 4 | meets | 2 ⊠ 2 | 1 |
| 6.400000 | 4 | 0 | 5 | blind | 5 ⊠ 1 | 2 |
| 7.384466 | 3 | 0.5 | 8 | meets | 4s ⊠ 2 | 2 |
| 8.004947 | 1 | 1.5 | 8 | meets | 2 ⊠ 4s | 2 |
| 9.884078 | 3 | 1.5 | 16 | meets | 4s ⊠ 4s | 4 |
| 10.802083 | 2 | 1 | 9 | meets | 3 ⊠ 3 | 3 |

#### Table 2. Branching of V_n (spin n/2) to 2I (exact characters)

| n | Res V_n |
|---:|---|
| 0 | 1 |
| 1 | 2 |
| 2 | 3 |
| 3 | 4s |
| 4 | 5 |
| 5 | 6 |
| 6 | 3' ⊕ 4 |
| 7 | 6 ⊕ 2' |
| 8 | 5 ⊕ 4 |
| 9 | 4s ⊕ 6 |
| 10 | 3 ⊕ 5 ⊕ 3' |
| 11 | 2 ⊕ 4s ⊕ 6 |
| 12 | 1 ⊕ 3 ⊕ 5 ⊕ 4 |

#### Table 3. The exact breathing curve of the 600-cell against the smooth one

| s | lattice S″(s)/S″(0) | smooth (4 − 24s(1−s))/4 |
|---:|---:|---:|
| 0 | 1.0000000000 | 1.0000000000 |
| 0.2 | 0.0532351943 | 0.0400000000 |
| 0.35 | -0.3777700344 | -0.3650000000 |
| 0.5 | -0.5257311121 | -0.5000000000 |
| 0.65 | -0.3777700344 | -0.3650000000 |
| 0.8 | 0.0532351943 | 0.0400000000 |
| 1 | 1.0000000000 | 1.0000000000 |

Sign changes: lattice 0.2145216298, 0.7854783702; smooth 0.2113248654, 0.7886751346. max |S(s) − S(1−s)| = 4.1e-38 (40-digit arithmetic).
