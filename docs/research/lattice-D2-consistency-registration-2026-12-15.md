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
