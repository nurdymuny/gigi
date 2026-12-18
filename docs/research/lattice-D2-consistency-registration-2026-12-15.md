# D2: is the weighted Wilson Hessian consistent to second order on our meshes? (registration)

Bee Rosa Davis · 15 December 2026 · Registered before any computation. This is decision point D2 of the
[proof-route plan draft](lattice-proof-route-plan-draft-2026-12-15.md). It measures consistency only; it certifies
nothing.

## In plain words

**The two ways a discretization can converge.**
- **Consistency.** Applied to a smooth mode, the lattice operator gives back nearly the smooth answer, with an error
  that shrinks like h², h being the link length. This is the usual route to a convergence proof (step A1 of the plan).
- **Superconvergence.** Some schemes are only first-order consistent pointwise, yet their eigenvalues still converge
  fast, because the errors cancel on average.

The certified eigenvalue errors fell about h^2.1 to h^2.5 from level 1 to V2, and faster from level 1 to V2w. D2 asks
which of the two mechanisms is at work, because the proof has to use the right one.

## The measurement

**The fields.** The smooth 3⊠3 doublet at s = ½ (eigenvalue exactly 6), carried to each mesh by the bridge (the
transported smooth subspace of squares 1 and 2, the same code), as M₁-orthonormal fields Iu.

**Two residuals per mesh.** Both are taken in the slice: the gauge directions are projected out M₁-orthogonally.
- **strong:** ε_s = max over the doublet of ‖H Iu − 6 M₁ Iu‖_{M₁⁻¹} / ‖Iu‖_{M₁};
- **weak:** ε_w = the largest singular value of Vₖᵀ(H Iu − 6 M₁ Iu), with Vₖ the M₁-orthonormal lattice eigenvectors
  of the lowest k = 20 slice lines of the 3⊠3 block. This is the part of the residual that the low spectrum sees.

**The meshes:** level 0 (the 600-cell), level 1, V2 and V2w.

**The observed order** between two meshes is p = log(ε_coarse/ε_fine) / log(h_coarse/h_fine), with h the longest
geodesic link.

## Predictions

| | prediction |
|---|---|
| strong residual, well-centred family (level 0 → 1 → V2w) | first order or worse pointwise, p_s ≈ 1. Circumcentric diagonal stars are only first-order consistent on general meshes. Low confidence. |
| weak residual, same family | second order or better, p_w ≥ 1.7, matching the eigenvalue errors |
| V2 against V2w | V2's strong residual is larger, because V2 is not well-centred |

## What decides what

- **If p_w ≥ 1.7 on the well-centred family:** the plan's step A1 is right in a weak (dual) norm. The proof should
  bound the consistency error against low-mode test fields, not pointwise.
- **If p_s ≥ 1.7 too:** pointwise consistency holds, and the standard argument applies directly.
- **If p_w < 1.7:** the eigenvalue convergence comes from something these residuals do not see, and the plan's route A
  is re-examined before any proof work.

This is a measurement with floating-point residuals and no certification. It reports the four meshes' numbers, both
orders, and these readings.

## Results (15 December), as registered (`d2_consistency_registered.{log,json}`)

| mesh | h | strong residual ε_s | weak residual ε_w (registered) |
|---|---|---|---|
| level 0 | 0.62832 | 0.4686 | 0.4686 |
| level 1 | 0.38814 | 4.578 | 0.8073 |
| V2 | 0.19493 | 7.857 | 0.1906 |
| V2w | 0.18423 | 2.953 | 0.3323 |

**Orders:**

| step | p_s | p_w |
|---|---|---|
| 0 → 1 | −4.73 | −1.13 |
| 1 → V2w | 0.59 | 1.19 |
| 1 → V2 | −0.78 | 2.10 |
| 0 → V2w | −1.50 | 0.28 |

**Scored.**
- **Strong residual.** "First order or worse pointwise": worse. The pointwise residual does not converge: it grows from level 0, and on V2w it is first order at best (p_s = 0.59).
- **V2 against V2w.** "V2's strong residual is larger": yes, 7.86 against 2.95.
- **Weak residual.** "p_w ≥ 1.7 on the well-centred family": **no**, 1.19 from level 1 to V2w. By the registered rule, route A is re-examined.

## Amendment 1 (written after the registered results above): the registered weak measure, and a cleaner one

**What is wrong with the registered measure.** ε_w tests the residual against the lattice's own lowest 20 modes. Their
eigenvalues reach about 100 and grow as the mesh resolves more of the spectrum. So ε_w is roughly (the doublet's
overlap error) × (λ_high − 6): it mixes the convergence of the overlap with the mesh's spectral reach. It is not a
consistency measure. I should have seen that when registering it.

**Added, post hoc and labelled as such.** The energy consistency of the transported doublet: the Rayleigh-quotient error
R(Iu) − 6, its largest absolute value over the doublet (`d2_consistency_a1.{log,json}`).

| mesh | R(Iu) − 6 | order from the previous mesh |
|---|---|---|
| level 0 | 0.374, 0.415 | |
| level 1 | 0.0720, 0.0775 | 3.48 |
| V2 | 0.0157, 0.0168 | 2.22 (from level 1) |
| V2w | 0.0177, 0.0187 | 1.91 (from level 1) |

From level 0 to V2w the order is 2.53.

**The re-examination of route A that the registered rule calls for.**
- The scheme converges in the energy sense, at second order on every pair of meshes. The Rayleigh quotients of the
  interpolated smooth modes approach the eigenvalue like h².
- It does not converge pointwise. That is a known trait of DEC: dividing by small dual volumes amplifies local errors.
- This is the setting of the classical eigenvalue theory (Babuška–Osborn, Boffi), which needs approximability in the
  energy norm and discrete compactness, not pointwise consistency.
- So route A stands, with step A1 restated: **energy-norm consistency, not pointwise.** The plan is updated.
