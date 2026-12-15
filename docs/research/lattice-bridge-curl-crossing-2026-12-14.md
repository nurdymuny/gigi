# What keeps the crossing: the slice Hessian commutes with the curl

Bee Rosa Davis · 14 December 2026 · Exploratory, then proved. Not a registered test: I went looking for why the two smooth
$(2,1)$ modes cross at $s=\tfrac12$ ([bridge results](lattice-bridge-identification-results-2026-12-14.md), §3) and found
an exact identity. Receipts are in `research/lattice-bridge-20261214/`:
- `curl_commutes.py` → `curl_commutes.txt`: numerical checks of every identity the proof uses, and of the conclusion, from
  the builder;
- `curl_identity.py` → `curl_identity.txt`: the symbolic last step, done in sympy;
- `curl_affine_identity.py` → `curl_affine_identity.txt`: the short proof found on the second literature read.

**Update after the second literature read (same day).** The commutation is not new. It follows in one line from the
classical background-gauge operator along this path: van Baal and Hari Dass (1992, eq. 24), after 't Hooft (1976). The
step is to recognise its non-Casimir part as the curl; see *The short proof*. I keep the longer proof below as written,
but I claim no priority for the theorem.

## In plain words

**The Hessian keeps a second quantity, the curl.** On the round sphere, along the whole family $A=s\theta$, the
gauge-fixed Hessian commutes with the gauge-fixed curl $\ast D_A$. So every gauge-fixed mode carries a second number
besides its energy: its curl, a handedness.

**The crossing is forced at $s=\tfrac12$.**
- The two $(2,1)$ modes have curls of opposite sign. Modes with different curls do not mix, so their energies are free to
  cross.
- The mirror $s\leftrightarrow1-s$ reverses orientation, so it flips the sign of the curl and swaps the two modes.
- At $s=\tfrac12$ the mirror is a symmetry, so the two modes must have the same energy there.
- The same holds for every such pair in a class that the mirror maps to itself; the $(3,\tfrac32)$ pair at 13 is the next.

**What is already known (two literature reads on 14 December, below).**
- *The operator along the path is classical.* van Baal and Hari Dass (1992) write the gauge-fixed operator along the
  whole path through the spins, after 't Hooft's 1976 instanton computation. Rewritten, it is the Casimirs plus
  $2(2s-1)$ times the curl. That makes the commutation and the curl label immediate.
- *The tie is classical too.* At $s=\tfrac12$ the curl's coefficient vanishes, so the operator is pure Casimirs and every
  copy of a class ties (van Baal and Hari Dass 1992; Volkov 1996).
- *What this note adds.*
  - The recognition that the non-Casimir part is exactly the Chern–Simons Hessian $\ast D_A$. I did not find it stated in
    what I read.
  - Its consequences for the lattice.

  That is a remark on a 1992 formula, not a new theorem.

**The 600-cell keeps the mirror but not the curl.**
- With no second number to keep them apart, the two lattice modes mix and repel. That is the gap of 0.036.
- As the lattice is refined it should recover the commutation, and the gap should close. That is a prediction for stage
  B, to be registered there.

**The same shape as before.** This is the structure of *When the Symmetry Yields*: a tie protected by a quantity that the
smaller structure does not keep.

## Setting

- **Space and frame.** $S^3=SU(2)$ with the unit round metric and the left-invariant orthonormal frame $e_a$, with
  $[e_a,e_b]=2\epsilon_{abc}e_c$. $\theta$ is the Maurer–Cartan form, $\theta(e_a)=e_a$.
- **Family.** Connections $A_s=s\theta$; fields are $\mathfrak{su}(2)$-valued 1-forms $b$, with the $L^2$ inner product.

