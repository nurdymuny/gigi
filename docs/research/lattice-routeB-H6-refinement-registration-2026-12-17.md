# Route B, (H6): a concrete refinement family (registration)

Bee Rosa Davis · 17 December 2026 · **Registered before the proofs are written.** Follows Theorem B (`011a2c2a`, notation
corrected in `ab0799e3`). Geometry only, on paper: no spectral computation and no numerical run.

## In plain words

Theorem B needs a family of meshes that refine without limit while keeping their shapes and their neighbourhoods
uniformly controlled. Here I register a concrete family built from V2w, together with the properties that make Theorem B
apply to it. The construction:
1. Cut each flat tetrahedron of V2w into k³ smaller ones by Edelsbrunner and Grayson's edgewise subdivision.
2. Push every new vertex out radially onto the sphere.
3. Keep the connectivity as subdivided, and never rebuild a convex hull.

The family need not keep V2w's full symmetry group. A symmetry-preserving refinement is a separate question.

## The construction

**The base.** V2w's flat inscribed tetrahedra P, with vertices on S³. Each has its vertices in increasing global index,
which is the sorted tuple the code already uses.

**The k-th mesh T_k, for k ≥ 1:**
1. **Subdivide.** Replace each P by its k-th edgewise subdivision Esd_k P (H. Edelsbrunner and D. R. Grayson,
   *Edgewise subdivision of a simplex*), using P's vertex order. The new vertices are the points of P whose barycentric
   coordinates are multiples of 1/k.
2. **Normalise.** Replace each vertex w by ν(w) = w/|w|. Each small simplex s ∈ Esd_k P becomes the flat inscribed
   simplex s′ whose vertices are the normalised vertices of s.
3. **The cells.** The cells of T_k are the radial images of the s′, with the cell maps Φ_{s′} of the consistency note.
   The connectivity is that of the subdivision. No hull is recomputed.

**Facts used from Edelsbrunner–Grayson** (read on the page). Esd_k P is a subdivision of P into k³ simplices of equal
volume, in at most 3 congruence classes.
- **Shape.** The shape vectors of each small simplex are those of P, permuted and divided by k.
- **Face Lemma.** If a face τ of P has its vertices ordered as P orders them, then Esd_k τ ⊆ Esd_k P.
- **Translation Lemma.** Neighbourhoods of interior vertices are translates of one another.
- **Refinement Lemma.** Esd_ℓ Esd_k = Esd_{kℓ}.

## The properties to prove

| item | property |
|---|---|
| P0, conformity | the subdivided flat complex is a simplicial complex. Parents sharing a face subdivide it identically, by the Face Lemma under the global vertex order |
| P1, the spherical partition | normalising the vertices preserves each small simplex's positive cone. So the radial images of the s′ partition S³, T_k is a triangulation of S³ in Licht's sense, and (H2)(b) holds without any cone-sign check |
| P2, size and plane distance | each s′ is inscribed, with longest edge h_{s′} ≤ H_P/(k d_P). Here H_P is the parent's longest edge and d_P its plane distance. The circumradius obeys R_c(s′) ≤ (√6/2) σ(s′) h_{s′}, so d_{s′} = √(1 − R_c²) ≥ d₀ once k is large |
| P3, uniform shape regularity | sup_k σ(T_k) < ∞. By Edelsbrunner–Grayson, the flat small simplices come in finitely many shapes per parent, independent of k. The normalised s′ is a small perturbation of a linear image of s, controlled by the radial map's derivative bounds: condition number at most 1/d_P, and second derivatives bounded |
| P4, uniform adjacency | sup_k C_κ(T_k) < ∞. Interior vertex stars are translates of one configuration (Translation Lemma). A boundary star is a union over the finitely many V2w cells meeting at the vertex |
| P5, size comparison | sup_k C_ρ(T_k) < ∞, and the family is quasi-uniform: P3 plus V2w's fixed size ratios between neighbours |
| P6, the hypotheses | for k ≥ k*, the family {T_k} satisfies (H1)–(H3) and (H6), with constants independent of k. So Theorem B applies to it |

## What a proof would and would not give

**It would give** a concrete family, refining V2w, to which Theorem B applies, under ideal quadrature.

**It would not give:**
- preservation of the 2I × 2I symmetry, because the subdivision depends on the vertex order;
- nesting of the family beyond the relation k | k′, because normalisation happens between levels;
- certified vertex coordinates. Future certificates on these meshes would need exact or interval vertex coordinates.

**No runs.** Nothing is computed.

## Amendment 1 (17 December, made while writing the proof)

These corrections were made in the open, before the proof was finished. No registered conclusion changes.

1. **P2's size bound was wrong.** The registered h_{s′} ≤ H_P/(k d_P) fails for four of the six small shapes.
   - Those shapes have an edge (V_1 + V_3)/k, where V_1 + V_3 = (P_1 + P_3) − (P_0 + P_2) is twice the segment between
     the midpoints of opposite edges. That edge is not parallel to any edge of P.
   - For a regular parent, |V_1 + V_3| = √2 H_P.
   - The correct bound is h_{s′} ≤ c_P/(k d_P), with c_P = max(H_P, |V_1 + V_3|) ≤ 2H_P. Uniformity in k is unchanged.
2. **The nesting line is replaced.** When k divides k′, the spherical cells of T_{k′} refine those of T_k: that follows
   from the Refinement Lemma, because the cells depend only on cones. The flat cells and their Whitney spaces are not
   nested, because each fine cell has its own radial map. Theorem B uses no nesting.
3. **P4's route changes, not its claim.** It is proved by a direct count, at most 24 pieces of a parent at any vertex,
   instead of through the Translation Lemma.
