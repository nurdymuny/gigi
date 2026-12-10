# E0.3: the enlarged classical potential (first pass, round sphere)

Bee Rosa Davis · 7 December 2026 · Result for Stage E0.3 of the enlarged-slow-space registration
([`poincare-enlarged-slow-space-prereg-2026-12-07.md`](poincare-enlarged-slow-space-prereg-2026-12-07.md)).
Scripts and receipts are in `research/poincare-small-volume-20261206/`.

**Status.**
- This is the first pass, at $t=1$.
- It covers the truncation to sectors 0 and 12.
- The second pass (Result 3) adds sectors 20 and 24 by a **full relaxation**. That is stronger than the registered
  tree-level elimination about the valley, which I have still not run as written.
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

## Result 3: with sectors 20 and 24 free, the minimum collapses to energy 0.156, still a strict local minimum

**Setup** (`e03b_sectors.py`, `e03b_relax.py`).
- **Coordinates.** All 2I-invariant fields of sectors 0, 12, 20 and 24, each with multiplicity one: 540 real
  coordinates ($9+117+189+225$).
- **Quadrature.** The Hopf product rule with $98\times98\times25=240{,}100$ points. It is exact to degree 96, which
  covers $|F|^2$ for fields up to spin 12.
- **Gradient.** Exact, in adjoint form.
- **Start.** The sector-0+12 minimum of Result 2, mapped into the new basis by an orthogonal change of basis
  computed on the old exact rule. It reproduces $E=377.6216246852524$ to the last digit.

**At the start**, the gradient in sectors 0 and 12 is $1.3\times10^{-6}$, as it should be. Into sectors 20 and 24 it
is $447$ and $118$. The sector-12 field sources both new sectors, as expected.

**Relaxation** (L-BFGS-B, 119 iterations, `e03b_relax.txt`, end point `y540_end.npy`):

| | start | end |
| --- | ---: | ---: |
| energy (builder units) | 377.62 | **0.1555613530** |
| gradient | 447 | $5.1\times10^{-7}$ |
| background $M$ | $3.090\times$ rotation | $3.073\times$ rotation |
| $\|\psi_{12}\|$, $\|\psi_{20}\|$, $\|\psi_{24}\|$ | 11.45, 0, 0 | 12.60, 2.01, 0.45 |
| sector-12 field in the soft multiplet | 98.5% | 97.9% |

The energy falls by a factor of 2,400 and settles. The norms decrease with sector: 12.6, then 2.0, then 0.45.

**Its full Hessian** (`e03c_fullhess.py`, `e03c_fullhess.json`; all $540$ columns by central differences of the exact
gradient, $h=10^{-5}$, then diagonalised in full; the Lanczos route did not converge in 1.5 h and was stopped):
- symmetrisation error $1.4\times10^{-9}$, against a largest eigenvalue of $1296$;
- **exactly six** eigenvalues with $|\lambda|<1.2\times10^{-8}$: the same six symmetry modes as in Result 2;
- **no negative eigenvalue**;
- after the six, a clean gap. The lowest stiffness is $0.013843$ (three-fold), then $0.018539$ (two-fold),
  $0.021649$, and $0.061290$ (three-fold).

So within the 540-dimensional truncation the end point is again a **strict local minimum**, up to symmetry, at energy
$0.1556$. In BVQ units that is $0.0097$, about a tenth of the sphaleron's $0.094$. It is not zero, so it is not a gauge
copy of a flat connection.

**How to read it.**
- The sector-0+12 minimum at 377.6 was a shadow of the truncation. With the next two sectors free it falls almost to
  the floor, as I flagged was possible.
- What remains is small, and still a minimum. Two readings fit what I have:
  - (a) a genuine non-flat local minimum of the full theory, at low energy;
  - (b) the next shadow. The sector norms fall slowly (12.6, then 2.0, then 0.45), so sector 30 and beyond could
    drain the last $0.156$.
- I lean to (b), because the drop in each step is not yet geometric enough to call converged. The test is to add the
  next invariant sectors and watch the energy. If it heads to zero, this was a flat connection seen through a
  truncation, and its Chern–Simons value says which one. If it holds steady, (a) becomes a real claim.
- **For E2.** At $V\approx0.0097$ BVQ, $V/G$ is negligible on the whole grid. In this truncation the condensate costs
  almost nothing.

## Result 4: with sector 30 free, the energy falls again, by a factor of 15

**Setup** (`e03d_relax30.py`).
- Sector 30 (spin 15) has one 2I invariant, so it adds 279 real coordinates, 819 in all.
- The rule is $122\times122\times31=461{,}404$ points, exact to degree 120.
- `e03b_sectors.py` now builds the representation matrices in chunks.
- The 540-coordinate end point is mapped into the new bases. Every per-sector change of basis is checked orthogonal,
  and the mapped start reproduces $E=0.1555613530276828$ to $10^{-16}$.

**Relaxation** (166 iterations, `e03d_relax30.txt`):

| | 540 coordinates | 819 coordinates |
| --- | ---: | ---: |
| energy | 0.155561 | **0.010123** |
| gradient | $5.1\times10^{-7}$ | $9.3\times10^{-7}$ |
| $M$ | $3.073\times$ rotation | $3.076\times$ rotation |
| $\|\psi_{12}\|,\|\psi_{20}\|,\|\psi_{24}\|,\|\psi_{30}\|$ | 12.60, 2.01, 0.45, — | 12.59, 1.97, 0.52, **0.044** |

A sector-30 field of norm $0.044$ removes 93% of what was left. The sequence 377.6, then 0.156, then 0.0101 is
heading to zero.

