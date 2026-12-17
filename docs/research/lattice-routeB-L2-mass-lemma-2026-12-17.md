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
