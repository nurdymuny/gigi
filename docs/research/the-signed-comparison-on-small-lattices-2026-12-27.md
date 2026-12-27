# The signed comparison D.11 on lattices I can solve exactly

*27 December 2026. Exploratory computation on the route to Statement 35 (H2): map 02, box (D.13); map 03, route D.11. Numbering as in the [407-page working revision](../papers/ym-theory-statement/2026-12-27/the-lowest-note.pdf); Appendix D.1–D.17 are unchanged from the 325-page version.*

## In short

Map 03 offers three routes to the open upper trace bound (D.13). Proposition D.11 is the most direct of them. I tested its one open hypothesis on every lattice version of the problem I can solve exactly: a single plaquette, any number of separate cells, and two complexes whose cells share links. In all of them, the constant the hypothesis needs behaves well:

- At weak coupling it vanishes linearly, $c(z)\approx\kappa z$ with $\kappa$ between $0.31$ and $0.63$, so $A(g)\approx\kappa g^2/2$ is tiny for small $g$.
- It does not grow with the number of separate cells; it falls.
- Measured per unit of each face's own vacuum fluctuation, sharing links does not raise it.
- Even at the worst coupling, the total compression stays at or below $A=0.36$, about half of the $\log 2$ that D.11 allows.
- Pair creation does not change this. On the tetrahedron surface, the smallest complex with the genuine Yang–Mills cubic vertex, the weak-coupling slope is exactly $\kappa=17/24$. That is the same range, per unit of face fluctuation, as the complexes without the vertex. I found it by exact second-order perturbation theory, checked against every exactly solved model and against a second gauge fixing.

The only way I found to break the hypothesis is the paper's Theorem D.16: one low mode carrying a large coupling of its own.

By Hellmann–Feynman the hypothesis is an exact statement about energy. A low gap shrinks exactly when its excitation carries more magnetic energy, relative to electric, than the vacuum does. So the open input of route D.11 for Statement 35 is: *no low excitation becomes much more magnetic than the vacuum, uniformly in the cutoff.*

## What D.11 asks, in one identity

Proposition D.11 turns (D.13) into a one-sided derivative estimate. Along the physical family $H_\Lambda(y)$ with $s\in[\tau/2,\tau]$, it asks for

$$\int_s^{2s} C_y(u)\thinspace du \ \ge\ -c(y)\int_s^{2s} V_y(u)\thinspace du \ -\ s\thinspace b(y),$$

with $b$ and $c$ nonnegative and integrable near zero, uniformly in the cutoff. Since $\frac{d}{du}\langle \dot H\rangle_u=-C_y(u)$ and $\frac{d}{du}\langle H\rangle_u=-V_y(u)$, both integrals are exact thermal differences:

$$\int_s^{2s} C_y\thinspace du=\langle \dot H\rangle_s-\langle \dot H\rangle_{2s},\qquad \int_s^{2s} V_y\thinspace du=\langle H\rangle_s-\langle H\rangle_{2s}.$$

Only the energy-diagonal part of $\dot H$ enters. Its diagonal entries are the level slopes $E_k'(y)$ (Hellmann–Feynman), so the smallest admissible constant at $b=0$ depends on the spectrum alone, not on any frame:

$$c_{\min}(y)=\max_{s\in[\tau/2,\tau]}\Bigl[-\frac{\langle E'\rangle_s-\langle E'\rangle_{2s}}{\langle E\rangle_s-\langle E\rangle_{2s}}\Bigr]_+ .$$

At low temperature this is the rate at which the lowest gaps shrink, $-d\log G_k/dy$, averaged over the near-degenerate cluster with its Gibbs weights.

For the lattice Hamiltonian (D.22), $H(z)=z^2T+z^{-2}W$, the derivative is

$$\partial_z H=\frac{2}{z}\bigl(K-P\bigr),\qquad K=z^2T\ \text{(electric energy)},\quad P=z^{-2}W\ \text{(magnetic energy)}.$$

