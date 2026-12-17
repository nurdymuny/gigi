# Route B, L1: the scheme's error against the exact Hessian on Whitney fields (registration)

Bee Rosa Davis · 17 December 2026 · **Registered before computing,** after review. The first draft (`9c31df79`) was
amended as the review required:
1. per-tetrahedron rounding enclosures of the scheme;
2. a written tensor remainder with a uniform denominator certificate;
3. a curvature-only control, and the two conformity facts cited;
4. explicit scoring.

Variant (c), the five meshes and the theorem target (convergence without a rate) are unchanged.

## In plain words

The convergence argument needs the scheme's forms to be close to the exact ones on every lattice field, not only on
interpolants of smooth fields. This check takes each lattice field X, rebuilds from it an honest field w(X) on the
sphere, and compares:
- the scheme's energy a_h(X, X) with the exact Hessian energy a(w, w) = ∫|d_A w|² + ⟨F, [w ∧ w]⟩;
- the scheme's 1-form mass m_h(X, X) with ∫|w|².

Each comparison is certified tetrahedron by tetrahedron, as a relative bound against a positive local norm. The worst
local bound is then a global bound, with no factor for the number of cells.

## What is pinned

- **The field.** w(X) = Σ_e X_e W_e:
  - the X_e are the edge values in the lattice gauge (one global frame);
  - the W_e are the Whitney 1-forms of the flat inscribed tetrahedra, carried to the sphere by radial projection.
- **The scheme.** Variant (c)'s local blocks, from k_average, cw_average and m1_average: the blocks the assembled K_W,
  C_W and M1W sum. Its quadrature, the symmetric 1536-point rule with its binary64 nodes and weights, is pinned as part
  of the scheme's definition. The exact scheme block is the exact-arithmetic value of that formula, on the exact
  geometry:
  - the exact points of the pinned construction on levels 0, 1 and V2w;
  - the binary64 points themselves on the moved meshes.
- **The exact forms.** Integrated over each pulled-back tetrahedron with the sphere metric and the background A = sθ
  at s = 1/2:
  - F(U, V) = (s² − s)[θ(U), θ(V)];
  - [w ∧ w](U, V) = 2 w(U) × w(V);
  - the bracket is [ξ·τ, η·τ] = (ξ × η)·τ in the TAU basis with −2 tr(τ_i τ_j) = δ_ij, as in the scheme.

  Gate W5 tests these conventions independently.
- **The norm.** N_t(X) = ∫_t (|d_A w|² + |w|²). It is positive definite on each tetrahedron's 18 edge values. The
  possibly indefinite Hessian energy is never used as the norm.
- **Not bounded in this run:** the 0-form (site) mass M0, which stays open.

## Conformity, proved and then checked

The comparison accounts for the whole variational error because w(X) is conforming (in HΛ¹ of the sphere), for two
reasons.

**The radial cells partition the sphere.**
- On levels 0, 1 and V2w the cells are the boundary facets of a convex polytope inscribed in S³. It contains the origin
  in its interior, because the vertex set is centrally symmetric (2I contains −1). The radial projection from an
  interior point maps the boundary of a convex body homeomorphically onto the sphere. So the images of the facets tile
  S³ with disjoint interiors.
- The moved meshes keep the unmoved connectivity, so that argument does not apply directly. There, gate W0a certifies
  that every tetrahedron's cone determinant det[X0, X1, X2, X3] has the same sign. Then the radial map from the
  triangulated 3-sphere to S³ is an orientation-preserving local homeomorphism of degree 1, hence a homeomorphism.

**Shared-face traces agree.** The tangential trace of a Whitney 1-form on a face depends only on that face's edge
values and the face itself (Whitney 1957; Arnold, Falk and Winther, *Acta Numerica* 2006, P₁⁻Λ¹ is HΛ-conforming). Two
tetrahedra sharing a face share that flat face, and one radial map carries the whole polytope surface to the sphere.

**The numerical checks are implementation checks, not the proof.** W0 compares the two traces at sample points on
shared faces. W0a checks the cone signs and that the total enclosed volume contains 2π².

## The reference, enclosed independently of the quadrature being tested