**The end point is not a minimum.** Its full 819×819 Hessian (`e03e_fullhess819.json`) has:
- symmetrisation error $1.9\times10^{-9}$;
- the six symmetry zeros;
- **six negative eigenvalues**: $-0.00488$ (three-fold) and $-0.00263$ (three-fold).

L-BFGS-B stopped on its relative-reduction test at a shallow saddle. There is more downhill room, as the reading
of Result 3 predicted.

**The descent** (`e03h_descend819.py`, `e03h_descend819.json`, end point `y819_descended.npy`). One round stepped
along the most negative direction and relaxed again (14,675 iterations).
- The energy fell from $0.010123$ to **$0.007600$**, with gradient $8.5\times10^{-7}$.
- At the new point, all six former negative directions curve upward, with finite-difference Rayleigh quotients
  $2.27$–$3.53$. Because of that, the script stopped after this one descent: it attempts another round only when
  one of those six curves downward. **No second descent was attempted.** (An earlier version of this note said a
  second round had found no further decrease. That was wrong; corrected 9 December.)
- Those six checks do not establish a minimum. They probe six directions out of 819.
- The Chern–Simons value stays at $120\cdot\mathrm{CS}=-71.00001\equiv49$, so it is still $\beta$.
- **The full 819×819 Hessian at the new point** (10 December; `e03i_fullhess819_descended.py`,
  `e03i_fullhess819_descended.json`). It uses the same method as `e03e`: central differences of the exact adjoint
  gradient, h = 10⁻⁵, asymmetry 1.2 × 10⁻⁹.
  - **Six eigenvalues are zero** to within 6.4 × 10⁻⁹. These are the six symmetry directions, as at the point before
    the descent.
  - **The other 813 are all positive.** The smallest is 3.0 × 10⁻⁴, then 5.2 × 10⁻⁴ and 9.7 × 10⁻⁴; the largest is
    1,741.
  - **All six former negative directions are gone.** Before the descent they sat at −0.0049 (three-fold) and −0.0026
    (three-fold).
  - **So within this truncation the point is a local minimum,** modulo the symmetry.
  - **What this does not show.**
    - It holds for the 819-mode space (sectors 0, 12, 20, 24, 30) only. Modes outside it could still lower the energy,
      as they did at 377.6.
    - The Hessian is a finite-difference estimate, not a certificate.
    - The lowest curvatures are soft: 3 × 10⁻⁴ against a largest of 1,741.
    - The script's own summary counts 49 values as "near zero". That band is 10⁻⁴ × the largest eigenvalue (0.17), too
      coarse for these values, so I report the values themselves.

**Correction.** The `y540_start.npy` pushed with Result 3 was not the mapped start. It was left over from a first
attempt with a wrong change of basis; its energy is 14,655, not 377.6. Nothing in Results 3–4 used it:
`e03b_relax.py` rebuilds its start from `relaxed_point_t1.json` and asserts $E=377.62$. I have removed the file.

## Result 5: it is heading into β

**The Chern–Simons value** (`e03f_cs.py`). In this frame the CS form on $\theta^1\wedge\theta^2\wedge\theta^3$ is
$$
\omega=\epsilon^{ijk}A_i\cdot E_jA_k-\tfrac12\epsilon^{ijk}c_{jk}{}^{l}A_i\cdot A_l+2A_1\cdot(A_2\times A_3).
$$
That is $\langle A\wedge dA\rangle+\tfrac13\langle A\wedge[A\wedge A]\rangle$, with $F=dA+\tfrac12[A\wedge A]$ as the
energy uses it.

**Calibration.** On the homogeneous family $A_i=\lambda e_i$, $\omega=-6\lambda^2+2\lambda^3$, and the code
reproduces this at $\lambda=0,1,2$. The flat point $\lambda=2$ is $g^{-1}dg$ for the identity map, of degree 1.
It is left-invariant and descends to $2I\backslash S^3$ with CS $1/120$. Hence
$\mathrm{CS}=-\langle\omega\rangle/960 \pmod 1$, up to orientation. The same run gives the sphaleron at
$\lambda=1$, energy $1.5$, as a check.

| configuration | energy | $120\cdot\mathrm{CS}$ | nearest flat sector | distance (mod 1) |
| --- | ---: | ---: | --- | ---: |
| 540-coordinate end | 0.1556 | $-71.00040$ | $\beta$ ($49/120$) | $3.3\times10^{-6}$ |
| 819-coordinate end | 0.0101 | $-70.9999975$ | $\beta$ ($49/120$) | $2.1\times10^{-8}$ |

Since $-71\equiv49 \pmod{120}$, this is $\beta$. As the energy falls by 15, the distance to $\beta$ falls by 160.

**What it means.** The soft multiplet is the first step of a downhill road into $\beta$. That is the flat sector
the homogeneous nine-mode picture cannot reach, because no homogeneous field has its Chern–Simons value. So the
enlarged slow space does more than correct the old picture: it connects the region of the valley ray to the third
vacuum. That makes the height of the pass between $\alpha$ (or $\theta$) and $\beta$ the next number. It is
registered in [`poincare-pass-to-beta-prereg-2026-12-07.md`](poincare-pass-to-beta-prereg-2026-12-07.md)
and is running.

All of this is computed at $t=1$, in truncation, and is not certified.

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

1. **E0.3, third order.** Done for sectors 20 and 24 (Result 3). Next, add the next 2I-invariant sector, 30, and then
   32, from `y540_end.npy`. The quadrature must be exact to degree about 128.
   - The question is now sharp: does the energy $0.1556$ go to zero, and if so towards which flat sector by its
     Chern–Simons value?
   - The registered tree-level elimination about the valley is still owed as written.
2. **E0.4.** The slow-set rule, now informed by the 98.5% figure: the soft multiplet, plus a Born–Oppenheimer
   correction from the rest of sector 12 near large amplitude.