This is the formula $\dot H=2H/z-4W/z^3$ that the paper uses after (D.36), rewritten. Read through D.11, it says that a low gap shrinks exactly when its excitation carries more magnetic energy, relative to electric, than the vacuum does. This virial imbalance vanishes for a pure oscillator. The compression rate therefore measures how much more anharmonic the excitation is than the vacuum.

## The models

All are instances of (D.22) for $SU(2)$, with Gauss' law and no charges, and every level below is computed exactly.

1. **One plaquette.** The states are class functions of the face holonomy. The radial problem on $S^3$ is a tridiagonal matrix in the normalized characters; with 700 basis functions the low levels are converged to machine precision.
2. **Separate cells at a root.** This is the cell family of the paper's Theorems D.14–D.16. Each cell splits by its conjugation spin $L$ into a radial problem in the Gegenbauer basis $\sin^L\theta\thinspace C^{(L+1)}_n(\cos\theta)$. The global singlet couples the cells' spins, and I assemble the singlet spectrum exactly, with multiplicities.
3. **Two genuinely coupled complexes with two chords.** The states are functions of the chord holonomies $(U_1,U_2)$ invariant under simultaneous conjugation. The orthonormal basis is $\Psi_{j_1j_2k}=\sqrt{(2j_1+1)(2j_2+1)/(2k+1)}\thinspace\mathrm{tr}[P_k(D^{j_1}(U_1)\otimes D^{j_2}(U_2))]$. In it the electric terms are diagonal: $J_1^2$, $J_2^2$, and the shared-link Casimir $(L_1+L_2)^2=k(k+1)$. The face characters act through squared $6j$ symbols, which I derived by recoupling:
   - `<j1' j2 K | tr U1 | j1 j2 k> = sqrt((2j1+1)(2j1'+1)(2k+1)(2K+1)) {1/2 j1 j1'; j2 K k}^2`
   - the same with 1 and 2 exchanged for `tr U2`
   - `<j1' j2' k | tr U1 U2^-1 | j1 j2 k> = sqrt((2j1+1)(2j2+1)(2j1'+1)(2j2'+1)) {j1 j1' 1/2; j2' j2 k}^2`

   There are two complexes:
   - The **disk** is two squares sharing one edge. Here $T=3J_1^2+3J_2^2+(L_1+L_2)^2$, with free frequencies $1$ and $\sqrt{5/3}$.
   - The **sphere** is the theta graph on $S^2$ with three faces. Here $T=J_1^2+J_2^2+(L_1+L_2)^2$, and the third face carries $\mathrm{tr}\thinspace U_1U_2^{-1}$. Both free frequencies are $1$, so the first excited singlet level is threefold. Its free window is one vacuum and three excitations, the same shape as the Statement 35 window.

   In both, single insertions change two cells at once: the shared-link Casimir does, and in the sphere so does the third face. That is exactly the feature the cell proof of D.14 excludes.

**Checks.**
- The exact $6j$ squares agree with sympy.
- The three character operators agree pointwise with explicit $D$-matrix products to $10^{-14}$ at random Haar pairs. A Monte Carlo Gram matrix confirms orthonormality.
- With the shared link removed, the coupled code reproduces the separate-cell code to every printed digit, for both levels and slopes.
- Truncating the spins is a Rayleigh–Ritz compression, so the levels converge from above. The lowest gaps are converged to $10^{-8}$: spin cutoff 44 against 60 for the disk at $z=0.1$, and 72 against 80 for the sphere at $z=0.1$.
- The levels come from Lanczos; two random starts reproduce every degenerate doublet.
- My single-plaquette gap at the paper's $u_\ast$ is $\Delta_{\rm rad}(u_\ast)=1.58474$, below the bound $133/(48\sqrt3)=1.59974$ of (D.44).

## Results

