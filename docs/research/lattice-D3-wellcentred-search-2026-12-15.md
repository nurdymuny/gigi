# D3: is there a symmetric level-2 refinement that stays well-centred? (geometry only)

Bee Rosa Davis · 15 December 2026 · Written before the search. This is decision point D3 of the
[proof-route plan draft](lattice-proof-route-plan-draft-2026-12-15.md). It computes geometry only: no spectrum, no
Hessian, no scored claim.

## Why

- **Where the convergence theory stands.** The newest DEC convergence theory for the Hodge–Laplacian (Guzmán and Potu,
  2025) assumes a well-centred triangulation: every tetrahedron contains its circumcentre.
- **Our meshes.**
  - Level 1 is well-centred: all 10,800 tetrahedra, with smallest barycentric coordinate 0.0202.
  - V2, the level-1 points plus their link midpoints, is not. 7,200 of its 90,000 tetrahedra have their circumcentre
    outside, the worst at −0.40.
- **What a well-centred family would do.** If a Γ-invariant refinement family stays well-centred, the main risk in the
  proof plan disappears.

## The search

**The family.**
- **Split points.** Each new point splits one level-1 link (p, q): normalize((1 − α)p + αq).
- **When α is free.** Γ-invariance fixes α on each link orbit. Where some element of Γ reverses a link of the orbit, α
  must be ½. Otherwise α is a free parameter of that orbit. A link whose endpoints lie in different point orbits (the
  600-cell vertices, the edge points, the cell centres) cannot be reversed.
- **The mesh** is the convex hull, as for V2.

**Steps.**
1. **Diagnose V2.** Which point and link orbits the 7,200 bad tetrahedra involve.
2. **Search.** Over the free α's, first on a grid and then refined: maximize the smallest barycentric coordinate over
   all tetrahedra.
3. **If no α works,** try adding Γ-invariant points at level-1 tetrahedron or triangle centres, and report.

**Success.** A Γ-invariant level-2 point set whose hull is a simplicial 3-manifold (every triangle in two tetrahedra,
Euler characteristic 0, every point a vertex), with every tetrahedron well-centred. "Well-centred" means every
barycentric coordinate of every circumcentre is at least 10⁻³.

**Reported either way:**
- the best smallest barycentric coordinate found, and its parameters;
- the shortest-to-longest link ratio, and the range of the Hodge stars of the best mesh, because conditioning matters
  too.

**What success would and would not mean.**
- **Would:** the proof route can use the well-centred theory on a mesh family we actually compute on.
- **Would not:** that V2's results are wrong. V2's stars are all positive, and its certified errors fell.
- **Would not:** that the family stays well-centred at level 3. That needs the same check one level up.

## Results (15 December)

**Diagnosis of V2** (`d3_wellcentred_scan.log`).
- Level 1 has 5 link orbits. Three cannot be reversed by Γ, so their split points are free:
  - V–E (1,440 links);
  - V–C (2,400);
  - E–C (3,600).
- Two are reversible, so their split points are pinned at the midpoint: E–E (3,600) and C–C (1,200).
- (V is a 600-cell vertex, E a level-1 edge point, C a level-1 cell centre.)
- All 7,200 bad tetrahedra of V2 have the same shape. Their vertices are the split points of one V–C link, one E–E link
  and two E–C links.

**One parameter at a time.**
- Sliding V–E alone never helps.
- Sliding V–C works in one narrow window:
  - at 0.65 from V, every tetrahedron is well-centred (smallest barycentric coordinate 0.0076);
  - at 0.64 and 0.66 the mesh is not well-centred.
- Sliding E–C alone does not reach it.

**All three together** (Nelder–Mead, `d3_fine.*`): the best found is V–E at 0.557 from V, V–C at 0.6425 from V and E–C
at 0.523 from E. Checked with exactly these rounded values (`d3_best.*`):

