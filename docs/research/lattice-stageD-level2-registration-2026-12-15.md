# Stage D, level 2: the midpoint doublet on a finer mesh, restricted to restricted (registration draft)

Bee Rosa Davis · 15 December 2026 · **Draft: the level-2 mesh needs my approval (§1).** Nothing on level 2 has been
computed beyond its geometry. The code will be validated on levels 0 and 1 and committed before any level-2 spectrum.

## In plain words

**One run, at the midpoint.**
- $s=\tfrac12$, the weighted Wilson action, the $3\boxtimes3$ block, and the restricted background (the prescribed
  smooth field).
- No five-background grid.

**The claim is about the prescribed field, not the lattice's own critical point.**
- On level 1, relaxing to the true critical point changed neither error enough to matter
  ([square 1b](lattice-stageD-square1b-results-2026-12-15.md)).
- That does not establish that level 2 will be equally insensitive.

**Identify the pair, then score it.**
- **Identify:** overlap with the transported smooth doublet, one copy of each mirror parity, and counts in a fixed window
  around 6. Neither line has to stay above 6, and the even copy doesn't have to stay lower; either could change under
  refinement without losing the pair.
- **Score:** the absolute centre error and the split, separately. Each level-2 certified upper bound must fall below its
  level-1 certified lower bound. Halving them is a stronger target, not a convergence-rate claim.

**Report how off-shell the background is, without relaxing.** If the pair improves but the background is appreciably
off-shell, that is a reason to run a separate relaxed-to-relaxed comparison before making a claim about the physical
spectrum.

**The mesh is the open decision.**
- Stage B's rule applied again is degenerate. Its hull has 3,600 quadrilaterals with four corners on one circle, so it
  is not simplicial, and no symmetric split gives usable circumcentric duals.
- The midpoint refinement of level 1 is simplicial and symmetric, with every star positive, and it halves the longest
  link.
- I propose it as level 2.

## 1. The level-2 mesh (proposed; needs approval)

Stage B's results promised "the same construction" for level 2. Its registration anticipated the remedy if the
construction failed: "a different symmetric point set, as an amendment." Geometry only, from
`level2_mesh_options.py` and `level2_complex.py`:

| | points | simplicial? | link stars $\star_1$ | $M_1$ condition | links |
|---|---|---|---|---|---|
| V0: stage B's rule (level 1 + its link midpoints + its tetrahedron centroids) | 24,480 | **no** | — | — | — |
| V1: as V0, with circumcentres for the centres | 24,480 | yes | all positive, smallest $1.0\times10^{-6}$ | $4.0\times10^6$ | 208,080 |
| **V2: level 1 + its link midpoints** | **13,680** | **yes** | **all positive, in $[5.5\times10^{-5},\ 0.101]$** | **1,836** | **103,680** |
| V3: level 1 + its tetrahedron centroids | 12,240 | no | — | — | — |

**Why V0 fails.**
- 7,200 hull facets have five vertices (two tetrahedron centres, three link midpoints).
- They sit on 3,600 quadrilaterals whose four corners (two centres, two midpoints) lie on one circle. Each quadrilateral
  is the base of two square pyramids, one on either side.
- qhull resolves them arbitrarily, including 792 flat simplices, which breaks the symmetry.
- Any symmetric split puts a diagonal through cocircular points, whose circumcentric dual cell is degenerate. My first
  attempts at a symmetric split gave a non-manifold complex and negative stars, and I discarded them.

**V2 in detail:**
- **Topology:** a closed manifold (every triangle in two tetrahedra, Euler characteristic 0); $\Gamma$-invariant; smallest
  tetrahedron volume $1.7\times10^{-4}$.
- **Size:** 180,000 triangles and 90,000 tetrahedra.
- **Stars:** $\star_2\in[0.180,\ 17.2]$. The $M_1$ condition, 1,836, compares with level 1's 1,037.
- **Link lengths:** longest 0.1946 against level 1's 0.3857 (ratio 1.98); mean ratio 2.14.
- **Symmetry content:**
  - 21 link orbits, of 1,440 to 7,200 links each;
  - the $3\boxtimes3$ block has 392 link copies and 52 gauge copies, so 340 lie in the slice (level 1: 48, 6, 42);
  - the $1\boxtimes1$ block has 44 link copies and 4 gauge copies.

**What changes.** The ladder is no longer one rule applied twice. Level 0 to 1 added midpoints and cell centres; level 1
to 2 adds midpoints only. Each level is a fixed mesh, and the comparison is between these two meshes at the prescribed
field. That fits a restricted-to-restricted benchmark, and it is one more reason not to read the outcome as a rate.

## 2. The objects (fixed)

| piece | definition |
|---|---|
| mesh | Level 2 as approved (proposed: V2). The points are exact: level 1's points and the normalised midpoints of its links. |
| scheme | Weighted Wilson, $w_t=4\star_2(t)$, $M_1=\mathrm{diag}(\star_1)$, circumcentric stars; the slice $\ker(G^\top M_1)$. |
| background | The restricted midpoint $U=(1+h)/\lvert1+h\rvert$ at $s=\tfrac12$, as on level 1. |
| block | $3\boxtimes3$, reduced to one weight vector per copy (below): a 392-dimensional problem with 52 constraints. |
| smooth reference | The exact double level 6. |
| transported doublet | The bridge image of the smooth $(2,1)$ slice block, reduced the same way (2-dimensional), then projected onto level 2's slice. |

