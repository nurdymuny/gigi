# REG-1 passes: the instanton is regular against every perturbation in sectors up to 36

Bee Rosa Davis · 12 December 2026 · Scored against
[`poincare-instanton-regularity-R1-prereg-2026-12-11.md`](poincare-instanton-regularity-R1-prereg-2026-12-11.md)
(98dc335a) and its Amendments 1–2. Code: `reg1_regularity.py`. Receipt: `reg1_regularity.json` (63 minutes).

## Result

The deformation operator $\partial_\tau-K_{A(\tau)}$ of the α→θ instanton splits into one finite ODE operator per
Peter–Weyl sector. I computed the kernel and cokernel in every surviving sector $j\le36$ at three squashings:

| $t$ | Sector 0 (n = 12) | Sectors 12, 20, 24, 30, 32, 36 (n = 156 … 444) | Smallest singular value of $[U\,S]$ |
| --- | --- | --- | --- |
| 0.4 | kernel 1, cokernel 0, index 1 | kernel 0, cokernel 0, index 0 in every one | 0.815 (sector 0); 0.997–0.9996 otherwise |
| 1 | kernel 1, cokernel 0, index 1 | the same | 0.881; 0.998–0.9997 |
| 3 | kernel 1, cokernel 0, index 1 | the same | 0.924; 0.996–0.9995 |

**Exactly the registered prediction, in all 21 sector–squashing combinations.** The only deformation is the time
translation, in sector 0, and nothing is obstructed. The decaying subspaces from the two ends meet at nearly right
angles, which is far from the $10^{-6}$ threshold for a kernel.

## Controls

- **C0:** $K_j$ at $t=1$, $M=\lambda\mathbb 1$ equals F2's operator exactly.
- **Hermiticity:** exact.
- **C-trans** (Amendment 1, absolute residual): $8.2\times10^{-10}$, $6.8\times10^{-10}$ and $7.1\times10^{-10}$ for the
  sign $+1$, against 3.7, 2.5 and 1.3 for $-1$.
- **C-index:** the index is 1 in sector 0 and 0 everywhere else. That is the spectral flow, so F2-cert is reproduced
  room by room along the actual instanton.
- **The Amendment-2 reproduction control:** the Magnus run reproduces the slow DOP853 run's four completed sectors, with
  identical counts and singular values within $9.6\times10^{-7}$.

## The history, disclosed

1. **Run 1** miscounted the kernel. It printed an impossible cokernel of −1 on its first sector and was stopped; its
   log is kept.
2. **Run 2** (adaptive DOP853) was correct but took about 30 CPU-hours for four sectors, and was stopped. Its results
   are kept, and they became the reproduction control.
3. **Run 3** (fourth-order Magnus) is reported here.

## What it means

- **Index plus kernel.** With REG-0 (homogeneous uniqueness, exact) and Bee's t=3 transverse action Hessian (a single
  clock zero mode), the instanton from α to θ on the Berger–Poincaré sphere is **regular and locally unique up to time
  translation** against every perturbation in sectors up to 36, at the three squashings tested. That is the Floer
  picture made concrete: index 1, kernel 1, cokernel 0.
- **Not shown:**
  - sectors above 36. They are expected to be regular, because the gap grows like $j$, but this is not proved here;
  - squashings other than the three tested;
  - global uniqueness, meaning no distant instanton;
  - certification: these are floating-point computations with large margins, not interval enclosures.
