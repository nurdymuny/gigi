# Route B: a convergence theorem through Whitney finite elements (registration)

Bee Rosa Davis · 15 December 2026 · Registered before any route-B computation. This follows the
[proof-route plan](lattice-proof-route-plan-draft-2026-12-15.md) after D3: a symmetric, well-centred refinement family
exists at levels 1 and 2 only. So the asymptotic theorem should not depend on well-centredness.

## In plain words

**Why the theorem goes through a second scheme.**
- The weighted Wilson scheme uses diagonal Hodge stars (DEC). Its convergence theory for 1-forms in 3D needs
  well-centred meshes, which we cannot refine symmetrically past level 2.
- Whitney finite elements, with consistent mass matrices in place of the diagonal stars, have a mature eigenvalue
  theory (FEEC, discrete compactness) that needs no well-centredness.

**The plan, in three parts.**
1. **Define the Whitney–Wilson scheme.** It is the same discrete curvature, which is the linearised plaquette holonomy
   (the twisted coboundary). It has the same gauge map. Its stars are the consistent Whitney mass matrices.
2. **Prove its convergence** (B1).
3. **Certify, on the meshes we compute** (level 1 and V2w), that its low spectrum agrees with the weighted Wilson
   spectrum (B2).

**What the theorem covers.** It is about the Whitney scheme. Its link to our scheme is certified agreement on two
meshes, not a theorem about our scheme. That is weaker than route A would have been, and it is stated as such.

## B1: the theorem, outline

| step | content | source |
|---|---|---|
| T1 | the twisted Whitney complex of su(2)-valued forms, with bounded commuting cochain projections, at a smooth background connection | Christiansen–Halvorsen; Arnold–Falk–Winther |
| T2 | discrete compactness, hence eigenvalue convergence without spurious modes, for the mixed (gauge-slice) eigenproblem | Boffi (2010); Christiansen–Winther |
| T3 | the background's curvature term as a compact, zeroth-order perturbation | standard |
| T4 | the inscribed polytope standing in for S³, a geometric crime of order h² | Holst–Stern |
| T5 | the O(h²) rate from energy-norm approximability, as D2 measured for the Wilson scheme (orders 1.9–2.5) | Babuška–Osborn |

**First task:** read the theorem statements in T1–T4 and record their hypotheses verbatim before any proof work. This is
the plan's D1.

## B2: the computation

**M1, the flat check (s = 0, the trivial connection).**
- Assemble the Whitney 1- and 2-form mass matrices on level 0, level 1 and V2w, and solve the Maxwell eigenproblem in
  the gauge slice.
- **Validation.** The DEC version of the same code (diagonal stars) must reproduce the Wilson scheme's s = 0 lowest
  line on level 1 (4.0731, stage B) up to its convention factor. The Whitney mass matrices must satisfy dG = 0 and be
  symmetric positive definite.
- **Gate.** The lowest line approaches the smooth 4.
- **Prediction.** The Whitney errors fall like h² across the three meshes, with an order of at least 1.7. They are
  comparable in size to the Wilson errors.

**M2, the sphaleron (s = ½).**
- The Whitney–Wilson Hessian at the restricted midpoint, on level 1 and V2w.
- The 14 lines below 19.5, with the sweep's certified counts, the block structure and the naming.
- **Gate.** The counts equal the smooth counts in every block, as for the Wilson scheme.

**M3, certified agreement.** For each of the 14 lines on level 1 and V2w, the certified Whitney and Wilson enclosures
and their distance. Both must approach the smooth values. The registered claim is about the two meshes only.

## Predictions

| | prediction |
|---|---|
| M1 | Whitney lowest line within 0.1 of 4 on level 1; order ≥ 1.7 from level 1 to V2w; no spurious mode below 8 |
| M2 | S1 counts equal the smooth counts on both meshes; Whitney errors within a factor of 3 of the Wilson errors, either sign |
| M3 | Wilson and Whitney differ on each line by less than the larger of their two errors against smooth |
| B1 | T1–T4 cover the round-sphere case after the literature check; T1's twisted bounded projections are the riskiest step |

