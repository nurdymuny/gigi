# Route B, L2: the twisted 1-form mass is uniformly equivalent to the Whitney mass (lemma, with a registered check)

Bee Rosa Davis · 17 December 2026 · The first of the mesh-uniform mass estimates that the slice lemma and the spectral
argument need ([review under Amendment 4](lattice-routeB-registration-2026-12-15.md)). The statement and proof are
below. The numerical check at the end was registered before computing.

## In plain words

Variant (c) measures a field on the edges with a twisted mass, M1W. Before pairing the edge values of each tetrahedron,
it rotates them into a common frame by the background's transports. The untwisted Whitney mass M1 does the same
pairing without the rotations, and it is the L² product of the Whitney 1-forms on the sphere, up to quadrature.

The lemma says the two agree to within a factor 1 ± δ, with δ bounded by an explicit constant times the mesh size. The
constant depends only on the shape of the tetrahedra and the size of the connection, not on the number of cells. The
bound is relative inside every tetrahedron, so it carries over to the whole sphere unchanged.

## Statement

Take a triangulation of S³ by flat tetrahedra inscribed in the sphere, pulled back to the sphere radially. Take the
background A = sθ in the lattice gauge, with link transports U_e. For a tetrahedron t:
- M1_t is the 6×6 scalar Whitney 1-form mass of t, in the pulled-back sphere metric;
- κ_t = ‖|M1_t|‖₂ / λ_min(M1_t), where |·| takes absolute values entrywise;
- ε_t = max over the 24 orderings σ and the edge pairs p, q of ‖R_{σp}ᵀ R_{σq} − I‖₂. Here R_{σp} is the 3×3 carry of
  edge p to the ordering's base vertex, as in `routeB_m2.m1_average`: a product of at most two link adjoints Ad(U_e).

Let δ_h = max_t κ_t ε_t. Then for every edge field X,

(1 − δ_h) XᵀM1X ≤ XᵀM1W X ≤ (1 + δ_h) XᵀM1X,

and ε_t ≤ 4 h_t + O(h_t²), where h_t is the longest geodesic edge of t. So δ_h ≤ 4 κ h + O(h²), with κ = max_t κ_t.

## Proof

Fix t and an ordering σ, and write X_p for the 3-vector on edge p of t. The ordering contributes
Σ_{p,q} M1_t[p,q] (R_p X_p)·(R_q X_q) = Σ_{p,q} M1_t[p,q] X_pᵀ R_pᵀR_q X_q. Subtract the untwisted contribution
Σ_{p,q} M1_t[p,q] X_p·X_q, and bound the difference using ‖R_pᵀR_q − I‖ ≤ ε_t:

|Σ_{p,q} M1_t[p,q] X_pᵀ(R_pᵀR_q − I)X_q| ≤ ε_t Σ_{p,q} |M1_t[p,q]| |X_p| |X_q| ≤ ε_t ‖|M1_t|‖₂ Σ_p |X_p|².

The untwisted contribution is Σ over the three components of the quadratic form of M1_t. So it is at least
λ_min(M1_t) Σ_p |X_p|², and the difference is at most κ_t ε_t times it. Averaging over the 24 orderings keeps the
bound. Summing over tetrahedra gives the statement, because the twisted and untwisted forms are both sums of their
per-tetrahedron contributions, and every per-tetrahedron bound is relative to the same tetrahedron's untwisted
contribution. No constant grows with the number of cells.

**The bound on ε_t.** Each carry is a product of at most two link adjoints, so R_pᵀR_q is a product of at most four.
In the lattice gauge, U_e = exp(½ log(x⁻¹y)) for the edge from x to y. Its adjoint is a rotation by the edge's
geodesic length θ_e, so ‖Ad(U_e) − I‖₂ = 2 sin(θ_e/2) ≤ θ_e ≤ h_t. A product of four rotations each within h_t of I
is within 4h_t + O(h_t²) of I. ∎

## What it gives and what it does not

- **It gives** a mesh-uniform equivalence of the twisted mass with the untwisted Whitney mass, with an explicit
  first-order constant. The constant is uniform over any family of meshes with κ bounded, which is a shape-regularity
  hypothesis.
- **It does not give:**
  - the equivalence of the untwisted M1 with the exact L² product, which is the quadrature of the sphere-metric
    integrals, a separate estimate;
  - the 0-form mass M0W, which has no twist and needs only that quadrature estimate;
  - the 2-form face-value form inside K_W. The same rotation argument should apply there, but it is not written here;
  - discrete compactness.

## The check (registered before computing)

On the five meshes (levels 0 and 1, V2w, and the two moved meshes), at s = 1/2:
- κ and ε_h, computed exactly from the mesh and the transports;
- the bound δ_h = max_t κ_t ε_t;
- the actual deviation δ = max |μ| over the generalized eigenvalues μ of (M1W − M1, M1), by floating extreme
  eigenvalues with residuals.

| item | prediction |
|---|---|
| N1, the lemma | δ ≤ δ_h on every mesh |
| N2, the transport bound | ε_h / h ≤ 4.1 on every mesh |
| N3, first order | δ falls between 1.6× and 2.6× per step on both steps (level 1 → V2w, moved level 1 → moved V2w) |

N1 and N2 follow from the proof, so a failure would mean an error in the proof or in the code. N3 is a prediction: the
bound is first order, and nothing in the ordering average should cancel the first-order rotations. Edges read at
different vertices are rotated relative to each other by a link transport.

