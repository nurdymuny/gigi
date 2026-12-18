# Route B, (H6): the refinement family (proof)

Bee Rosa Davis · 17 December 2026 · Registration `d4871f4c`, with Amendment 1, which I made while writing this proof and
appended to the registration. Follows Theorem B (`011a2c2a`, notation corrected in `ab0799e3`). Geometry only, on paper:
no spectral computation and no numerical run.

## In plain words

Theorem B holds for any family of meshes whose shapes and neighbourhoods stay under uniform control. Here I show that one
concrete family does:
1. cut each tetrahedron of V2w into k³ pieces by Edelsbrunner and Grayson's edgewise subdivision;
2. push the new vertices out to the sphere.

Every hypothesis of Theorem B then holds with constants that do not depend on k. So Theorem B applies to this family as
k → ∞.

Three facts carry the proof.
- **Pushing a vertex out along its own ray does not change the cone it spans.** So the cells still tile the sphere
  exactly, and nothing has to be checked.
- **Each parent tetrahedron's pieces come in at most six shapes.** The shapes are the same for every k, only shrunk by
  1/k. Pushing a piece onto the sphere bends it by an amount that shrinks with the piece, so the shapes stay uniformly
  good.
- **At most 24 pieces of one parent share a vertex.** So every vertex has a bounded number of neighbours, whatever k is.

**One registered bound was wrong, by a factor of at most 2.** Some pieces have an edge that is not parallel to any edge
of the parent. Amendment 1 corrects the bound. No conclusion changes.

## 0. Notation and inputs

**The base.** V2w has 84,000 flat tetrahedra P with vertices on S³ (incidence registration, row I2). The code stores each
P with its vertices in increasing global index, P_0 < P_1 < P_2 < P_3 (sorted tuples, `routeB_m2.tets_of`). For each P:
- **shape vectors:** V_i = P_i − P_{i−1}, for i = 1, 2, 3;
- **plane distance:** d_P > 0, the distance from 0 to P's 3-plane, so d_P ≤ |x| ≤ 1 on P;
- **longest edge:** H_P;
- **the seven vectors:** the sums Σ_{l∈S} V_l over nonempty S ⊆ {1, 2, 3}. Six of them are P's edges. The seventh is
  V_1 + V_3 = (P_1 + P_3) − (P_0 + P_2), twice the segment joining the midpoints of the opposite edges P_0P_2 and P_1P_3;
- **c_P and ℓ_P:** the largest and smallest lengths of the seven vectors.
  - c_P = max(H_P, |V_1 + V_3|). By the four-point identity,
    |V_1 + V_3|² = |P_1P_0|² + |P_1P_2|² + |P_3P_0|² + |P_3P_2|² − |P_1P_3|² − |P_0P_2|² ≤ 4H_P², so c_P ≤ 2H_P.
  - ℓ_P > 0 because P is nondegenerate.
- **the six shapes:** for each permutation π of {1, 2, 3}, the simplex S_π with vertices 0, V_{π(1)},
  V_{π(1)} + V_{π(2)} and V_1 + V_2 + V_3. Write h_π for its longest edge, ρ_π for its inradius, and σ_π = h_π/ρ_π.

Also let N_0 be the largest number of V2w tetrahedra sharing a vertex. All of these are properties of the fixed base mesh.
They are finite and positive, and none depends on k. I do not evaluate them here.

**V2w tiles the sphere.** Step 2's gate W0a, the partition, certified two things on V2w (`routeB_L1_crime_score.log`):
- one oriented cone sign on every cell;
- a total spherical volume enclosing 2π².

That is the standard certificate that the radial images tile S³: one sign makes every local degree positive, and the
total volume makes the degree 1. So the radial map ν(x) = x/|x| is a homeomorphism from |V2w|, the union of the flat
cells, onto S³. In particular, two parents meet exactly in a common face.

**Provenance limits of W0a (added after the referee report, 17 December).**
- **What the recipe checks exactly, in integer logic** (`coherent_orientation`): every triangle lies in exactly two
  tetrahedra, the induced orientations are opposite, and every tetrahedron is reached, so the complex is connected.
- **Three limits.** The V2w statement therefore holds according to receipt W0a.
  - **The tetrahedron list is not hashed.** It is regenerated at run time by a binary64 convex hull
    (`stageD_level2.ComplexV2`), and no hash of it is recorded.
  - **The per-cell arrays are not archived.** The cone determinants and cell volumes exist only in the local, uncommitted
    parts (`routeB_L1_crime_parts/2w_sh_*.npz`).
  - **The volume endpoints are not outward-rounded.** They were formed in round-to-nearest arithmetic with an allowance
    for the floating sum. That is immaterial here, because the degree argument needs only a total volume below 4π².