The explicit time of Proposition D.8 is $\tau=40\log 2/v$. In each model the lowest free frequency is the unit, so $\tau=27.73$. The table columns are:

- $\kappa=c_{\min}(z)/z$ at $z=0.1$: the weak-coupling slope of the D.11 constant at that time.
- $\langle\theta_p^2\rangle$: each face's vacuum fluctuation, which measures how nonlinear the face is at a given $z$.
- $A(\infty)=\sup_g\int_0^g c_{\min}$: the total compression over all couplings.

D.11 itself only needs $A\le\log 2=0.693$.

| Model | free frequencies | $\kappa$ | $\langle\theta_p^2\rangle$ per face | $\kappa$ per unit $\langle\theta_p^2\rangle/z^2$ | largest $c_{\min}$ | $A(\infty)$ | lowest gap, minimum |
|---|---|---|---|---|---|---|---|
| one plaquette | 1 | 0.314 | $0.75\thinspace z^2$ | 0.42 | 0.47 at $z=0.97$ | 0.253 | 1.553 at $z=1.18$ |
| separate cells, $n=2,3,4,8$ | 1 | 0.179, 0.107, 0.063, 0 | $0.75\thinspace z^2$ | 0.24, 0.14, 0.08, 0 | at most one cell's | at most 0.253 | as one cell |
| disk (two squares, shared edge) | 1, 1.291 | 0.632 | $2.58\thinspace z^2$ | 0.25 | 0.60 at $z\approx0.55$ | 0.16 | 1.718 at $z=0.60$ |
| sphere (theta graph, three faces) | 1, 1 | 0.536 | $1.50\thinspace z^2$ | 0.36 | 1.05 at $z=0.75$ | 0.36 | 1.365 at $z=0.90$ |

In every model $\kappa$ moves only slowly with $z$: from $0.632$ to $0.735$ for the disk and from $0.536$ to $0.616$ for the sphere, between $z=0.1$ and $0.3$. The compression switches off at strong coupling, once the electric energy dominates and every gap grows like $z^2$. That happens from $z\approx0.65$ for the disk, $0.9$ for the sphere and $1.2$ for one plaquette.

**Separate cells.** The D.11 constant falls with the number of cells. Within a cell the singlet (radial) gap shrinks with coupling, but the adjoint gap grows: $1.0006$ at $z=0.1$ and $1.169$ at $z=1.07$. Pairs of adjoint excitations therefore expand. There are about $n^2/2$ of them against $n$ radial states, so they outweigh the compression in the thermal average. This is the uniformity of Theorem D.14, seen directly.

**Disk.** All five lowest gaps shrink at weak coupling. The mixed level (free frequency $1+\sqrt{5/3}$) shrinks fastest, at relative rate $1.04\thinspace z$. The Gibbs mixture at the explicit time gives $\kappa=0.63$.

**Sphere.** The threefold level splits into a singlet and a doublet under the symmetry permuting the three faces. The singlet compresses at $0.72\thinspace z$ and the doublet at $0.44\thinspace z$, giving $\kappa=0.54$. The window holds exactly the vacuum and three excitations at every coupling I computed. The first state above the cluster never comes below $2.758$ (at $z=0.8$), while the paper's edge in these units is $2.2$. At strong coupling the sphere compresses more than a lone plaquette, 32% against 22%, but this stays inside D.11's allowance.

## Calibration with Theorem D.16

The paper's counterexample keeps the same frequency list but drifts the width of one cell, running that cell at coupling $\lambda z$. In this language its D.11 constant is $\lambda\thinspace c_1(\lambda z)$, so $A_\lambda(g)=A_1(\lambda g)$.

On its own a cell compresses its singlet gap by at most 22%, from $2$ to a minimum of $1.553$ at $z\approx1.18$, so $A_1(\infty)=0.253$. Once $\lambda g\gtrsim1.2$ the full $0.253$ is reached. So for every $g>0$ some cutoff has $A=0.253$, and no integrable $c$ can be uniform over cutoffs. At the explicit time, D.11 would then compare with the free ratio at time $0.78\thinspace\tau$, which lies far above the ceiling.

