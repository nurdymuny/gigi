# Route B, L2: the gauge slice (registration)

Bee Rosa Davis · 17 December 2026 · Registered before computing. This is the obligation that
[Amendment 4](lattice-routeB-registration-2026-12-15.md) names as open for the convergence theorem.

## In plain words

The slice is the set of fields perpendicular, in the scheme's mass, to the gauge directions. A convergence theorem
needs the gauge constraint to stay uniformly well conditioned as the mesh refines:
- the gauge operator's lowest eigenvalue must not drift towards zero;
- its low spectrum must converge to the smooth one without extra levels.

This check measures that low spectrum for variant (c) on all five meshes and compares it with the exact smooth
spectrum.

**An exact identity, checked before registering.** For a smooth adjoint field ξ, the twisted de Rham map of D_Aξ is
exactly −Gξ, where (Gξ)_e = ξ_x − Ad(U_e)ξ_y is the lattice gauge map. This is the fundamental theorem of calculus for
covariant derivatives along each edge, and it held to 1.2·10⁻¹⁵ on 60 level-1 edges. So the gauge map itself carries
no approximation; only the masses do.

## The smooth reference

On D_ℓ ⊠ D_r, with r in ℓ ⊗ 1, the covariant Laplacian D_A*D_A on adjoint functions at the background A = sθ has
eigenvalue 4[(1 − s)ℓ(ℓ+1) + s·r(r+1) + (s² − s)·2].
- **The derivation.** In the left-invariant frame, D_k = 2(J_k + sT_k), with J the right-regular spin and T the colour
  spin 1, both scaled to the same Lie algebra. Then (J + sT)² = (1 − s)J² + s(J + T)² + (s² − s)T².
- **Two checks.** At s = 0 it reduces to the scalar Laplacian's 4ℓ(ℓ+1), and at s = 1 (pure gauge) to 4r(r+1).
- **At the midpoint s = 1/2** it is 2(ℓ(ℓ+1) + r(r+1) − 1), the same form as the Hessian's.

The lowest values, with multiplicity (2ℓ+1)(2r+1):

| (ℓ, r) | value | multiplicity |
|---|---|---|
| (1/2, 1/2) | 1 | 4 |
| (0, 1) and (1, 0) | 2 | 6 |
| (1, 1) | 6 | 9 |
| (1/2, 3/2) and (3/2, 1/2) | 7 | 16 |

So the smooth counts below 1.5, 2.5, 6.5 and 7.5 are 4, 10, 19 and 35. The value is positive everywhere, so there
are no zero modes, as the paper's injectivity argument requires.

## What is computed

- **The operator.** For variant (c) at s = 1/2, the lowest 40 generalized eigenvalues of Δ_h = GᵀM1W G against the
  site mass M0W:
  - M1W is the scheme's twisted 1-form mass;
  - M0W is the sphere-metric Whitney 0-form mass, times I₃.
- **The meshes.** Levels 0, 1 and V2w, moved level 1 and moved V2w.
- **The solver.** Floating shift-and-invert at zero, with residual checks. This is numerical evidence for a lemma,
  not a certificate.
- **A normalization control at s = 0.** The same masses without the twist. Its spectrum must approach the scalar
  Laplacian's: 0 three times (the constants), then 3 twelve times.

## Gates

| gate | check | tolerance |
|---|---|---|
| H0, exactness | the twisted de Rham map of D_Aξ against −Gξ, three random smooth fields, 200 edges per mesh | relative 10⁻¹² |
| H1, the mass | 1ᵀ M0 1 for the scalar 0-form mass against 2π² | relative 10⁻⁸ |
| H2, the solver | every computed pair: ‖Δv − μ M0 v‖ / ‖Δv‖ | 10⁻⁸ |
| H3, normalization | at s = 0, on level 1 and V2w: the three lowest within 10⁻¹⁰ of 0, the next twelve within 10% of 3 | as stated |

## Predictions (scored on level 1 → V2w and moved level 1 → moved V2w)

| item | prediction |
|---|---|
| Q1, uniform stability | the lowest eigenvalue is at least 0.9 on every scored mesh |
| Q2, no extra levels | the counts below 1.5, 2.5, 6.5 and 7.5 are 4, 10, 19 and 35 on every scored mesh |
| Q3, convergence | the errors of the two lowest cluster means (\|mean − 1\| over the lowest 4, \|mean − 2\| over the next 6) fall by at least 3× on both steps |

## What the outcomes mean

- **Q1 and Q2 hold.** The gauge operator is uniformly stable on these meshes, with no extra low levels. That is the
  numerical side of the gauge-slice lemma. The proof can rest on the exact identity above and the approximation of the
  masses.
- **Q1 fails.** The constraint loses stability as the mesh refines, and the slice argument fails as stated.
- **Q3 fails while Q1 and Q2 hold.** Convergence without second order, which is enough for the convergence theorem.