- **For an exact seed, such as the 600-cell boundary,** the family and Theorem B's application are unconditional.
- **A check that would make V2w unconditional, not yet registered or run:**
  - write the sorted tetrahedron list to a file and hash it;
  - check the cycle and the orientation in integer logic;
  - check the signs of the 84,000 cone determinants in interval arithmetic on the exact recipes;
  - bound Σ_K (det Γ_K)² / (6 |det X_K|³) < 4π² in interval arithmetic. This bounds the total spherical volume, because
    each cell's spherical volume is at most vol(K̂)/d_K³.

**Resolved by an exact certificate (V2w seed certificate, registered `69f099e5`).** For the V2w list rebuilt and
hashed there (SHA-256 `b4f8d318…` for the tetrahedra, `d4769c56…` for the vertex recipes), Proposition 7.2's conditions
are certified exactly: incidence, coherent orientation, all 84,000 cone signs, and the volume sum S ≤ 19.8226 < 4π².
V2w is therefore an unconditional seed for that list. The hash does not identify the earlier, unrecorded list used by
W0a.

**Corroboration of Amendment 1.** Tinarrage (arXiv:2606.25854, §1.2.1, Eq. (2)) states the sharp edgewise bound: the
largest child diameter is min{1, ⌊(d+1)/2⌋/k} times the parent's. In dimension 3 that is 2/k, the factor c_P ≤ 2H_P
gives.

