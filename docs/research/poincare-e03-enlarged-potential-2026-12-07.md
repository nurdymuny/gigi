# E0.3: the enlarged classical potential (first pass, round sphere)

Bee Rosa Davis · 7 December 2026 · Result for Stage E0.3 of the enlarged-slow-space registration
([`poincare-enlarged-slow-space-prereg-2026-12-07.md`](poincare-enlarged-slow-space-prereg-2026-12-07.md)).
Scripts and receipts are in `research/poincare-small-volume-20261206/`.

**Status.**
- This is the first pass, at $t=1$.
- It covers the truncation to sectors 0 and 12.
- The registered tree-level elimination of sectors 20 and 24 is **not yet done**.
- Every energy below is computed, not certified.

## The evaluator

Fields on $2I\backslash S^3$ are written as $A_i=M_i+a_i(x)$:
- $a$ is a sector-12 field built from the 2I-invariant vector $u$ of the spin-6 representation:
  $a_i^c(x)=\sum_r\psi_{icr}\,h_r(x)$, with $h_r=\operatorname{Re}\langle u,R(x)w_r\rangle$ orthonormal.
- The energy $\langle\tfrac12\sum_{i<j}|F_{ij}|^2\rangle$ is integrated by a product rule in Hopf coordinates, with
  32,500 points (`e03_potential.py`).
- The integrand is a polynomial of degree at most 48, so the quadrature is exact.

**Controls** (`e03_soft_basis.py`):
- orthonormality to $10^{-15}$;
- homogeneous energy against the hash-checked builder to $4\times10^{-16}$;
- the exact Hessian in all 117 sector-12 coordinates against the builder's sector-12 slice spectrum to
  $2\times10^{-13}$, at two backgrounds including a Berger one.

## The slow space and its potential

**The slow space.** $S=$ (nine homogeneous modes) $\oplus$ (the nine-fold soft multiplet).
- At $t=1$ the multiplet is a fixed real 9-dimensional subspace of the 117 sector-12 coordinates. Its subspace
  distance between $\lambda=0.3$ and $\lambda=1.7$ is $10^{-14}$.

**An exact quartic polynomial.** $F$ is polynomial of degree 2 in $z=(M,\psi)$, with no constant term. So
$V_S(z)$ is an exact quartic, whose coefficients are Gram matrices of the linear and quadratic field arrays
(`e03_poly.py`, `poly_t1.npz`).
- It agrees with direct quadrature at random points, and its analytic gradient is checked.
- On the valley the soft Hessian block is exactly $144-44\lambda$: 122, 56 and 0 at $\lambda=0.5,2,36/11$.

**The instanton survives unchanged.**
- At $\psi=0$ the gradient in $\psi$ and the $M$–$\psi$ Hessian block vanish, to $10^{-14}$.
- In fact the gradient vanishes exactly: on the family, $d_A^*F$ is homogeneous (sector 0), which is orthogonal to
  sector 12.
- So the nine-mode family is an invariant set of the enlarged energy. Its ASD flow line from $\alpha$ to $\theta$ is
  still a solution in the larger space, with the same action $8\pi^2/(120g^2)$.

## Result 1: in the 18-dimensional truncation, the soft multiplet condenses first-order

Along $M=\lambda\mathbb 1$, the lowest local minimum over $\psi$ with $|\psi|>1$ (`e03_valley.py`,
`e03_valley.json`):
- **It first appears** between $\lambda=2.60$ and $2.64$, at $|\psi|\approx6.9$.
- **It drops below** $\psi=0$ at $\lambda_c\approx2.744$.
- Both are well before the $\psi=0$ instability at $\lambda^\ast=36/11\approx3.27$.
- The cubic term drives this.

**All critical points of $V_S$** (`e03_crit.py`, `crit_t1.json`; Newton from 1,500 starts in $|z|\le16$):