| | V2 (all midpoints) | V2w (these splits) |
|---|---|---|
| points / links / tetrahedra | 13,680 / 103,680 / 90,000 | 13,680 / 97,680 / 84,000 |
| manifold (every triangle in two tetrahedra, Euler 0) | yes | yes |
| smallest barycentric coordinate | −0.4041 (7,200 outside) | **+0.0386** (none below 10⁻³) |
| longest / shortest link | 2.045 | 1.933 |
| ⋆₁ range, M₁ condition | 5.5·10⁻⁵ to 0.101, 1,836 | 5.1·10⁻⁴ to 0.117, **229** |
| ⋆₂ range | 0.180 to 17.2 | 0.720 to 22.2 |

**Verdict:** success. A Γ-invariant level-2 refinement that is well-centred exists. It is also more uniform, and its
mass matrix is 8 times better conditioned than V2's. For reference, level 1's smallest barycentric coordinate is
0.0202.

**What it means.**
- **For the proof plan.** The well-centred DEC theory can cover levels 1 and 2 on the family 1 → V2w. Risk A3 shrinks
  to one question: does the same construction stay well-centred at level 3? That is the next geometry check. It is
  bigger (about 10⁵ points) but of the same kind.
- **For the computations.** V2's certified results stand: its stars are positive, and its errors fell. Whether the
  sweep and future level-2 work move to V2w is a decision for review. Moving would mean re-certifying the 3⊠3 doublet
  on V2w first.

## Level 3 (15 December, later; geometry only)

**The plain midpoint refinement of V2w fails** (`d3_level3.{py,log}`). It has 111,360 points and 681,101 tetrahedra.
- 1,901 tetrahedra are flat, because the points are cospherical.
- 102,701 (15%) have their circumcentre outside.
- The link ratio is 2.80.
- Every bad tetrahedron is made only of new level-3 split points.

**Sliding V2w's split points does not fix it** (`d3_level3_search.{py,log}`). V2w has 17 non-reversible link orbits,
hence 17 free parameters. All 10 trials kept about 1,900 flat tetrahedra: sliding along links preserves the
symmetry-forced cospherical sets. The search was stopped there.

**Open.** A well-centred level 3, if one exists, needs a different construction, for example extra points at cell or
face centres. Until one is found, the well-centred proof route covers levels 1 and 2 only.

**With added points** (`d3_level3_added.{py,log}`). These are six canonical Γ-invariant constructions on V2w, adding
points at its link midpoints, face centres and tetrahedron centres (spherical circumcentres or normalised centroids):

| construction | points | tets | flat | circumcentre outside | link ratio |
|---|---|---|---|---|---|
| A: midpoints + tet circumcentres | 195,360 | 1,440,000 | 0 | 302,400 (21%) | 17.1 |
| B: midpoints + tet centroids | 195,360 | 1,268,875 | 1,675 | 594,000 (47%) | 4.6 |
| C: midpoints + face circumcentres | 279,360 | 1,572,000 | 0 | 1,140,000 | 443 |
| D: tet circumcentres only | 97,680 | 641,907 | 24,627 | 378,299 | 19.8 |
| E: tet centroids only | 97,680 | 651,274 | 33,994 | 394,684 | 3.5 |
| F: midpoints + face and tet circumcentres | 363,360 | 2,016,000 | 0 | 0, but every tet has smallest barycentric exactly 0 | 460 |

**Readings.**
- **F** is the circumcentric subdivision. Every new tetrahedron is an orthoscheme, whose circumcentre lies on its
  boundary. That is the borderline of well-centredness, not inside it, and its link ratio of 460 rules it out
  numerically.
- **The others** leave 21% to 61% of their tetrahedra badly centred. At level 2 there was a single bad orbit of 7,200,
  which a few sliding parameters could fix; at this scale that is not plausible.

**Verdict for level 3:** not found. Neither sliding split points nor the canonical added-point constructions give a
well-centred, Γ-invariant level 3.

**What it means for the proof plan.**
- A symmetric, well-centred refinement family is available at levels 1 and 2 (V2w), not beyond.
- The asymptotic theorem should therefore not depend on well-centredness. Its options:
  - **route B,** Whitney finite elements with a consistent mass matrix, whose eigenvalue theory needs no
    well-centredness, with the weighted Wilson spectrum certified against it on the meshes we compute;
  - **DEC theory for positive-star meshes** that are not well-centred, which may be open in the literature.
- V2w stays the computational mesh at level 2.