On each flat tetrahedron x = X0 + Eξ, with ξ in the reference tetrahedron and d_t the distance from the origin to the
tetrahedron's 3-plane, every integrand is a rational function P(ξ)/(x·x)^k:
- the volume element is √det Γ · d_t / (x·x)²;
- the inverse metric is (x·x)(Γ⁻¹ + Γ⁻¹Eᵀx xᵀEΓ⁻¹ / d_t²), with Γ = EᵀE;
- θ(∂_a) = coords(qm(x)† qm(E_a)) / (x·x);
- the Whitney forms are affine.

**The rule.** Collapsed (Duffy) coordinates u ∈ [0, 1]³, with ξ1 = u1, ξ2 = u2(1 − u1), ξ3 = u3(1 − u1)(1 − u2). The
Jacobian (1 − u1)²(1 − u2) is included in the integrand. On each coordinate, an N-point Gauss–Legendre rule, with N = 8
on levels 0 and 1 and moved level 1, and N = 5 on V2w and moved V2w. The nodes and weights are enclosed rigorously by
interval Newton iteration, and every operation runs in midpoint–radius arithmetic.

**The remainder** (Trefethen, *SIAM Review* 50 (2008), Theorem 4.5, eq. (4.14)). For the (n+1)-point Gauss rule on
[−1, 1], if f is analytic with |f| ≤ M in the region bounded by the ellipse with foci ±1 and semi-axes summing to
ρ > 1, then |I − I_n| ≤ 64M / (15(1 − ρ⁻²) ρ^{2n+2}). With N = n + 1 points, mapped to [0, 1], this becomes
½ · 64M / (15(1 − ρ⁻²) ρ^{2N}).

**Applied one coordinate at a time.** The telescoping

I − Q₁Q₂Q₃ = (I₁ − Q₁) I₂I₃ f + Q₁(I₂ − Q₂) I₃ f + Q₁Q₂(I₃ − Q₃) f

bounds the error by Σ_k ½ · 64 M_k / (15(1 − ρ_k⁻²) ρ_k^{2N}), because:
- the Gauss weights are positive and sum to 1 on [0, 1];
- M_k bounds |f| when u_k ranges over the filled ellipse and the other two coordinates over real [0, 1].

For matrix integrands the bound is applied entrywise, with M_k bounding every entry.

**The denominator, certified per coordinate, uniformly in the other two.** The collapsed map is affine in each u_k, so
with u_k complex and the others real:
- x = x_R + i x_I;
- x_R = X0 + Eξ_R lies in the tetrahedron's 3-plane, so |x_R| ≥ d_t;
- x_I = Im(u_k) E ∂ξ/∂u_k, where ∂ξ/∂u_k depends only on the other two coordinates.

So |x·x| ≥ Re(x·x) ≥ d_t² − b_k² max|E ∂ξ/∂u_k|², with b_k = (ρ_k − ρ_k⁻¹)/4 the half-height of the ellipse on
[0, 1], and the maximum taken over the other two coordinates in [0, 1]².
- **The certificate.** This lower bound is certified positive, with ρ_k chosen per tetrahedron so that it is at least
  d_t²/2. The real lower bound on x·x is not used for this.
- **M_k.** It is bounded by multiplying the certified bounds of each factor: the Jacobian, the Whitney forms, |x|,
  |θ| ≤ 2√3 |x||E_a| / |x·x|, the inverse metric and the volume element.

## The certificate, and what is scored

**The scheme's blocks.**
- For each tetrahedron, the scheme's 18×18 blocks are enclosed in midpoint–radius arithmetic before assembly:
  - S_t, the energy, k_average plus cw_average;
  - M_t, the mass, m1_average.
- The enclosure covers the pinned rule on the exact geometry, the link transports with their certified deviation, and
  every rounding of the local computation.
- The reference blocks A_t (energy), N_t (norm) and L_t (mass, ∫_t|w|²) are enclosed as above.

**The two local bounds.**
- **Energy.** ε_t is certified so that ε_t N_t − (S_t − A_t) and ε_t N_t + (S_t − A_t) are both positive definite for
  every member of the enclosures. This uses verified inertia on the midpoint matrices, with all radii in the
  perturbation.
