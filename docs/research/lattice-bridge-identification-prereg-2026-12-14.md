# Naming the lattice's modes: the identification bridge beyond sector 0 (registered before computing)

Bee Rosa Davis · 14 December 2026 · Registered before any image is computed. Follows
[gauntlet A](lattice-gauntlet-A-2026-12-14.md) and its [results](lattice-gauntlet-A-results-2026-12-14.md), where the twist
was identified by an exact map that only works in sector 0.

## In plain words

On the lattice, a symmetry class can hold several modes, so the right class does not name the right mode. Gauntlet A
named Helike by mapping her smooth field onto the links and measuring which lattice mode it lands on. That map was exact
only for fields that are constant along each link, which is sector 0. This note builds the map for every sector. That
makes the within-class question meaningful. The class 3⊠3 holds two smooth clusters and one alias; the map should say
which lattice mode is which, and whether their order is right.

## 1. The map

**Convention (forced by the lattice).**
- Transport along a path $\gamma$ solves $W'=W\,A(\dot\gamma)$, $W(0)=1$. Under $A\mapsto gAg^{-1}+g\,d(g^{-1})$, this gives
  $W(1)\mapsto g(x)W(1)g(y)^{-1}$, the lattice's rule $U_{xy}\mapsto\Omega(x)U_{xy}\Omega(y)^{-1}$.
  - *Check:* differentiating $g(x)W(\tau)g(\gamma(\tau))^{-1}$ gives
    $[g(x)Wg^{-1}]\,(gAg^{-1}+g\,dg^{-1})$.
- With $A=\theta$ along $\gamma(\tau)=x\exp(\tau Y)$, $\theta(\dot\gamma)=Y$, so $W(1)=e^{Y}=h=x^{-1}y$. That is the pure gauge
  of $s=1$. With $A=s\theta$ it is $h^s$, the background.

**First order (Duhamel).**
- For $A=s\theta+\varepsilon b$ the generator is $sY+\varepsilon B(\tau)$, with $B(\tau)=\sum_iY^ib_i(x\,e^{\tau Y})$ and
  $Y=\sum_iY^ie_i$.
- So $\partial_\varepsilon W(1)=\int_0^1e^{\tau sY}B(\tau)e^{(1-\tau)sY}d\tau$.
- In the lattice's coordinates $U\mapsto e^XU$:
  $$X_e=\partial_\varepsilon W(1)\,W(1)^{-1}=\int_0^1\mathrm{Ad}\big(e^{\tau sY_e}\big)\,B_e(\tau)\,d\tau .$$
- For constant $B$ this is gauntlet A's sector-0 map.

**The smooth fields of a cluster.**
- In sector $j$, a block eigenvector $w$ (frame $i$ $\otimes$ colour $c$ $\otimes$ $V_j$ index $m$, as in the builder) and a
  left index $m'$ give the field $b_i(g)_c=\sum_m\pi_j(g)_{m'm}\,w_{icm}$.
- The frame fields act on the $m$ index by $\rho_a$:
  $\tfrac d{dt}\pi_j(g\,e^{te_a})=\pi_j(g)\rho_a$, which is the builder's action.
- Here $\pi_j(\exp\sum z^ae_a)=\exp\sum z^a\rho_a$. On the 2×2 matrices of the lattice code, $e_a=2\tau_a$, so the frame
  components of $Y$ are $\mathrm{coords}(Y)/2$.

**Equivariance.**
- Left translations act on $m'$ and permute links without rotating colour. The right action with colour acts on $w$ and
  permutes links with colour.
- So the image of a cluster $(j,r)$ lies in the $\Gamma$-content $\mathrm{Res}\,V_j\boxtimes\mathrm{Res}\,V_{2r}$, and has
  real dimension $(j+1)(2r+1)$.

**Overlap.**
- Project the image onto the lattice slice inside its content. The lost fraction, the *gauge leakage*, is reported.
- The content's slice part is (a multiplicity space of dimension $c$) $\otimes$ (the irrep). The image is one line in that
  space, and each lattice eigenvalue is another.
- The fractions $\omega_k$ are the squared cosines between the image line and the eigenlines; they sum to 1 over $k$.
- A cluster is **identified** with eigenline $k$ when $\omega_k\ge0.75$.

## 2. Predictions

At $s\in\{0.2,0.35,0.5,0.65,0.8\}$, for the lowest eight smooth slice clusters at each $s$ (Table 1 of gauntlet A, all
with $j\le4$ and $2r\le5$, so every content is a single irreducible pair). The scale $c$ is gauntlet A's.

- **I0 (controls).**
  - The image leaves its predicted content by $\le10^{-9}$, and has real dimension $(j+1)(2r+1)$.
  - Sector 0 reproduces gauntlet A's twist fractions to $10^{-9}$.
- **I1 (every cluster is named).** Each of the eight clusters is identified with an eigenline ($\omega\ge0.75$) at every
  $s$. Distinct clusters in the same content are named by distinct eigenlines.
- **I2 (order inside a class).** Where a content holds two named clusters ($3\boxtimes3$ holds both $(2,1)$ clusters;
  $4s\boxtimes4s$ both $(3,\tfrac32)$ clusters when both are among the eight), their eigenlines are ordered as the smooth
  values.
- **I3 (reported, not gated).**
  - The gauge leakage of every cluster: zero exactly in gauge-blind contents.
  - The relative error $|c\lambda^{\rm lat}-\lambda^{\rm smooth}|/|\lambda^{\rm smooth}|$ of every named cluster.
  - *Expectation:* the error grows with $j$ at fixed $s$. This is an expectation, not a gate.

**What would count against the bridge.**
- I1 failing for a low cluster ($j\le2$) would mean the 600-cell mixes a smooth mode with an alias, even near the bottom.
- I2 failing would be the identity swap that gauntlet A's sorted matching could not see.

## Receipts

`research/lattice-bridge-20261214/identify.py` → `identify.json`, committed before the run. This registration will not
change; amendments are numbered.