The constant becomes large not because of the number of modes, but because one low mode is given a large coupling of its own.

## What this means for the route

1. **D.11 is the route to formalize.**
   - Of map 03's three comparisons, it is the only one whose constant depends on the spectrum alone, not on a transported frame. It can be tested, and its hypothesis stated, without auxiliary choices.
   - In every exactly solvable lattice it holds with room. $c$ is of order $z$ at weak coupling, and nothing beyond perturbation theory spoils it at any coupling.
2. **The leading order is already in the paper.**
   - Theorem D.10's thermal coefficient converges uniformly as the regulator is removed. That gives the D.11 inequality at leading order with $c=0$ and $b(y)$ of order $y$: the paper's "integrable term in $b(y)$".
   - What is missing is the remainder at fixed nonzero coupling, uniformly in the cutoff. On these complexes that remainder is tame at every coupling.
   - The refinement route of D.18–D.49 in the same revision ends at the same place: it bounds the summed second-order costs (D.58) and needs one nonzero physical coupling that works on all meshes. Exact lattices are where that regime can be computed outright, at least on small complexes.
3. **The failure mode is isolated.**
   - The constant is large only when a low mode has a large coupling of its own: Theorem D.16, and the calibration above.
   - Single insertions that change two cells did not produce it here. Neither did the genuine cubic (pair-creation) vertex of the tetrahedron surface, treated in the next section.
4. **The open input, in physical terms.**
   - Through $\partial_zH=(2/z)(K-P)$, D.11 asks for a one-sided bound on how much more magnetic than electric energy the low excitations carry, relative to the vacuum.
   - On the physical family the same identity holds at each cutoff, $\partial_yH=2(\partial_yz/z)(K-P)$, whenever the prescribed running acts through the bare coupling alone.
   - *Remark (heuristic, not used anywhere):* in the continuum this combination is the trace anomaly divided by the beta function. D.11 then asks that the low notes, measured in units of $1/R$, not fall faster than an integrable rate in the coupling as the sphere grows.

## Pair creation: the tetrahedron surface

**Why the complexes above have no pair creation.** Neither two-chord complex has a cubic vertex on the singlet sector.
- With two chords, every face's cubic term is a triple product of two vectors, $X\cdot[X,Y]=0$.
- The cubic part of the shared-link Casimir is the total momentum times the generator of global rotations, which annihilates singlets.

The Yang–Mills pair-creation vertex first appears when one face carries three independent chords. The smallest such complex is the surface of a tetrahedron: four triangles, six links, unit weights, face weight $b=1/2$.
- With a star tree at one vertex, the chords are the three links of the opposite triangle.
- The electric term is $T=3(J_a^2+J_b^2+J_c^2)-2(L_a\cdot R_c+L_b\cdot R_a+L_c\cdot R_b)$.
- The fourth face has holonomy $U_aU_bU_c$, whose cubic term is the triple product $x_a\cdot(x_b\times x_c)$.
- All three free frequencies are $1$. The first excited singlet level is sixfold at gap $2$, and one singlet sits at gap $3$ (the antisymmetric product of the three adjoint oscillators).

**Method.** With three chords the spin-network basis grows like the sixth power of the spin cutoff, so exact diagonalization cannot reach weak coupling. The slope $\kappa$ is a weak-coupling quantity, though, and second-order perturbation theory gives it exactly as $z\to0$.
- *Exact ingredients.* I use the exact left and right vector fields of $SU(2)$ in exponential coordinates. They preserve Haar measure, so the electric term becomes a sum of Weyl-symmetrized squares in flat space with no separate measure potential. The faces are expanded through the quaternion product.
- *Expansion.* With $x=zq$, the Hamiltonian is $H_0+zH_1+z^2H_2$. Here $H_1$ is cubic (pair creation), and $H_2$ is quartic plus curvature.
- *Second order.* On the singlet part of each free level, the shifts are the eigenvalues of $PH_2P-PH_1Q(H_0-E)^{-1}QH_1P$.