## What the outcome means

- **M1–M3 pass:** on our two meshes the Wilson scheme agrees, certified, with a scheme whose convergence is a theorem
  once B1 is written. That is the strongest statement available without well-centredness.
- **M1 fails:** the Whitney implementation is wrong, or the geometric crime dominates. Fix it before M2.
- **M2 or M3 shows a disagreement:** a finding about the Wilson scheme, reported as such.

## M1 results, 15 December (`routeB_m1.{py,log,json}`)

**Validation.**
- D₁D₀ = 0 exactly on every mesh, and the mass matrices are symmetric to 10⁻¹⁵.
- Per tetrahedron, D₁ᵀM₂D₁ equals the directly integrated curl·curl of the Whitney 1-forms to 6·10⁻¹⁶.
- The DEC version of the same code reproduces the Wilson scheme's s = 0 lowest lines to every printed digit:
  4.422291 on level 0 and 4.073142 on level 1, as in stage B. The convention factor is exactly 1.

**The flat Maxwell spectrum** (smooth: 4, multiplicity 6; next 9):

| mesh | h | Whitney lowest line | DEC (Wilson) lowest line | lines below 8 |
|---|---|---|---|---|
| level 0 | 0.62832 | 4.566934 | 4.422291 | 6 and 6 |
| level 1 | 0.38814 | 4.111907 | 4.073142 | 6 and 6 |
| V2w | 0.18423 | 4.025896 | 4.017551 | 6 and 6 |

**Orders, from the lowest-line error:**

| | level 0 → 1 | level 1 → V2w |
|---|---|---|
| Whitney | 3.37 | **1.96** |
| DEC | 3.64 | **1.92** |

**Gate:** pass. The Whitney lowest line approaches 4 with the right multiplicity, and nothing spurious appears below 8.

**Predictions:**

| registered | outcome |
|---|---|
| within 0.1 of 4 on level 1 | **missed narrowly**: 0.112 |
| order ≥ 1.7 from level 1 to V2w | met: 1.96 |
| no spurious mode below 8 | met |
| errors comparable to Wilson's | met: Whitney's are 1.5× DEC's on both level 1 and V2w, same sign |

**Note.** The V2w assembly took 35 minutes, from a per-tetrahedron Python loop. M2 has 3×3 twisted blocks, so it needs
a vectorised assembly.

## Amendment 1, 16 December: the twist and the curvature term (before any s = ½ spectrum)

Made before any eigenvalue of the Whitney scheme at s = ½ was computed.

**1. The twist.** The registration did not fix how su(2)-valued fields at different vertices are compared inside a
tetrahedron.
- **What failed.** A first construction carried every field to the tetrahedron's lowest-index vertex. It failed the
  equivariance check (7.7·10⁻⁵): with curvature present, carrying a field along different links differs at O(F h²), so a
  rule based on vertex labels breaks the symmetry. It was never used for a spectrum.
- **The rule now.** For each of the 24 orderings of a tetrahedron's vertices:
  - read each edge field at the edge's first vertex in that ordering;
  - read each face field (the linearised holonomy, with its loop in that order) at the face's first vertex;
  - carry all of them along one link to the ordering's first vertex;
  - pair them with the scalar Whitney masses.

  The 24 results are averaged.
- **Consequence.** Every term is an exact L² pairing in a star gauge of the tetrahedron, so the twisted 1-form mass M1W
  is positive definite.
- **The Wilson curl·curl part.** It is made canonical the same way: K_DEC is the average of |L X|² over each triangle's
  three base points. The Wilson remainder R = H − K_DEC is then canonical too. R holds the curvature coupling and the
  cos φ corrections.

**2. Two variants.**

| variant | Hessian | role |
|---|---|---|
| (a) | K_W + R: Whitney curl·curl, Wilson curvature coupling (diagonal-star quadrature) | a diagnostic that isolates the mass matrices; reported without a gate |
| (b) | K_W + C_W: every star a consistent Whitney mass | **the Whitney–Wilson scheme of B1**; M2's gate and M3 apply to it |