- **Mass.** μ_t is certified with L_t ∓ (M_t − L_t) in the same way.
- **A cell that does not close is reported as unresolved,** and no assembled bound is substituted.

Then, over all resolved cells:
- |a_h(X, X) − a(w, w)| ≤ (max_t ε_t)(‖d_A w‖² + ‖w‖²);
- |m_h(X, X) − ‖w‖²| ≤ (max_t μ_t)‖w‖².

**Lower bounds.** For the cells with the largest floating values, the floating extreme eigenvector v of each local
pencil gives an enclosed Rayleigh quotient |vᵀ(S_t − A_t)v| / vᵀN_t v. Its lower end is a certified lower bound on that
mesh's worst local relative error, and the same goes for the mass.

**Every mesh reports** the certified interval [lower, upper] for the worst local relative energy error and for the
worst local relative mass error.

## Gates

| gate | check | tolerance |
|---|---|---|
| W0, conformity (implementation) | for random X, the tangential traces of w from the two tetrahedra on sampled shared faces agree, on all five meshes | relative 10⁻¹² |
| W0a, the partition | every cone determinant has the same certified sign, and the enclosed total volume contains 2π², on all five meshes | exact signs; enclosure |
| W1, the curl density | the reference's coordinate formula for d_A w on a Whitney field against tiny-loop linearised holonomy of the same field, at random points in level-1 tetrahedra | relative 10⁻⁷ |
| W2, the reference | the radii of A_t, N_t and L_t, including the remainder, on every tetrahedron | relative 10⁻⁴ |
| W3, the sums | per-tetrahedron scheme midpoints sum to X·(K_W + C_W)·X and X·M1W·X for random X | relative 10⁻¹⁰ |
| W4, the untwisted control | at s = 0 (levels 0 and 1) the scheme is untwisted Whitney with curvature zero, and differs from the exact forms only by its quadrature | certified max_t ε_t and max_t μ_t at most 10⁻⁶ |
| W5, the curvature control | at s = 1/2, at 20 random points, for left-invariant w with random coefficients: (a) the second ε-difference of the tiny-loop curvature of A + εw (nonlinear transport), against 2 w(e_i) × w(e_j); (b) half the second ε-derivative of the tiny-loop Σ\|F(e_i, e_j)\|², against the reference density \|d_A w\|² + ⟨F, [w ∧ w]⟩, so that a wrong sign or factor in the curvature term fails | relative 10⁻⁴ |

## Predictions (level 1 → V2w and moved level 1 → moved V2w; level 0 reported)

| item | prediction |
|---|---|
| R1 | W0, W0a and W5 pass, and every cell of the five meshes is resolved |
| R2, a certified fall on the symmetric family | the certified upper bound for V2w's worst local energy error, times 1.6, is at most the certified lower bound for level 1's; the same for the mass |
| R3 | on the moved family both worst local errors are larger: the certified lower bound on the moved mesh exceeds the certified upper bound on the unmoved mesh at the same level |

## The two targets, kept separate

- **Target 1, the tested meshes.** The certified constants. If the certified mass bound is below 1, it is also a
  positive lower mass bound.
- **Target 2, the theorem.** ε and μ must tend to zero along a shape-regular family. That needs a written proof of
  ε_t, μ_t ≤ C h_t. This check gives certified evidence on two steps, not the proof.

## Not in scope

- Discrete compactness (step 3).
- The rate.
- M0.
- The quantum track.

## Amendment 1 (17 December, before the full run)

**In plain words.** Once the remainder was written down, three of the registered rule sizes could not meet W2: the
denominator certificate caps the ellipse, and the integrand behaves like a degree-8 polynomial in each collapsed
coordinate. I resized the rule from the a-priori bound alone, switched to an elementary and slightly larger form of the
remainder, and fixed the choices the registration left open. I also record, in the open, what I computed while testing
the code.