| symbol | operator |
|---|---|
| $C=\ast D_A$ | the covariant curl on 1-forms, self-adjoint: $(Cb)(e_k)=(D_Ab)(e_i,e_j)$, $(i,j,k)$ cyclic |
| $T=\ast[\theta\wedge\cdot\,]$ | algebraic, self-adjoint |
| $G=D_A$ | the gauge map on 0-forms; $J=[\theta,\cdot\,]$ on 0-forms |
| $H$ | the Yang–Mills Hessian at $A_s$ (the builder's $H$) |
| $P$ | the orthogonal projector onto the Coulomb slice $\ker G^\ast$ (the builder's slice) |
| $\mu$ | $2s(s-1)$ |

## The short proof (after van Baal and Hari Dass)

**The identity.** Let $M(s)=H(s)+D_AD_A^\ast$ be the Feynman background-gauge operator. Let $\vec L^2$ be the left
Casimir and $\vec R^{\,2}$ the right Casimir (right translation together with colour). Then, on the whole space of
fields,
$$M(s)=4s\,\vec R^{\,2}+4(1-s)\,\vec L^2-8s(1-s)+2(2s-1)\,\ast D_{A_s}.$$

*Where it comes from.*
- van Baal and Hari Dass (1992, eq. 24) write, with $u=2s$,
  $$M=2u(\vec L_1+\vec S+\vec T)^2-2(u-1)(\vec L_1+\vec S)^2+2\vec L_1^2-2u(u-1)\,\vec T\cdot\vec S-2u(2-u).$$
- Their $\vec L_1+\vec S+\vec T$ is our $\vec R$; $\vec L_1$ is the left spin, $\vec S$ the frame spin and $\vec T$ the
  colour spin.
- In the same operators the curl is $\ast D_{A_s}=-2\vec S\cdot(\vec L_1+s\vec T)-2$. So
  $(\vec L_1+\vec S)^2+u\,\vec T\cdot\vec S=\vec L_1^2-\ast D_{A_s}$, and the identity follows.

*Checked* on every block $j\le6$ at six values of $s$ (`curl_affine_identity.txt`): the residual is
$5.5\times10^{-16}$, and $[M,\ast D_A]$ vanishes to $7\times10^{-17}$.

**The theorem in one line.** On the slice $PD_A=0$, so $PHP=PMP$. On every block
$$PHP=4s\,r(r+1)+4(1-s)\,\ell(\ell+1)-8s(1-s)+2(2s-1)\,P(\ast D_A)P,\qquad \ell=j/2.$$
The gauge-fixed Hessian is an affine function of the compressed curl, so the two commute (residual
$6.9\times10^{-16}$).

*Example.* At $s=0.2$ in block $(2,1)$ the constant is $6.72$ and the slope $-1.2$. The curls $+2.087450$ and $-3.401736$
give $4.21506$ and $10.80208$, the two Hessian values.

**What it explains.**
- *Every gauge-fixed eigenvalue along the path:* read it off the compressed curl's eigenvalue through the formula above,
  with $r$ and $\ell$ the block's spins.
- *The tie at $\tfrac12$.* The curl's coefficient $2(2s-1)$ vanishes there, so the operator is pure Casimirs,
  $2(\ell(\ell+1)+r(r+1)-1)$: Volkov's formula.
- *The lattice gap.* At $\tfrac12$ the smooth operator collapses to Casimirs of the continuous $SU(2)\times SU(2)$. The
  600-cell's symmetry is a finite group with no Casimirs, so nothing makes its copies tie.

## Theorem

For every real $s$, $[PHP,\,PCP]=0$.

Checked directly (`curl_commutes.txt`, §2): in every sector $j\le6$, at nine values of $s$ from $-0.4$ to $1.7$, the
relative commutator is at most $1.5\times10^{-15}$.

## A longer, independent proof

I wrote this before I found the identity above. It is correct, and I keep it, but it is no longer needed.

**Step 1 (linearity).** $D_{A_s}=d+s[\theta,\cdot\,]$ in every form degree, so $C=C_0+sT$ and $G=G_0+sJ$, with $C_0=\ast d$
and $G_0=d$.

**Step 2 (curvature).** By Maurer–Cartan, $d\theta=-\tfrac12[\theta\wedge\theta]$. So
$F_{A_s}=s\,d\theta+\tfrac{s^2}2[\theta\wedge\theta]=\tfrac{s(s-1)}2[\theta\wedge\theta]$. Also
$[\theta\wedge\theta](e_i,e_j)=2[e_i,e_j]=4\epsilon_{ijk}e_k$, so $\ast[\theta\wedge\theta]=4\theta$ and $\ast F=\mu\theta$.

**Step 3 (the Hessian).** The second-order part of $\tfrac12\lVert F_{A+b}\rVert^2$ is
$\tfrac12\lVert D_Ab\rVert^2+\tfrac12\langle F_A,[b\wedge b]\rangle$. Since
$\langle F,[b\wedge b]\rangle=\langle\ast F,\ast[b\wedge b]\rangle=\mu\langle b,\ast[\theta\wedge b]\rangle$,
$$H=C^2+\mu T.$$
Receipt: $4.9\times10^{-14}$ against the builder.

**Step 4 (the gauge identity).** $D_AD_A\xi=[F_A,\xi]$ gives $CG\xi=[\ast F,\xi]=\mu J\xi$. With Step 1,
$C_0G_0+s(C_0J+TG_0)+s^2TJ=2s^2J-2sJ$ for every $s$. Matching powers of $s$:
$$\text{(4a) } C_0G_0=0,\qquad\text{(4b) } C_0J+TG_0=-2J,\qquad\text{(4c) } TJ=2J.$$

**Step 5 (blocks).** All the operators commute with two actions: the left action of $SU(2)$, and the right action of
$SU(2)$ by translation together with colour rotation, which preserves $A_s$. So they act blockwise on each isotypic block
$(j,r)$, on its multiplicity space.
- *Field copies.* In sector $j$, a field's right spin comes from frame (1) ⊗ colour (1) ⊗ $V_j$ ($j/2$).
- *Gauge copies.* A gauge parameter's comes from colour ⊗ $V_j$.
- *$G$ is injective for $\mu\ne0$.* $G\xi=0$ forces $[F,\xi]=0$, so $\mu[e_k,\xi]=0$ for every $k$, so $\xi=0$.
- *Slice copies.* Hence the slice has two copies exactly in the block $r=j/2$ when $j\ge2$, and at most one copy anywhere
  else (`curl_commutes.txt`, §0). On a one-copy block $PHP$ and $PCP$ act as scalars.
- *The case $\mu=0$* ($s=0,1$). Here $PHP=(PCP)^2+PCP^\perp CP$, and $P^\perp CP=G(G^\ast G)^+(CG)^\ast P=0$.

Only the block $r=j/2$ with $j\ge2$ and $\mu\ne0$ remains.

**Step 6 (the two-copy block).** Let $V$ be its three-dimensional multiplicity space and $\xi$ a unit gauge parameter in
the block. Put $g_0=G_0\xi$, $j_1=J\xi$ and $g=g_0+sj_1=G\xi$; $g$ spans the gauge line. Four facts, all with receipts:
- **(6a)** $\lVert g_0\rVert^2=j(j+2)=:A$, the Laplacian on sector $j$.
- **(6b)** $\lVert j_1\rVert^2=\sum_k\lVert[e_k,\xi]\rVert^2=8$.
- **(6c)** $\langle g_0,j_1\rangle=4\,L_c\!\cdot\!J=-4$, from coupling colour and $V_j$ to $r=j/2$.
- **(6d)** $\mathrm{tr}_VC_0=-2$ and $\mathrm{tr}_VT=4$. Here $C_0=\tfrac j2(\tfrac j2+1)-r_0(r_0+1)$ on the copies
  $r_0=\tfrac j2-1,\tfrac j2,\tfrac j2+1$ of frame ⊗ $V_j$, so its spectrum is $\{j,0,-(j+2)\}$. And $T=4-k(k+1)$ on the
  copies $k=0,1,2$ of frame ⊗ colour, so its spectrum is $\{4,2,-2\}$.

**The basis of $V$.**
- $\alpha=\sqrt A$, $\beta=\sqrt8$, $\varphi_0=g_0/\alpha$, $\varepsilon_1=j_1/\beta$.
- $c_0=\langle\varphi_0,\varepsilon_1\rangle=-4/(\alpha\beta)=-\sqrt{2/A}$, and $s_0=\sqrt{1-c_0^2}$.
- $\psi=(\varepsilon_1-c_0\varphi_0)/s_0$, and $q$ is the unit vector orthogonal to $\varphi_0$ and $\psi$.
- By (4a)–(4c): $C_0\varphi_0=0$, $T\varepsilon_1=2\varepsilon_1$, and
  $C_0\varepsilon_1=-2\varepsilon_1-\tfrac\alpha\beta T\varphi_0$.

**The entries this forces.** With $\tau=\langle\varphi_0,Tq\rangle$, the only free number, and $t_1=8/A$:

| entry | value | from |
|---|---|---|
| $T_{\varphi\varphi}$ | $8/A$ | $\varphi_0$-component of (4b) |
| $T_{\varphi\psi}$ | $c_0(2-t_1)/s_0$ | $T\varepsilon_1=2\varepsilon_1$ |
| $T_{\psi\psi}$ | $2-c_0^2(2-t_1)/s_0^2$ | $T\varepsilon_1=2\varepsilon_1$ |
| $T_{\psi q}$ | $-c_0\tau/s_0$ | $T\varepsilon_1=2\varepsilon_1$ |
| $C_{\psi\psi}$ | $-A/(A-2)$ | (4b) |
| $C_{\psi q}$ | $-\tfrac\alpha\beta\tau/s_0$ | (4b) |
| $C_{qq}$ | $-2-C_{\psi\psi}$ | the traces (6d) |
| $T_{qq}$ | $4-T_{\varphi\varphi}-T_{\psi\psi}$ | the traces (6d) |

$C_0$ vanishes on $\varphi_0$. Every entry matches the builder to $10^{-14}$ (`curl_commutes.txt`, §1).

**Step 7 (the slice).** In $V$, $g=u\varphi_0+v\psi$ with $u=\alpha+s\beta c_0$ and $v=s\beta s_0$, and
$\lVert g\rVert^2=A-8s+8s^2>0$. The slice is $g^\perp=\mathrm{span}\{p,q\}$ with $p=(-v\varphi_0+u\psi)/\lVert g\rVert$.
The vector $q$ is the same for every $s$; only $p$ turns.

**Step 8 (the condition).** Let $X=PHP$ and $Y=PCP$ on $\mathrm{span}\{p,q\}$.
- Because $Cg=\mu j_1$ and $q\perp j_1$, the gauge line takes nothing from $Cq$, and
  $\langle\hat g,Cp\rangle=\mu\langle j_1,p\rangle/\lVert g\rVert$.
- So $X_{pq}=Y_{pq}(Y_{pp}+Y_{qq})+\mu T_{pq}$ and
  $X_{pp}-X_{qq}=Y_{pp}^2-Y_{qq}^2+\langle\hat g,Cp\rangle^2+\mu(T_{pp}-T_{qq})$.
- Two Hermitian $2\times2$ matrices commute when $(X_{pp}-X_{qq})Y_{pq}=(Y_{pp}-Y_{qq})X_{pq}$, provided $X_{pq}$ and
  $Y_{pq}$ have a common phase. They do: Step 9 shows both are real multiples of $\tau$.
- Substituting $Y=C_0+sT$, the terms $s(T_{pp}-T_{qq})T_{pq}$ cancel, and for $\mu\neq0$ the condition is
$$\frac{\mu}{\lVert g\rVert^2}\langle j_1,p\rangle^2\,Y_{pq}+(T_{pp}-T_{qq})\,C_{0,pq}=(C_{0,pp}-C_{0,qq})\,T_{pq}.\qquad(\star)$$

**Step 9 (the evaluation).** From the table:

| quantity | value |
|---|---|
| $\langle j_1,p\rangle$ | $\alpha\beta s_0/\lVert g\rVert$ |
| $Y_{pq}$ | $-\tau\lVert g\rVert/(\beta s_0)$ |
| $C_{0,pq}$ | $-\alpha u\tau/(\beta s_0\lVert g\rVert)$ |
| $T_{pq}$ | $-\tau(s\beta+\alpha c_0)/(s_0\lVert g\rVert)$ |
| $C_{0,pp}$ | $u^2C_{\psi\psi}/\lVert g\rVert^2$ |
| $(T_{pp}-T_{qq})\lVert g\rVert^2$ | $\tfrac{16}{A^2}\big[s(1-s)A(A-4)+8s^2+\tfrac{(A-4s)^2}{A-2}\big]$ |

- If $\tau=0$, every off-diagonal entry vanishes and there is nothing to prove.
- Otherwise, divide $(\star)$ by $-\tau/(s_0\lVert g\rVert)$ and multiply by $\beta\lVert g\rVert^2$:
$$16s(s-1)(A-2)+\frac{16(A-4s)}{A^2}\Big[s(1-s)A(A-4)+8s^2+\frac{(A-4s)^2}{A-2}\Big]=\frac{4(2s-1)\big[8s^2(A-6)+32s-4A\big]}{A-2}.$$
- Both sides equal $16(2s-1)(2As^2-A-12s^2+8s)/(A-2)$.

`curl_identity.py` does Steps 7 to 9 symbolically from the table alone, for every $A>2$, every $s$ and every complex
$\tau$, and finds $[PHP,PCP]$ identically zero. ∎

## Consequences

**1. A second number.** On each slice block, $PHP$ and $PCP$ have a common eigenbasis, so every slice mode carries a curl
eigenvalue. Labelled this way, the two $(2,1)$ branches (`curl_commutes.txt`, §3):

| $s$ | 0.2 | 0.35 | 0.45 | 0.5 | 0.55 | 0.65 | 0.8 |
|---|---|---|---|---|---|---|---|
| rising branch: Hessian | 4.215060 | 4.811867 | 5.525936 | 6.000000 | 6.560643 | 7.961142 | 10.802083 |
| rising branch: curl | +2.087450 | +2.280221 | +2.470322 | +2.581989 | +2.703213 | +2.968571 | +3.401736 |
| falling branch: Hessian | 10.802083 | 7.961142 | 6.560643 | 6.000000 | 5.525936 | 4.811867 | 4.215060 |
| falling branch: curl | −3.401736 | −2.968571 | −2.703213 | −2.581989 | −2.470322 | −2.280221 | −2.087450 |

The sign of the curl names the branch throughout.

**2. The mirror flips it.**
- The inversion $g\mapsto g^{-1}$ reverses orientation. Followed by the gauge transformation $\Omega(g)=g$, it maps $A_s$ to
  $A_{1-s}$: this is the smooth form of Proposition 8.
- So it maps $H(s)$ to $H(1-s)$, $P(s)$ to $P(1-s)$, and $C(s)$ to $-C(1-s)$, and it takes the block $(j,r)$ to
  $(2r,j/2)$.

**3. The forced crossing.**
- At $s=\tfrac12$ the mirror commutes with $PHP$ and anticommutes with $PCP$.
- In a block it maps to itself ($j=2r\ge2$, two slice copies), the curl eigenvalues are therefore $\pm c$. If $c\neq0$,
  the mirror swaps the two eigenlines, so their Hessian eigenvalues are equal.
- For $(2,1)$, $c=2.581989$, and the two meet at 6. For $(3,\tfrac32)$ Table 1 shows 13 twice.
- *The tie has a more direct, older proof.* At the sphaleron the slice Hessian equals $2\big(\ell(\ell+1)+r(r+1)-1\big)$,
  with $\ell=j/2$, on every block. This is Volkov's operator $2(\vec L^2+(\vec L+\vec S+\vec T)^2-1)$.
  - Checked against our spectrum (`curl_commutes.txt`, §4): all 32 slice clusters with $j\le6$ match at $s=\tfrac12$, to
    $9\times10^{-14}$; at $s=0.2$ and $0.35$ none do.
  - So all copies in a block tie at $\tfrac12$ for a reason independent of the curl. What the curl adds is the labelling
    of the two branches through the tie.
- Away from $\tfrac12$ the curl labels differ, so nothing couples the branches. They cross with slopes $\pm10.33$
  (`crossing_smooth.txt`: gap $=20.656\,\lvert s-\tfrac12\rvert$).

**4. Why the 600-cell opens it.**
- The lattice keeps the mirror exactly (Proposition 8), so at $s=\tfrac12$ its 3 ⊠ 3 lines split into a mirror-even and a
  mirror-odd line.
- What made those two equal on the sphere was the curl. The lattice has no operator known to commute with its slice
  Hessian, so nothing holds them together: 5.76546 against 5.80183.
- *Expectation, not yet a test.* A discrete curl (on the 600-cell and its dual, the 120-cell) should commute with the
  lattice slice Hessian only up to discretisation error. The gap should shrink as that error does.

## What it does not show

**Only the round family.** The theorem is about $t=1$ and the family $A=s\theta$. On a Berger sphere the right $SU(2)$ is
reduced and Step 5's blocks change. Whether a curl still commutes there is open, and it is the natural question for
stage C.

**Literature, read 14 December 2026.** The midpoint $s=\tfrac12$ is a Yang–Mills critical point (the gradient is
$4\mu(s-\tfrac12)\theta$): the sphaleron of the finite-volume work on $S^3$. The family $A=s\theta$ is the tunnelling
path through it, written $c=-u\,\delta$ with $u=2s$ in van Baal's school.

**Known.**
- **P. van Baal and N. D. Hari Dass, Nucl. Phys. B385 (1992) 185, §2.**
  - Eq. (19) gives the background-gauge operator along the whole path,
    $\big((2\vec L_1+u\vec T)^2+1\big)\delta_{ij}+2u(2-u)\,\vec T\cdot\vec S_{ij}$, identified with 't Hooft's 1976 instanton
    operator.
  - Eqs. (23)–(24) rewrite it through the spins. Eq. (24) is our identity, once its bracket is read as the curl.
  - At $u=1$ they get the spectrum in closed form with one negative mode ($-2$), and conclude that the midpoint is the
    sphaleron.
  - No curl, commutation or crossing is mentioned.
- **M. S. Volkov, Phys. Rev. D 54 (1996) 5014, §5, and *Sphaleron on $S^3$*:** the sphaleron operator
  $2(\vec L^2+(\vec L+\vec S+\vec T)^2-1)$ and its spectrum in closed form (eqs. 5.14–5.17).
- **B. M. van den Heuvel, Leiden thesis (1996), §4.3:** the operator along the path (eq. 4.3.18) and its spectrum by
  expansion in $u$. It notes the degeneracy at the sphaleron.
- **van den Heuvel's letter and proceedings (hep-lat/9604017, hep-lat/9608018):** nothing more on these points.

**Read, and not relevant.**
- Koller and van Baal, Nucl. Phys. B302 (1988) 1 and Nucl. Phys. B (Proc. Suppl.) 4 (1988) 47. Both are about the
  three-torus, not the sphere.
- The Floer-theory literature on the curl-type (odd signature) operator: Kirk and Klassen (1994);
  Boden–Herald–Kirk–Klassen on Dehn surgeries; the Boden–Herald–Kirk survey; Himpel's lecture notes.
  - All work with flat connections (Brieskorn spheres, Dehn surgeries, cut-and-paste).
  - None computes the operator along the non-flat path $s\theta$, or mentions the Yang–Mills Hessian.
  - Parts of the last two were read only in summary.

**Read in full (third read, the author's scanned copy, all 19 pages).** G. 't Hooft, Phys. Rev. D 14 (1976) 3432.
- Eq. (2.22) is the universal radial operator in the background gauge, written in four-dimensional Cartesian components
  through $\vec L_1$, $\vec T$ and $\vec S_1$. The commuting set he names is $\vec L^2$,
  $\vec J_1=\vec L_1+\vec S_1+\vec T$, $\vec L_2$ and $\vec S_2$.
- §IV observes that $\vec T\cdot\vec L_1$ and $\vec T\cdot\vec S_1$ do not commute, so the radial equations couple in
  exactly our two-copy blocks. He solves that pair with the four-dimensional Dirac operator $\gamma\cdot D$, which maps
  scalar solutions to them; so vectors, spinors and scalars share their nonzero eigenvalues.
- §V: after the conformal rescaling the scalar problem depends only on Casimirs, with closed-form eigenvalues (eq. 5.10).
- No slice of $S^3$ is treated as a three-dimensional operator, and no curl, Chern–Simons Hessian or crossing appears.
- His Dirac-operator step is plausibly the four-dimensional face of what our identity does on the slices; he does not say
  so, and neither do I, beyond this remark.

**Not read.**
- Bourguignon and Lawson (1981) and Laquer (1984), on Yang–Mills stability at the canonical connection. The open copies
  did not load. They may hold the sphaleron's Casimir form in mathematical language.
- The four-dimensional literature that followed 't Hooft on fluctuations in self-dual backgrounds, and the papers on the
  minimal-energy path on $S^3$ (Bitar and Chang, 1978; Manton's sphaleron work).

**What I claim.** Nothing new about the operator. The commutation is a one-line consequence of van Baal and Hari Dass's
eq. (24). What this note adds:
- the remark that the non-Casimir part is exactly $\ast D_A$;
- what that says about the lattice.

I did not find the remark stated in any of the five sources above, including 't Hooft's. It may still be in the
instanton literature after him.

## Next

**Stage B, registered before it runs.**
- $\Gamma$-invariant refinements of the 600-cell, with the bridge run at each level.
- Predictions: the named eigenvalues converge, and the avoided gap at $s=\tfrac12$ closes. The commutator of a discrete
  curl with the lattice slice Hessian is the diagnostic for both.