**The Whitney curvature coupling in (b).** C_W = Σ_T ∫_T ⟨F_W, [a_W ∧ a_W]⟩, averaged over the 24 orderings, where:
- a_W is the twisted Whitney interpolant of the link fields;
- F_W is the Whitney 2-form interpolant of the face curvatures F_f, where F_f is the log of the face holonomy, taken in
  the face's orientation at its first vertex and carried as above;
- the integrals are exact: they are cubic in the barycentric coordinates.

With (b), the theorem needs no separate quadrature lemma for the curvature term. The normalisation follows the Wilson
expansion: its coupling is the diagonal-star quadrature of the same integral, Σ_t ⋆₂(t) F_t · ∫_t [a ∧ a].

**3. The gauge slice.** Gᵀ M1W X = 0. This is the same mixed formulation as the Wilson scheme, with ⋆₁ replaced by M1W.

**4. Certification.**
- Counts are certified as in the sweep: bordered inertia, rounding and basis error.
- They also need operator bounds for M1W, K_W, C_W and K_DEC, from midpoint–radius arithmetic over the inputs' error
  bounds.
- Until those bounds exist, counts are reported as floating, and M2's gate is scored only on certified counts.

**5. Checks passed before any spectrum** (level 1, `routeB_m2.py`):

| check | result |
|---|---|
| s = 0 identities: M1W = M1⊗I₃, K_W = D₁ᵀM₂D₁⊗I₃, K_DEC = H, R = 0 | all ≤ 9·10⁻¹⁶ |
| single-tetrahedron brute force, from SU(2) matrices and central differences of real holonomies | 2.4·10⁻¹¹ (the differencing error) |
| equivariance under six group elements | ≤ 4.2·10⁻¹⁴ |
| local gauge covariance under a random transformation at every vertex | ≤ 6·10⁻¹⁶ |
| M1W symmetric and positive definite | yes; smallest eigenvalue 0.0256 |

## Results so far (16 December)

- **M2 and M3:** [results](lattice-routeB-M2-results-2026-12-16.md).
  - The certified M2 gate and the naming pass on both meshes.
  - The factor-3 prediction fails, and M3 as registered fails.
  - The Whitney scheme carries the inscribed polytope's positive bias.
- **B1, the literature check:** [results](lattice-routeB-B1-literature-2026-12-16.md).

## Amendment 2, 16 December: variant (c), the sphere's metric (before any s = ½ spectrum of it)

**Why.**
- **M2** found that variant (b) carries the inscribed polytope's positive bias.
- **B1** found that the literature (Licht §8; Holst–Stern) handles exactly the sphere's metric pulled back to each
  tetrahedron.
- **An exploratory flat check** (the addendum to the [M2 results](lattice-routeB-M2-results-2026-12-16.md)) showed that
  this metric removes the bias and, on V2w, is the closest of the three schemes to smooth on every flat cluster. That
  check ran before this amendment, and it informed the predictions below. No s = ½ spectrum of (c) has been computed.

**Variant (c).** It is (b) with every metric quantity taken from the sphere.
- **Unchanged from (b):** the twist, the lattice coboundary (the linearised holonomies), the face curvatures F_f, and the
  form of the gauge slice.
- **Changed:** every Whitney mass, and the curvature coupling's integral, uses the sphere's metric, pulled back by the
  radial projection x ↦ x/|x|.
- **The formulas.** In each tetrahedron, write x = x₀ + E y, with E the matrix of edge vectors. The pulled-back metric is
  G = (EᵀE − c cᵀ)/|x|², with c = Eᵀx/|x|. With the Whitney forms' y-components (covectors c_p for 1-forms, proxies
  w_f for 2-forms):
  - 1-form masses: ∫ c_pᵀ G⁻¹ c_q √det G dy;
  - 2-form masses: ∫ w_fᵀ G w_h / √det G dy;
  - curvature integrals: ∫ w_fᵀ G (c_p × c_q) / √det G dy.