**The weight-vector reduction** (checked on levels 0 and 1, `level2_weight_reduction_check.py`).
- **Why it is exact.** Restricted to the isotypic component, the Hessian acts as the identity on the 9-dimensional irrep
  times an $m\times m$ matrix on the copies (Schur). So restricted to the fields that transform like the weight
  $e_0\otimes e_0$, it has the same lines, each once.
- **Checks on levels 0 and 1:**
  - the code's irrep "3" is the adjoint representation (characters and products to $4\times10^{-16}$);
  - the weight projector's rank equals the number of copies (4 and 48), inside the block;
  - the mirror commutes with it to $1.4\times10^{-16}$. Since $e_0\otimes e_0$ is symmetric under the swap, the mirror
    acts on each line's weight vector as that line's parity.
- **Counting.** In the reduced problem each line counts once, so the counts below are numbers of lines.

## 3. Identification, before any scoring

All three are required. If one fails, the pair is not scored.

| | check | criterion |
|---|---|---|
| I1 | overlap with the transported smooth doublet | $\sin\theta_{\max}\le0.02$ (level 1: $\le0.00946$) |
| I2 | one copy of each mirror parity | in the window $W$, the parity-resolved counts give exactly one even line and one odd line |
| I3 | counts in a fixed window around 6 | $W=[5,7]$: exactly two lines, certified by counts at 5 and 7 |

Not required: either line above 6, or the even line below the odd one.

## 4. Scoring

| | level 1, certified (square 1) | gate: level-2 certified upper bound below | stronger target (not a rate) |
|---|---|---|---|
| $\lvert c\rvert$, the absolute centre error | $[0.0550898353,\ 0.0550899477]$ | $0.0550898353$ | $0.0275$ |
| $d$, the split | $[0.0073873836,\ 0.0073876085]$ | $0.0073873836$ | $0.0037$ |

- The lines are enclosed by endpoint counts on the registered grid.
- The split is the upper line minus the lower line, whatever their parities.
- If the two lines are too close to separate, the pair is enclosed jointly. Then $d$ is at most the joint width, and
  $\lvert c\rvert$ is bounded from the joint interval.

## 5. Reported, not scored: how off-shell the background is

- **What is reported:** $\lVert\nabla S\rVert_{M_1^{-1}}$ at the level-2 restricted background, and the doublet–gauge
  coupling. On level 1 these were 0.2218 and $2.38\times10^{-4}$, the coupling being 3.2% of the split.
- **Proposed reading, decided now:** if the pair passes its gates and the coupling is a larger fraction of the level-2
  split than it was at level 1, I register a separate relaxed-to-relaxed comparison before claiming anything about the
  physical spectrum.

## 6. How: every term bounded, as in squares 1 and 1b

| step | method |
|---|---|
| exact points and weights | Level-2 points in 50-digit intervals. The weights come from one representative per orbit (21 link orbits and the triangle orbits). |
| background | Interval enclosure (square root only); the double copy's distance from it is the background error. |
| operators | The square 1b bounds: per-entry background term, entrywise gauge-map bound, projector bound with the weight coefficients. |
| block basis | The weight projector applied to random fields in column chunks, with a residual-plus-rounding bound on its distance to the exact weight subspace. |
| counts | Bordered inertia, certified by Weyl as before (lines counted once). |
| parities | Parity-resolved bordered counts inside the weight subspace. |
| enclosures | Endpoint counts on the registered grid; joint enclosure if the lines cannot be separated. |
| overlap | As in square 1's supplement, every term computed: quadrature (Bernstein), eigendecomposition residuals, Wedin, $M_1$ geometry, projection, direct sine. |
| gradient and coupling | As in square 1's supplement. |

**Validation before level 2.** On level 1 the reduced code must reproduce square 1:
- counts 0, 2, 2 in lines;
- parities $+1$ below and $-1$ above;
- enclosures containing square 1's;
- the angle to within its bound.

The code is committed before the level-2 run. The environment is the host's Python 3.11 (numpy 1.26.4, scipy 1.10.1,
mpmath 1.3.0), as for square 1b, unless Docker is working again.

## 7. Predictions

| | prediction |
|---|---|
| identification | passes. The pair sits near 6, isolated in $[5,7]$; overlap well under 0.02. |
| scored gates | both pass. |
| stronger targets | both pass, with low confidence. From level 0 to 1 the centre error fell 7.2× and the split 5.4×. The level-1 to 2 rule is different, but it halves the longest link, so I expect at least the halving. |
| gradient and coupling | both smaller than on level 1, with low confidence. |

## 8. What the outcome means

- **Pass:** the discretization at the prescribed field improves from level 1 to level 2 for this block. It is not a rate.
- **Miss:** this mesh pair and scheme did not earn the improvement.
- **Identification fails:** the obstacle at level 2 is identifying the pair, not approximating it.

**Either way:** restricted to restricted, one block, two meshes, not a convergence theorem.