**Imported, read on the page.**
- **Edelsbrunner and Grayson, *Edgewise subdivision of a simplex*** (the scanned copy at Bee's link):
  - the construction Esd_k;
  - the Subdivision, Counting, Measuring, Face, Refinement and Translation Lemmas;
  - from the proof of the Independence Lemma: each small simplex's shape vectors are P's, permuted and divided by k.
- **Licht, arXiv:2310.14276v2, §3.1–3.2:**
  - the triangulation axioms (a)–(d);
  - h_T = diam_g T for a positive-dimensional simplex T, and for a vertex V, h_V = the smallest h_T over
    positive-dimensional simplices containing V;
  - C_κ(T) = max over T of #{S : S ∩ T ≠ ∅}, counting simplices of every dimension;
  - C_ρ(T) = max of h_T/h_F over simplices T and their subsimplices F.
- **The derivative bounds of C2 §2:**
  - Dν(x) = (I − x̂x̂ᵀ)/|x|, so ‖Dν(x)‖ = 1/|x|;
  - for v parallel to P's 3-plane and x ∈ P, |Dν(x)v| ≥ (d_P/|x|²)|v| (§2(b));
  - ‖D²ν(x)‖ ≤ 6/|x|² (§2(d));
  - Ciarlet's bound σ_min(E_K) ≥ ρ_K/√2.

**The family.** To build T_k:
- replace each P by Esd_k P, taken in P's vertex order;
- replace each vertex w by ν(w);
- each small simplex s becomes the inscribed flat simplex s′ on the normalised vertices, with cell map
  Φ_{s′}(ξ) = ν(q_0 + E′ξ), as in C2.

T_1 is V2w itself. No hull is computed.

## 1. The radial normalisation (Lemma R)

For x and y in one parent P:
- **(R1) Cones.** cone{ν(w_0), …, ν(w_3)} = cone{w_0, …, w_3}, because each generator is only rescaled by a positive
  number.
- **(R2) Lipschitz.** |ν(x) − ν(y)| ≤ |x − y|/d_P. The segment [x, y] lies in P, where ‖Dν‖ = 1/|x| ≤ 1/d_P.
- **(R3) Co-Lipschitz.** |ν(x) − ν(y)| ≥ d_P|x − y|.
  - Let θ be the angle between x and y, and δ the distance from 0 to the line through x and y. Twice the area of the
    triangle (0, x, y) is both |x||y| sin θ and |x − y| δ.
  - The line lies in P's 3-plane, so δ ≥ d_P. Also |x|, |y| ≤ 1. Hence sin θ ≥ d_P|x − y|.
  - Finally |ν(x) − ν(y)| = 2 sin(θ/2) ≥ sin θ.

## 2. The pieces of one parent (Lemma E)

Fix P and k.

**(E1) Six shapes.** Every 3-simplex s of Esd_k P is a translate of S_π/k for some π.
- Its vertices are Q_0 and Q_i = Q_0 + (1/k) Σ_{l≤i} V_{π(l)}, because its shape vectors are V_{π(i)}/k (E–G).
- So each edge is 1/k times a sum of consecutive V_{π(l)}, which is one of the seven vectors of §0.

Hence, for every k:
- the longest edge is h_s = h_π/k ≤ c_P/k;
- every edge is at least ℓ_P/k;
- the inradius is ρ_π/k, so h_s/ρ_s = σ_π.

**(E2) At most 24 pieces at a vertex.** A piece with the point v as its i-th vertex and with shape π has vertices
v + (1/k)(Σ_{l≤j} V_{π(l)} − Σ_{l≤i} V_{π(l)}), for j = 0, …, 3. So it is determined by (π, i), and at most 6·4 = 24
pieces of Esd_k P have v as a vertex. That is the familiar 4! of Kuhn's triangulation; only the upper bound is used.

**(E3) A complex.**
- E–G define a subdivision so that the 3-simplices and their faces form a simplicial complex. Their Subdivision Lemma
  proves Esd_k P is one, through the criterion that the relative interiors are pairwise disjoint and cover P.
- Why that criterion is enough: let A and B meet, and take x in the relative interior of the convex set A ∩ B.
  - x lies in the relative interior of exactly one face F of A and one face G of B. Disjointness forces F = G, so
    F ⊆ A ∩ B.
  - Conversely, A ∩ B ⊆ F, because F is a face of A that contains a relative-interior point of the convex set
    A ∩ B ⊆ A.
  - So A ∩ B is a common face.

## 3. P0: conformity

Take two pieces, s₁ ⊆ P₁ and s₂ ⊆ P₂.
- **The same parent.** This is (E3).
- **Different parents.** By §0, P₁ ∩ P₂ = τ is a common face.
  - s_i ∩ τ is a face of s_i that lies in τ.
  - By the Face Lemma, Esd_k τ ⊆ Esd_k P_i, and its relative interiors cover τ. Since relative interiors in Esd_k P_i
    are disjoint, s_i ∩ τ is a simplex of Esd_k τ.
  - Both parents order τ's vertices by the global order, so they produce the same Esd_k τ.
  - Hence s₁ ∩ s₂ = (s₁ ∩ τ) ∩ (s₂ ∩ τ) is the intersection of two simplices of the complex Esd_k τ, a common face.

So, for every k, the pieces of all parents form a simplicial complex that triangulates |V2w|.

**Observation, not needed.** For a triangle, all six vertex orders give the same edgewise subdivision: the k² similar
triangles of E–G's triangle example. An edge is cut into k equal pieces whatever the order.
- So the parents' faces are subdivided canonically, and the vertex order matters only inside each parent.
- That is the only place where V2w's symmetry can be lost. A symmetry-preserving refinement remains the separate
  question.

## 4. P1: the partition

- **The same cells, parametrised anew.** By (R1), the spherical cell of s′ is
  Φ_{s′}(Δ₃) = S³ ∩ cone(s′) = S³ ∩ cone(s) = ν(s).
- **The partition.** ν is a homeomorphism from |V2w| onto S³ (§0), and the pieces triangulate |V2w| (P0). So:
  - the cells ν(s) cover S³, with disjoint relative interiors;
  - two cells meet in the radial image of their common face;
  - that image is Φ_{s′} of the matching face of Δ₃, from either side: ν of the flat face on the normalised vertices,
    which depends only on the face's ordered vertices.
- **Every cell is nondegenerate, for every k.**
  - Four affinely independent points of P are linearly independent, because P's 3-plane misses 0.
  - So are their positive multiples ν(w_i).
  - So every s′ is a nondegenerate tetrahedron whose 3-plane misses 0: d_{s′} > 0 and σ(s′) < ∞.
- **Licht's axioms.**
  - (a) is the cover.
  - (b) and (c) hold by construction, with one embedding per simplex from the global vertex order.
  - (d) is the second bullet.

  So T_k is a smooth triangulation of S³ in Licht's sense, for every k.
- **One oriented cone sign.** Orient each piece as its parent. Then
  det[ν(w_0), …, ν(w_3)] = (Π|w_i|)⁻¹ det[w_0, …, w_3] = (Π|w_i|)⁻¹ det Λ · det[P_0, …, P_3].
  - Λ holds the pieces' barycentric coordinates, and det Λ = vol(s)/vol(P) > 0.
  - V2w has one sign (W0a), so T_k has one sign. Nothing needs checking.

So (H2)(b) holds for every k.

## 5. P2: size and plane distance

- **Size.** By (R2), (R3) and (E1), every edge of s′ lies in [d_P ℓ_P/k, c_P/(d_P k)]. So h_{s′} ≤ c_P/(d_P k) → 0.
  Amendment 1 corrects the registration, which had H_P in place of c_P.
- **Plane distance.** The circumcentre of s′ is the foot of the perpendicular from 0, so R_c(s′) = √(1 − d_{s′}²).
  - Measured from a vertex, the circumcentre is c = E′(E′ᵀE′)⁻¹b/2, with b_i = |E′_i|² ≤ h_{s′}². So
    R_c ≤ √3 h_{s′}²/(2 σ_min(E′)).
  - With Ciarlet, σ_min(E′) ≥ ρ_{s′}/√2. This gives the registered R_c ≤ (√6/2) σ(s′) h_{s′}.
  - §6 turns this into an explicit lower bound on d_{s′}.

## 6. P3: uniform shape regularity

Fix a piece s ⊆ P, with:
- shape π and vertices w_0, …, w_3;
- edge matrix E = [w_i − w_0] = E_π/k, where E_π is the edge matrix of S_π;
- E′ = [ν(w_i) − ν(w_0)], the edge matrix of s′.

1. **The linear part.** E's columns are parallel to P's 3-plane, and |w_0| ≤ 1. So
   σ_min(Dν(w_0)E) ≥ d_P σ_min(E_π)/k ≥ d_P ρ_π/(√2 k), by Ciarlet for S_π.
2. **The bend.** By Taylor's theorem along [w_0, w_i] ⊂ P,
   ν(w_i) − ν(w_0) = Dν(w_0)(w_i − w_0) + R_i, with |R_i| ≤ ½ · (6/d_P²) · |w_i − w_0|² ≤ 3h_π²/(d_P² k²).
   So ‖E′ − Dν(w_0)E‖ ≤ 3√3 h_π²/(d_P² k²).
3. **Weyl.** σ_min(E′) ≥ d_P ρ_π/(√2 k) − 3√3 h_π²/(d_P² k²) ≥ d_P ρ_π/(2√2 k), once k ≥ k_π := 6√6 σ_π h_π/d_P³.
4. **Shape.** The map ξ ↦ ν(w_0) + E′ξ carries the inball of Δ₃, of radius 1/(3 + √3), onto an ellipsoid in s′.
   That ellipsoid contains a ball of radius σ_min(E′)/(3 + √3). With h_{s′} ≤ h_π/(d_P k), by (R2):
   h_{s′}/ρ_{s′} ≤ 2√2(3 + √3) σ_π/d_P².
5. **Plane distance.** By §5, R_c(s′) ≤ √3 h_{s′}²/(2σ_min(E′)) ≤ √6 σ_π h_π/(d_P³ k) = k_π/(6k) ≤ 1/6. So
   d_{s′} ≥ √35/6 > 0.98, and d_{s′} → 1 as k → ∞.

**The threshold.** Let k* be the largest, over parents P and shapes π, of ⌈k_π⌉ and ⌈c_P/d_P⌉. The second term is used
in §9. For every k ≥ k*:
- σ(T_k) ≤ σ* := 2√2(3 + √3) · max_{P,π} σ_π/d_P²;
- d(T_k) ≥ √35/6.

These bounds are crude, but they do not depend on k. For k < k*, each T_k still has finite σ and positive d, by §4, so
the whole family is uniformly controlled; only the explicit constants need k ≥ k*. The derivative bounds used here are
the ones already established in C2.

## 7. P4: uniform adjacency (C_κ)

- **At a vertex.** A vertex v of T_k is ν of a grid point x of |V2w|.
  - The cells containing v are ν of pieces that have x as a vertex.
  - Each such piece lies in a parent containing x. There are at most N_0 such parents, and each contributes at most 24
    pieces, by (E2).
  - So at most 24N_0 cells meet at a vertex.
- **At a simplex.** A simplex S that meets a simplex T is a face of some cell K_S that meets T.
  - K_S ∩ T is a common face (axiom (d)), so it contains a vertex of T.
  - So K_S is one of at most 4 · 24N_0 cells, each with 15 faces.

Hence C_κ(T_k) ≤ 15 · 4 · 24 N_0 = 1440 N_0, for every k.

## 8. P5: size comparison (C_ρ) and quasi-uniformity

- **Upper bound.** For a cell T = ν(s), any two points are ν(x) and ν(y) with x, y ∈ s.
  - By (R2), their chord is at most h_s/d_P ≤ c_P/(d_P k).
  - The geodesic distance is 2 arcsin(chord/2) ≤ (π/2) · chord.
  - So h_T ≤ π c_P/(2 d_P k). Every simplex is a face of a cell, so this bounds every h.
- **Lower bound.** Every positive-dimensional simplex F contains an edge. The edge's geodesic length is at least its
  chord, which is at least d_P ℓ_P/k by (R3) and (E1).
  - So h_F ≥ min_P d_P ℓ_P/k.
  - h_V, the smallest h over positive-dimensional simplices containing the vertex V, obeys the same bound.

Hence C_ρ(T_k) ≤ (π/2) · max_P(c_P/d_P) / min_P(d_P ℓ_P), for every k. The same two bounds show the family is
quasi-uniform: every cell size lies within a fixed factor of 1/k.

## 9. P6: the hypotheses, and Theorem B on this family

For k ≥ k*:
- **(H1)** σ(T_k) ≤ σ* (§6).
- **(H2)**
  - h(T_k) ≤ max_P c_P/(d_P k) → 0 (§5), so h ≤ h₀ := max_P c_P/(d_P k*).
  - d ≥ √35/6 (§6).
  - The radial map is a homeomorphism with one oriented cone sign (§4).
  - Every face holonomy has angle below π/2:
    - the face's loop of link transports is the background's holonomy around the boundary of the spherical triangle D,
      the radial image of the flat face, because U_e is the background's parallel transport along the great-circle
      arc e;
    - by the standard non-abelian Stokes length estimate, the adjoint holonomy rotates by at most ∫_D |F| ≤ area(D),
      since |F|_∞ = 1 (consistency note, Setting). To see the estimate, sweep D by the loops bounding the sub-triangles
      from one vertex. The holonomy then moves along a path in SO(3) whose speed is a transported integral of F over the
      moving edge. So the path's length, and with it the final rotation angle, is at most ∫_D |F|;
    - D is the central projection of a flat triangle of area at most (√3/4)h_{s′}². That triangle lies in a 2-plane at
      distance at least d_{s′} from 0, so the area element grows by at most 1/d_{s′}²;
    - so the angle is at most (√3/4)(h_{s′}/d_{s′})² ≤ (√3/4)(36/35) < 0.45 < π/2. This uses h_{s′} ≤ 1, from
      k ≥ c_P/d_P, and d_{s′} ≥ √35/6.
- **(H3)** does not involve the mesh.
- **(H6)** C_κ ≤ 1440N_0 (§7), and C_ρ is bounded as in §8, for every k.

The consistency note, C1, C2 and Theorem B depend on the mesh only through σ, d₀, h₀ and the (H6) constants. So:

**Corollary (Theorem B on the refinement family).** Assume (Q′), at s = 1/2. Along T_k, for k ≥ k* and k → ∞:
- the eigenvalues of variant (c) on the discrete gauge slice converge, with multiplicity, to those of the Hessian on the
  Coulomb slice;
- every bounded window whose ends are not eigenvalues eventually holds the right count;
- the lifted spectral subspaces converge in the L² gap.

## 10. What this gives, and what it does not

**It gives** a concrete infinite family, refining V2w by a fixed rule, to which Theorem B applies under ideal quadrature.

**It does not give:**
- **Symmetry.** The subdivision inside each parent follows the global index order, which V2w's 2I × 2I symmetries do
  not preserve, so I do not claim the family keeps that symmetry. That remains the separate question.
- **A rate, or any spectral number.**
- **Evaluated constants.** k*, σ*, N_0, c_P and ℓ_P are formulas in V2w's data. Evaluating them is a small exact
  geometric computation, not done here. The bounds are crude by design.
- **Nested Whitney spaces.** When k divides k′, the spherical cells of T_{k′} refine those of T_k: that follows from the
  Refinement Lemma, because the cells depend only on cones. But each fine cell has its own radial map, so the Whitney
  spaces are not nested. Theorem B does not use nesting.
- **Well-centred cells.** Theorem B does not use them.
- **Certified coordinates.** The normalised vertices are irrational. Certificates on T_k would need exact or interval
  vertices, as V2w's have.

**No runs.** Nothing is computed.

## 11. Status

| item | status |
|---|---|
| P0, conformity | proved, every k |
| P1, partition, Licht's axioms, one cone sign | proved, every k; no check needed |
| P2, size and plane distance | proved, every k (with Amendment 1's constant); explicit d bound for k ≥ k* |
| P3, shape regularity | proved for k ≥ k*; every T_k nondegenerate |
| P4, C_κ | proved, every k |
| P5, C_ρ and quasi-uniformity | proved, every k |
| P6, (H1)–(H3) and (H6) | proved for k ≥ k*; Theorem B applies |

**Imported:**
- Edelsbrunner–Grayson's lemmas;
- Licht's definitions;
- C2's derivative bounds;
- Ciarlet's bound;
- the standard non-abelian Stokes length estimate, sketched in §9.

**Receipt:** Step 2's W0a certificate of V2w's partition.