- **The integration rule is part of the scheme.** It is Stroud's conical product rule with 4 Gauss–Jacobi points per
  direction, averaged over the 24 vertex orderings: 1,536 points, exact for polynomials of degree 7 in y.
  - The averaging makes each tetrahedron's masses independent of vertex labels.
  - The rule's error against exact integration is O(h⁸) relative and is not counted as an error of the scheme.
- **The gauge slice:** Gᵀ M1W⁽ᶜ⁾ X = 0.

**Role.** (c) is proposed as the scheme of B1 in place of (b). That choice is open for review. (b)'s results stand as
recorded.

**Checks before any spectrum.**
- With the Euclidean metric in place of G, the formulas must reproduce the exact Whitney masses and curvature integrals.
- The total pulled-back volume must be 2π², to the rule's accuracy.
- The s = 0 identities.
- Equivariance and local gauge covariance.
- M1W⁽ᶜ⁾ must be positive definite.

**Predictions.**

| item | prediction |
|---|---|
| (c)1 | floating counts equal the smooth counts in all 41 blocks, on both meshes (the certified M2 gate for (c) is scored only after its operator bounds exist) |
| (c)2 | on V2w, (c)'s error is smaller than (b)'s on all 10 lines |
| (c)3 | on V2w, (c)'s largest error over the 14 lines is below 0.03 |
| (c)4 | on level 1, (c)'s errors on the lines at 13, 14 and 17 are negative (the flat pattern) |
| (c)5 | naming: every line below 19.5 named by overlap (sin θ ≤ 0.05) on both meshes |

The factor-3 comparison with Wilson and the same-side test are reported without a prediction.
- **Variant (c), amendment 2:** [results](lattice-routeB-variant-c-results-2026-12-16.md), floating point.
  - 4 of 5 predictions hold.
  - On V2w, (c) is as accurate as the Wilson scheme.

## 16 December: variant (c) adopted

**The decision.** I adopted variant (c) as the scheme of B1, the theorem's scheme. Variant (b)'s results stand as
recorded.

**The certification of (c)** follows amendment 1, item 4, unchanged:
- the operator bounds come from midpoint–radius arithmetic through the whole quadrature;
- the rule's binary64 points and weights are exact, as part of the scheme;
- the Whitney forms' values at the rule's points are computed exactly in rational arithmetic, then rounded with a recorded
  radius.

**Scoring.** M2's gate (certified counts in all 41 blocks, on both meshes) and M3's enclosures are scored for (c).

## Amendment 3, 16 December: R1, the rate without symmetry (registered before computing)

**The question.**
- B1 found that, in general, the lattice twist and the Whitney 2-form interpolation are only first-order consistent. Our
  meshes are highly symmetric, and symmetry can cancel the first-order terms.
- My own reading is that the 24-ordering average cancels the leading O(h) term of the twisted coboundary locally, in every
  tetrahedron, with or without symmetry. That is unproven.
- R1 asks whether variant (c)'s behaviour survives when the symmetry is broken.

**The meshes.** Level 1 and V2w, with the same links, triangles and tetrahedra, but every vertex moved.
- **The displacement.** Each vertex moves by a random tangent vector:
  - its direction is uniform in the tangent space;
  - its length is ε ℓ_v u^{1/3}, where ℓ_v is the vertex's shortest link and u is uniform on [0, 1];
  - ε = 0.2, and the seed is 2026.
- **Then:** each vertex is projected back to the sphere.
- **Check:** every tetrahedron must keep its orientation; the smallest volume ratio is reported.

**The background.** The same prescribed restricted midpoint U_e = exp(½ θ_e u_e), computed from the moved vertices.

**The scheme and the solve.**
- The scheme is variant (c), exactly as adopted.
- There are no symmetry blocks, so the full slice problem is solved: shift-invert Lanczos at σ = −3, with a bordered
  sparse factorisation that imposes Gᵀ M1W X = 0.
