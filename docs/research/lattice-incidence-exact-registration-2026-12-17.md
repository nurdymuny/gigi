# The exact group action on the mesh incidence (registration)

Bee Rosa Davis · 17 December 2026 · Registered before computing. The certified counts, of the Lattice Bridge draft
and of the route-B replacement-chart runs, assume "the exact action of the symmetry group on the prescribed mesh
incidence". This check is meant to remove that assumption.

## What the count receipts use

The replacement chart reads the group action from four arrays (`sweep_frob.link_transports` and `site_transports`):
- `C.vmap["L"]` and `C.vmap["R"]`, the vertex permutations of the 120 elements of 2I acting on the left
  (x ↦ g x) and on the right (x ↦ x ḡ);
- `C.emap` and `C.esgn`, the signed edge maps derived from them.

The vertex maps were built by proximity: on level 1 by a rounded-matrix key, on V2w by rounding coordinates to 8
decimals and looking them up. Proximity can find a match. It does not prove that the generator maps a vertex exactly
to that vertex.

## The exact witness

**The exact vertices.** Every vertex has an exact recipe from the pinned construction.
- **V (indices 0–119):** an element of 2I. Its coordinates are the construction's snapped values 0, ±1/2, ±1, ±φ/2
  and ±1/(2φ), held exactly in ℚ(√5).
- **E (120–839):** a 600-cell edge {i, j}, meaning a pair of V's with inner product exactly φ/2. The vertex is the
  normalized v_i + v_j.
- **C (840–1439):** a 600-cell cell, a 4-clique of edges. The vertex is the normalized sum of its four V's.
- **V2w (1440 onwards):** a level-1 link {a, b}, giving the normalized (1 − α)a + αb. Here α is the rational
  0.557, 0.6425 or 0.523 by endpoint types (from the lower type), or 1/2 for links of equal type.

**The exact images.** For every group element g, on each side:
- the image of a V is computed by exact quaternion multiplication in ℚ(√5), with the same Hamilton product that
  `q2m` represents, and looked up exactly;
- the image of an E, C or V2w recipe is the recipe with its constituents mapped.

That second step is exact because the action is an isometry fixing the origin. It commutes with normalization and
with every fixed rational combination. The image recipe must exist in the construction's own tables: the mapped pair
is a 600-cell edge, the mapped 4-set a cell, and the mapped level-1 link a link with the same endpoint types. This
gives an exact permutation π_g with no tolerance anywhere.

## Checks (all exact; no tolerance)

| check | content |
|---|---|
| I0, the construction | the exact V's give, bit for bit, the snapped floats the code uses; they are unit quaternions; their 14,400 products close on the set; the code's 600-cell edge list (built with a floating tolerance) equals the exact set of pairs with inner product φ/2 |
| I1, the vertex maps | π_g equals the receipts' `vmap` entry by entry, for all 120 elements on both sides |
| I2, the incidence | the images of the pinned edges, faces and tetrahedra are pinned edges, faces and tetrahedra (the tetrahedra are the receipts' `tets_of` list) |
| I3, the signed maps | with the sorted-tuple orientation and parity signs, the signed edge map equals the receipts' `emap` and `esgn`, and P_{k−1}∂_k = ∂_k P_k holds for k = 1, 2, 3, as integer matrices |
| I4, the group | π_{gh} = π_g ∘ π_h on each side for all 14,400 pairs; the two sides commute; the central pair (−1, −1) acts trivially |

Meshes: level 0 (a control), level 1 and V2w.

**Prediction:** every check passes on all three meshes.

## What a pass gives, and what it does not

- **It gives** the group action on the prescribed complexes as an exact fact, witnessed by the construction. The
  certified counts and the replacement-chart certificates then no longer need it as an assumption.
- **It does not:**
  - re-verify the operator bounds;
  - check the field-level factors of the action, meaning the colour rotation and the background's link transports.
    Those belong to the background's covariance and to the operator bounds;
  - show that the pinned tetrahedra are exactly the facets of the exact convex hull. The prescribed incidence is the
    pinned list, and that list is what the counts used.

## Results (17 December)

**Receipts:** `research/lattice-bridge-20261214/incidence_exact.py` → `incidence_exact.{json,log}`.

**Every check passes on all three meshes.**

| check | outcome |
|---|---|
| I0, the construction | 120 distinct exact elements, all unit, closed under all 14,400 products. The exact 600-cell edges (720) equal the code's tolerance-built list. 600 cells. The code's V's are exactly the snapped floats. |
| I1, the vertex maps | the exact permutation equals the receipts' `vmap` in all 240 maps (120 elements × 2 sides) on each mesh |
| I2, the incidence | every image of a pinned edge, face and tetrahedron is pinned: level 0 (720, 1,200, 600), level 1 (12,240, 21,600, 10,800), V2w (97,680, 168,000, 84,000) |
| I3, the signed maps | the signed edge maps equal `emap`/`esgn`, and P_{k−1}∂_k = ∂_k P_k for k = 1, 2, 3 as integer matrices, for all 240 maps |
| I4, the group | the homomorphism holds on all 14,400 pairs per side; the sides commute; (−1, −1) acts trivially |

The labelled float sanity checks also hold:
- the exact V's lie within 5.6·10⁻¹⁷ of the code's floats;
- the level-1 and V2w recipes, re-evaluated in floating point, reproduce the code's coordinates exactly (difference
  0.0). This confirms the labelling order of the construction.

**What this changes.** The incidence assumption is no longer needed. The 2I × 2I action on the prescribed complexes,
level 1 and V2w, is an exact fact, witnessed by the construction, and it is the action the count receipts used. The
certified counts of the Lattice Bridge draft and of the replacement-chart route-B certificates rest on it.

**What it does not change.**
- The operator bounds are as before, carried over and not re-verified.
- The field-level factors of the action (the colour rotation and the background's link transports) are not checked
  here.
- The pinned tetrahedra are not shown to be exactly the facets of the exact convex hull. The certified statement is
  about the pinned complex.