## Results of the check (17 December)

**Receipts** (in `research/lattice-bridge-20261214/`):
- `routeB_L2_mass.py` → `routeB_L2_mass_{a,2w,2wm}.{json,log}`;
- the scoring, `routeB_L2_mass_score.py` → `routeB_L2_mass_score.txt`.

| mesh | h | δ (actual) | δ / h | bound δ_h | κ max | ε / h max |
|---|---|---|---|---|---|---|
| level 0 (not scored) | 0.6283 | 0.24086 | 0.383 | 2.575 | 3.353 | 1.2225 |
| level 1 | 0.3881 | 0.24372 | 0.628 | 6.528 | 18.933 | 1.0370 |
| V2w | 0.1842 | 0.097986 | 0.532 | 2.990 | 17.853 | 1.0608 |
| moved level 1 | 0.4856 | 0.30570 | 0.630 | 128.29 | 340.188 | 1.0751 |
| moved V2w | 0.2347 | 0.15450 | 0.658 | 52.007 | 317.444 | 1.0668 |

| registered | outcome |
|---|---|
| N1: δ ≤ δ_h on every mesh | **met** |
| N2: ε_h / h ≤ 4.1 on every mesh | **met** (1.2225 at the most) |
| N3: δ falls between 1.6× and 2.6× per step | **met**: 2.487× (level 1 → V2w), 1.979× (moved) |

**In plain words.**
- **The twisted and untwisted masses differ by about 0.6h.** The actual deviation falls at first order, with a steady
  constant δ/h = 0.53–0.66 on all four scored meshes, as the lemma's form says.
- **The lemma's explicit constant is far too pessimistic to be useful yet.**
  - The bound uses each tetrahedron's shape constant κ_t. That is about 18 on the symmetric meshes and above 300 on
    the moved ones, where the random moves leave a few badly shaped tetrahedra.
  - So δ_h exceeds 1 on every mesh here, where the lower bound (1 − δ_h) becomes vacuous. The lemma is valid, but it
    yields an equivalence only once 4κh < 1, well below these mesh sizes.
- **The next narrow step is to sharpen the constant, not to change anything else.**
  - The crude move is bounding Σ|M1_t[p,q]||X_p||X_q| by the shape constant.
  - The sharp per-tetrahedron constant is ρ_t = max |eig(M1W_t − M1_t, M1_t)|, the local 18×18 pencil. It is still
    relative inside each tetrahedron, so it still sums with no loss in the number of cells, and it is computable.
  - The shape hypothesis then enters only through how ρ_t/h_t is bounded.

**On the solver.** LOBPCG stopped at its 2,000-iteration cap on level 1 and V2w, with relative residuals up to 8.0·10⁻⁸
in the returned pairs. Its values are Rayleigh quotients, which can only underestimate the extreme deviation; the
lemma's bound is at least 10× larger on every mesh, so N1 does not depend on that accuracy.

## Check 2: the certified local constant (registered 17 December, before computing)

**Why.** The first check's deviations came from LOBPCG, a Ritz method. A Ritz estimate suggests the true deviation but
does not certify it, because it can miss the extreme that has to be bounded. This check certifies both sides of the
local inequality directly on the small matrices.

**What is certified.** For every tetrahedron t of the five meshes, at s = 1/2, take the scheme's local 18×18 matrices
as computed: M1_t = (scalar sphere-metric Whitney mass) ⊗ I₃, and M1W_t, the 24-ordering average of the carried form.
A two-sided bound

(1 − ρ_t⁻) M1_t ≤ M1W_t ≤ (1 + ρ_t⁺) M1_t

is certified by proving two 18×18 matrices positive definite: (1 + ρ_t⁺)M1_t − M1W_t and M1W_t − (1 − ρ_t⁻)M1_t. The
proof uses `routeB_newchart.verified_inertia`, which includes the rounding of forming each matrix. The values ρ_t^± are
the floating extremes of the local pencil, pushed out by a relative 10⁻⁶. Write ρ_t = max(ρ_t⁺, ρ_t⁻).

The certificate is for the local matrices as the scheme computes them. Their distance from exact-arithmetic
quadrature is the separate operator bound already in the replacement-chart receipts (‖δM‖ at most about 3·10⁻¹¹),
far below any margin here.

**The two targets, reported separately.**
- **Target 1, a check on the tested meshes.** If ρ = max_t ρ_t < 1, summing the local inequalities gives a certified
  positive lower bound XᵀM1W X ≥ (1 − ρ) XᵀM1 X on that mesh.
- **Target 2, what the theorem needs.** The bound must tend to zero along a refinement family. The lemma proves
  ρ_t ≤ κ_t ε_t ≤ 4 κ_t h_t + O(h_t²), which tends to zero for a shape-regular family (κ bounded). The check reports
  max_t ρ_t / h_t per mesh as evidence about the sharp constant. Evidence on four meshes is not the proof.

| item | prediction |
|---|---|
| C1 | both sides are certified in every tetrahedron of all five meshes |
| C2 | ρ < 1 on level 1 and V2w (target 1 met on the symmetric family) |
| C3 | on the moved meshes, ρ ≥ 1: a few badly shaped tetrahedra keep the certified local bound above 1, even though the global deviation is small |
| C4 | max_t ρ_t / h_t on V2w is at most 1.2× its value on level 1 (a bounded sharp constant along the unmoved step) |
| consistency | the certified ρ is at least the first check's Ritz deviation on every mesh (local bounds imply the global one) |