| energy | $\lvert\psi\rvert$ | $M$ (singular values) | index in 18 | |
|---|---|---|---|---|
| 0 | 0 | $1,1,1$ | 0 | $\alpha$ (orbit) |
| 0 | 0 | 0 | 0 | $\theta$ |
| 1.5 | 0 | $\tfrac12,\tfrac12,\tfrac12$ | 1 | the sphaleron |
| 535.37 | 9.95 | $2.96\times3$ | 0 | new minimum of $V_S$ |
| 555.93 | 7.61 | $2.66\times3$ | 1 | the saddle in front of it |

Energies are in builder units, where the sphaleron is $1.5$. There is no other zero-energy point, so no other flat
connection lies in $S$.

## Result 2: in the full sector 0 + 12 space, a genuine local minimum survives, with 98.5% of its field in the multiplet

**Leaving the 18-dimensional space.** The 18-dimensional minimum is not a critical point once the other 108
sector-12 directions are allowed: the gradient there is $252$ (`e03_relax.py`, `relax_t1.json`).

**Relaxing.** Relaxing in all 126 real coordinates (homogeneous plus all of sector 12), with exact energy and
gradient, takes **both** new points of the table to the **same** critical point (`relaxed_point_t1.json`):
- **energy** $377.62$;
- **background** $M=3.090\times$ a rotation, still on the valley ray;
- **field** $|\psi|=11.45$, with **98.5%** of it in the soft multiplet;
- **gradient** $1.3\times10^{-6}$.

**Its Hessian** in the 126 coordinates has no negative eigenvalues and exactly six zero modes. Those are the three
constant colour rotations and the three combined rotations, an isometry symmetry of the round sphere. The next
eigenvalues are $9.195$ (three-fold) and $17.84$. So within the 2I-invariant fields of sectors 0 and 12, the Yang–Mills
energy has an isolated **non-flat local minimum**.

The 18-dimensional Hessian at the truncated points (`fullhess_t1.json`) showed 6 and 7 descending directions in the
126 coordinates. Those points were not critical in the larger space, so the relaxation above, not that index, is the
meaningful test.

## What this does and does not show

- **The soft multiplet is the right first slow direction.** The relaxed structure lives 98.5% inside it. The
  18-dimensional truncation overestimates the energy there, 535 against 378. So at large amplitude, the remaining
  sector-12 components are needed as a correction, either Born–Oppenheimer or explicit.
- **The minimum may not survive more sectors.** The products of sector-12 fields source sectors 20 and 24. A
  positive-energy local minimum in a truncated theory can be the shadow of something that relaxes further once those
  sectors are free, including a gauge copy of a flat connection, which has zero energy. The registered tree-level
  elimination, then a full relaxation with sectors 20 and 24, decides it. Until then this is **a critical point of the
  sector-0+12 truncation**, nothing more.
- **Its scale for E2.** Builder energies are 16 times the BVQ normalisation, since the sphaleron is $1.5$ against
  $3/32$. So the relaxed structure sits at about $23.6$ in BVQ units, against the sphaleron's $0.094$. In the Stage 2
  Hamiltonian it enters as $V/G$. At the top of E2's grid, $G=10$, that is about $2.4$, comparable to the nine-mode
  zero-point energy. So it may be dynamically relevant there, and not at $G\le2$.
- **Only $t=1$ has been done.** Off the round sphere the multiplet is not a fixed subspace. The continuation needs
  E0.4's slow-set rule.

## Next

1. **E0.3, second order.** Add sectors 20 ($m_0=1$, 189 real coordinates) and 24 ($m_0=1$, 225). The quadrature must
   be exact to degree about 96, with about 470,000 points, so the gradient has to be chunked. Do the tree-level
   elimination about the valley, then a full relaxation from the sector-0+12 minimum. Report whether it survives,
   moves, or flows to zero energy.
2. **E0.4.** The slow-set rule, now informed by the 98.5% figure: the soft multiplet, plus a Born–Oppenheimer
   correction from the rest of sector 12 near large amplitude.