**Checks of the method.**
- It reproduces every exactly solved model: one plaquette $-5/16$ (also a one-line hand computation); disk $-0.61399$ and $-1.17777$ against $-0.6138$ and $-1.177$; sphere $-17/24$ and $-7/16$ against $-0.7084$ and $-0.4376$.
- The same tetrahedron with a different spanning tree (a path instead of a star) has a completely different split between kinetic and magnetic cubic terms. Every physical shift still agrees to $4\times10^{-15}$.
- The vector fields agree with finite differences of the group law, and the quaternion convention agrees with matrix products.

The gauge-fixing check caught one slip on the way. A sign in the quaternion cross product matters only for words with three chords, and it first produced a spurious very large compression ($-3.5$). The two trees disagreed until it was fixed.

**Result.** These are the second-order gap shifts, $G=G_0+\Delta z^2$, exact as $z\to0$.

| complex | cubic vertex on singlets | lowest cluster: $\Delta$ | $\kappa$ (cluster, explicit time, $z\to0$) | lowest state's rate | $\langle\theta_p^2\rangle/z^2$ | per unit fluctuation (cluster / lowest) |
|---|---|---|---|---|---|---|
| one plaquette | none | $-5/16$ | $0.3125$ | $0.3125$ | $0.75$ | $0.42$ / $0.42$ |
| disk | cancels | $-0.6140$ | $0.6140$ | $0.6140$ | $2.58$ | $0.24$ / $0.24$ |
| sphere | cancels | $-17/24$, $-7/16$ ($\times2$) | $19/36=0.528$ | $17/24=0.708$ | $1.50$ | $0.35$ / $0.47$ |
| tetrahedron surface | present | $-55/48$, $-37/48$ ($\times3$), $-19/48$ ($\times2$) | $17/24=0.708$ | $55/48=1.146$ | $2.25$ | $0.31$ / $0.51$ |

The sixfold level splits $1+3+2$, as the tetrahedral symmetry allows. The singlet at gap $3$ shifts by $-23/32$.

At the explicit time the cluster's splitting soon favours its lowest state. The effective slope $c_{\min}/z$ therefore grows from $0.709$ at $z=0.02$ to $0.73$ at $z=0.1$ and $0.91$ at $z=0.3$ (from the same second-order spectrum). By the same computation the disk gives $0.625$ at $z=0.1$, against $0.632$ from its exact run, and the sphere $0.534$ against $0.536$.

How the shifts divide between cubic and quartic parts depends on the gauge fixing; only the totals are physical. So "how much is pair creation" has no gauge-free answer. What does have one is the comparison: with the genuine cubic vertex present, the compression per unit of local fluctuation stays in the band set by the complexes without it.

## Scope

These are small complexes. They test whether the D.11 constant is local and how large it is, not the refinement limit of Statement 35. A finite family of complexes decides those complexes only.

What the computation shows is that the constant is set by the anharmonicity of the low excitations. The only way found, in the paper or here, to make it large is a low mode with a large coupling of its own.

## Files

- `scripts/lowest_note_d11_lattice.py`: one plaquette, separate cells, the drifting-width calibration and the explicit-time constants (`stage1`, `stage2`, `stage2b`, `explicit`).
- `scripts/lowest_note_d11_two_chord.py`: the coupled complexes (`check`, `converge`, `run disk|sphere`, `refine disk|sphere`).
- `scripts/lowest_note_d11_pert.py`: exact second-order shifts for any chord model, with the validation and gauge-fixing checks (`check`, `all`, or a model name). Its logs are `pert_check.log` and `pert_explicit_time.log`.
- `research/d11-small-lattices-20261227/`: the log of every run quoted here, with SHA-256 hashes in its README.