- The lowest 135 eigenvalues are grouped, in order, by the smooth multiplicities below 19.5:
  - 1 at −2, 4 at 1, 18 at 6, 16 at 7, 10 at 10, 32 at 13, 30 at 14, 24 at 17.
  - The grouping is checked by the gaps between groups.

**Controls.**
- The unmoved level 1, through the same full-space solver, must reproduce variant (c)'s block lines with their
  multiplicities, to 10⁻⁸.
- At s = 0, the moved meshes' flat errors at 4 and 9 must fall by a factor of at least 3 from level 1 to V2w. That is
  standard finite element theory, which needs no symmetry.

**Predictions** (on the moved meshes, at s = ½):

| item | prediction | basis |
|---|---|---|
| R1-a | the cluster-mean errors at −2 and at 1 fall by a factor of at least 3 from level 1 to V2w (unmoved, (c) fell 5.31 and 5.73 times) | the local cancellation argument above |
| R1-b | on V2w, the largest cluster-mean error over the eight smooth levels is below 0.05 (unmoved: 0.016) | the same |
| R1-c | the clusters split on the moved meshes, and their spreads shrink from level 1 to V2w | a broken symmetry |

**What the outcome means.**
- **If R1-a fails, with ratios near the mesh ratio 2.1:** the first-order term is real, and the theorem's rate is h, not
  h², unless symmetry is part of its hypotheses.
- **If R1-a holds:** the second-order behaviour does not come from the mesh symmetry.
- Either way, the outcome is evidence for the theorem's rate, not a proof of it.

## 16 December, later: certification moves to the replacement chart

The reduced-basis review on `docs/lattice-bridge-paper` (registration `2b8f203d`, results `5c469506`) found that the old
basis-error bound is unjustified. Every route-B certificate so far used that bound, so each is conditional on it. That
covers variant (b)'s M2 gate and enclosures, and variant (c)'s level-1 certificate.

**What M2's gate and M3's enclosures now require.** Each variant's reduced pencils are reassembled in the replacement
chart. The error budget then carries:
- the review's basis distances;
- the rounding of the lift's floating evaluation;
- the operator bounds (midpoint–radius, unchanged);
- the reduced-assembly rounding.

Every inertia sign is checked again, at the count cutoffs and at the enclosure endpoints. The old margins are not
reused. Like the review, this is conditional on the exact group action on the mesh incidence.

**Results in the replacement chart (16 December):** [results](lattice-routeB-newchart-results-2026-12-16.md).
- All three schemes pass on both meshes: every count is certified and every line enclosed.
- M2's gate for (c) passes.
- The registered comparisons are unchanged.

## Amendment 4, 17 December: the theorem's first target

Recorded after the [L1 results](lattice-routeB-L1-results-2026-12-16.md), including the local-versus-global check.

**The first target is convergence without a rate, for variant (c) as certified.**
- **What convergence needs.** It needs every consistency error to tend to zero, together with uniform gauge stability
  and discrete compactness.
- **What L1 shows locally.** Per tetrahedron:
  - the twist part (the face errors) is second order;
  - the curvature and interpolation parts fall faster than first order.
- **So the open obligation for convergence is the gauge slice (L2), not the curvature term.**

**The second-order rate is a conjecture,** supported by the global numbers but not by any local mechanism for the
curvature term. Before any change of scheme, the discrete Bianchi identity is to be tested as the source of the global
cancellation. Variant (c′), with the exact F, is deferred until a rate theorem is attempted. Nothing certified changes.

**Review, 17 December.** I keep variant (c) and aim for convergence without a rate. Two points of discipline for the
proof:
- **The global norm.** Local consistency errors getting smaller is encouraging, but they must tend to zero in the global
  norm used for the spectral argument, as the number of cells grows.
- **The tested meshes.** The gauge results support the slice lemma on those meshes. They do not replace mesh-uniform
  mass estimates and discrete compactness.

That is a reason to keep the next proof step narrow, not to change schemes or chase a rate. The missed count in L2 stays
in the record: on the coarse meshes some of the expected modes sit above the cutoff, which is different from finding
spurious modes below it.