1. **Rule sizes.** N is now chosen per mesh from the a-priori remainder only: geometry, with no block integrated and no
   scheme block touched. It is the smallest candidate, at least the registered N, for which every tetrahedron's
   remainder is at most 10⁻⁶ of a floating scale of its block (the integrand at the centroid, over 6). Receipt:
   `research/lattice-bridge-20261214/routeB_L1_crime_plan.json` (`routeB_L1_crime.py plan`).

   | mesh | registered N | worst ratio at the registered N | N now | worst ratio now |
   |---|---|---|---|---|
   | level 0 | 8 | 6.31·10⁻⁴ | 12 | 4.03·10⁻⁹ |
   | level 1 | 8 | 2.72·10⁻⁸ | 8 | 2.72·10⁻⁸ |
   | V2w | 5 | 1.84·10⁻⁴ | 6 | 7.72·10⁻⁷ |
   | moved level 1 | 8 | 7.56·10⁻⁷ | 8 | 7.56·10⁻⁷ |
   | moved V2w | 5 | 8.19·10⁻⁴ | 7 | 3.78·10⁻⁸ |

2. **The remainder constant.** I use the elementary form of the bound. On [−1, 1],
   |I − I_n| ≤ 8M / ((1 − ρ⁻¹) ρ^{2N}). It follows from three facts:
   - Bernstein's coefficient bound |a_k| ≤ 2Mρ^{−k} (Trefethen, *Approximation Theory and Approximation Practice*,
     Thm 8.1);
   - exactness to degree 2N − 1;
   - positive weights summing to 2, so that |I(T_k) − I_n(T_k)| ≤ 4.

   On [0, 1] it becomes 4M / ((1 − ρ⁻¹) ρ^{2N}). It is larger than eq. (4.14) by a factor (15/8)(1 + ρ⁻¹) ≤ 3.75, so
   the change is outward. It also does not lean on the sharper constant, which the 2008 paper proves only in part and
   attributes to Rabinowitz.
3. **Choices the registration left open.**
   - **M_k.** A product of certified bounds on each factor over a box that contains the ellipse; the box's real extent
     follows the ellipse and its imaginary half-height is ρ's minor semi-axis. The bound on |x| uses the affine
     structure: the real part at the box's corners plus the imaginary part. |θ̃(x, v)| ≤ 2√3|x||v| holds because each
     coefficient matrix is 2 × a signed permutation (Cauchy–Schwarz). Complex quantities are bounded by
     |Re| + |Im|.
   - **The sign test's ladder.** ε_k = ε_float(1 + p_k) + b·2^k, with p_k ∈ {10⁻⁶, …, 1} and
     b = 2·(the radii's 2-norm bound at ε_float) / λ_min(N_t). The first ε_k that certifies is reported. A cell where
     none certifies is unresolved. The same holds for μ with L_t.
   - **Lower bounds.** In every chunk of 1,000 cells, the 12 cells with the largest floating values.
   - **W2.** Measured per block and cell as the largest entry radius over the largest entry modulus.
   - **dev_U at s = 0.** Taken as zero: the background there is exactly the identity, which `prep` checks.
4. **What I computed before this amendment.** While testing the code I ran the comparison on 20 level-0 cells and 30
   level-1 cells, at the earlier trial sizes (N = 12 and 10), and the gates W0, W1 and W5 on a few points.
   - Certified worst local energy errors were 5.79 (level 0) and 22.2 (level 1), upper bounds rounded up. The mass
     errors were 0.404 and 0.575.
   - The s = 0 control on 20 level-0 cells gave 6.1·10⁻⁹ (energy) and 4.5·10⁻⁶ (mass, with a certified lower bound of
     4.47·10⁻⁶).
   - The gates gave W0 1.92·10⁻¹⁵, W1 1.9·10⁻⁸ and W5 at most 2.21·10⁻⁹.
   - On the level-1 test cell with the largest error, the extreme mode was 99.9% an untwisted local gradient. It
     carried a scheme curl energy of 22.0 against an exact |d_A w|² of 0.0502 (floating values), in units of N_t.

   These are test values, not results; the full run recomputes everything. This amendment changes only the
   reference's rule size and remainder constant, which set the enclosures' radii, not their midpoints. **The
   predictions R1–R3 and the gates stand as registered.**
