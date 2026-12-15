# Stage D, level 2: the midpoint doublet on a finer mesh, restricted to restricted (registration)

Bee Rosa Davis · 15 December 2026 · **Approved with Amendment 1 (§9); Amendment 2 is a wording fix (§10).**
- The level-2 mesh was approved as a geometry-only amendment, made before any spectrum was computed.
- Nothing on level 2 has been computed beyond its geometry.
- The code will be validated on levels 0 and 1 and committed before the level-2 run.

## In plain words

**One run, at the midpoint.**
- $s=\tfrac12$, the weighted Wilson action, the $3\boxtimes3$ block, and the restricted background (the prescribed
  smooth field).
- No five-background grid, and no relaxation.

**The claim is about the prescribed field, not the lattice's own critical point.**
- On level 1, relaxing to the true critical point changed neither error enough to matter
  ([square 1b](lattice-stageD-square1b-results-2026-12-15.md)).
- That does not establish that level 2 will be equally insensitive.
- Before any claim about the lattice's own critical point on level 2, the relaxation effect is measured separately.

**Identify the pair, then score it.**
- **Identify:** overlap with the transported smooth doublet; one copy of each mirror parity; and the actual counts in the
  window $[5,7]$, which are none below 5 and exactly two below 7. Neither line has to stay above 6, and the even copy
  doesn't have to stay lower.
- **Score:** the absolute centre error and the split, separately. Each level-2 certified upper bound must fall below its
  level-1 certified lower bound. Halving them is a stronger target, not a convergence-rate claim.

**Report how off-shell the background is, without relaxing.** The absolute gradient and gauge coupling are reported
alongside their ratio to the split. No threshold on the ratio decides anything.

**The mesh.**
- Stage B's rule applied again is degenerate.
- Level 2 is the midpoint refinement of level 1: simplicial, symmetric, every weight positive, and the longest link
  halved (1.991× shorter as a geodesic arc).
- The refinement rule changed; the weighted Wilson scheme did not. This is a comparison between two fixed meshes, not a
  convergence-rate test.

## 1. The level-2 mesh (Amendment 1a: approved, geometry only)

Stage B's results promised "the same construction" for level 2. Its registration anticipated the remedy if the
construction failed: "a different symmetric point set, as an amendment." Geometry only, from
`level2_mesh_options.py` and `level2_complex.py`:

| | points | simplicial? | link stars $\star_1$ | $M_1$ condition | links |
|---|---|---|---|---|---|
| V0: stage B's rule (level 1 + its link midpoints + its tetrahedron centroids) | 24,480 | **no** | — | — | — |
| V1: as V0, with circumcentres for the centres | 24,480 | yes | all positive, smallest $1.0\times10^{-6}$ | $4.0\times10^6$ | 208,080 |
| **V2: level 1 + its link midpoints (approved)** | **13,680** | **yes** | **all positive, in $[5.5\times10^{-5},\ 0.101]$** | **1,836** | **103,680** |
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
- **Link lengths, on stage B's convention of geodesic arcs** (`level2_arc_lengths.txt`):
  - longest 0.194933 against level 1's 0.388140, so 1.991 times shorter;
  - mean ratio 2.147.
  - The draft quoted chords (ratios 1.982 and 2.140); that doesn't change the decision or either error target.
- **Symmetry content:**
  - 21 link orbits, of 1,440 to 7,200 links each;
  - the $3\boxtimes3$ block has 392 link copies and 52 gauge copies, so 340 lie in the slice (level 1: 48, 6, 42);
  - the $1\boxtimes1$ block has 44 link copies and 4 gauge copies.

**What changed, and what didn't.** The refinement rule changed: level 0 to 1 added midpoints and cell centres, and level
1 to 2 adds midpoints only. The weighted Wilson scheme did not change. Each level is a fixed mesh, and this is a
comparison between two fixed meshes at the prescribed field, not a convergence-rate test.

## 2. The objects (fixed)

| piece | definition |
|---|---|
| mesh | V2. The points are exact: level 1's points and the normalised midpoints of its links. |
| scheme | Weighted Wilson, $w_t=4\star_2(t)$, $M_1=\mathrm{diag}(\star_1)$, circumcentric stars; the slice $\ker(G^\top M_1)$. |
| background | The restricted midpoint $U=(1+h)/\lvert1+h\rvert$ at $s=\tfrac12$, as on level 1. Not relaxed. |
| block | $3\boxtimes3$, reduced to one weight vector per copy: 392 link copies and 52 constraints, so 340 in the slice. |
| smooth reference | The exact double level 6. |
| transported doublet | The bridge image of the smooth $(2,1)$ slice block, reduced the same way (2-dimensional), then projected onto level 2's slice. |

**The weight-vector reduction.**
- **Why it is exact.** Restricted to the isotypic component, the Hessian acts as the identity on the 9-dimensional irrep
  times an $m\times m$ matrix on the copies (Schur). So restricted to the fields that transform like the weight
  $e_0\otimes e_0$, it has the same lines, each once.
- **Checks on levels 0 and 1** (`level2_weight_reduction_check.txt`):
  - the code's irrep "3" is the adjoint representation;
  - the weight projector's rank equals the number of copies (4 and 48), inside the block;
  - the mirror commutes with it. Since $e_0\otimes e_0$ is symmetric under the swap, the mirror acts on each line's
    weight vector as that line's parity.
- **On level 2 it is a control, not an assumption** (Amendment 1c, §6). In the reduced problem each line counts once,
  so the counts below are numbers of lines.

## 3. Identification, before any scoring (Amendment 1b)

All three are required. If one fails, the pair is not scored.

| | check | criterion |
|---|---|---|
| I1 | overlap with the transported smooth doublet | $\sin\theta_{\max}\le0.02$ (level 1: $\le0.00946$) |
| I2 | one copy of each mirror parity | in $[5,7]$, the parity-resolved counts give exactly one even line and one odd line; which one is lower is not prescribed |
| I3 | the actual counts in the window, in the reduced block | $N(5)=0$ and $N(7)=2$, each certified. A difference of two is not enough: it would let a hidden lower copy coexist with a perfect-looking pair. |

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

## 5. Reported, not scored: how off-shell the background is (Amendment 1d)

- **What is reported:**
  - the absolute gradient $\lVert\nabla S\rVert_{M_1^{-1}}$ at the level-2 restricted background;
  - the absolute doublet–gauge coupling;
  - and, alongside, the coupling's ratio to the level-2 split.
- **Level 1 for comparison:** 0.2218, $2.38\times10^{-4}$, and 3.2%.
- **No threshold on the ratio decides anything.** If the split halves and the coupling stays the same, the ratio doubles
  even though the coupling hasn't worsened.
- **This run stays restricted-to-restricted.** Before any claim about the lattice's own critical point on level 2, the
  relaxation effect is measured separately.

## 6. How: every term bounded, as in squares 1 and 1b

| step | method |
|---|---|
| exact points and weights | Level-2 points in 50-digit intervals. The weights come from one representative per orbit (21 link orbits and the triangle orbits). |
| background | Interval enclosure (square root only); the double copy's distance from it is the background error. |
| operators | The square 1b bounds: per-entry background term, entrywise gauge-map bound, projector bound with the weight coefficients. |
| block basis | The weight projector applied to random fields in column chunks, with a residual-plus-rounding bound on its distance to the exact weight subspace; the same for the gauge (site) fields. |
| counts | Bordered inertia, certified by Weyl as before (lines counted once). |
| parities | Parity-resolved bordered counts inside the weight subspace. |
| enclosures | Endpoint counts on the registered grid; joint enclosure if the lines cannot be separated. |
| overlap | In the reduced coordinates, every term computed: quadrature (Bernstein), eigendecomposition residuals, the weight projection, Wedin, $M_1$ geometry, slice, direct sine. |
| gradient and coupling | As in square 1's supplement; the gauge solve is sparse on level 2. |

**The reduction as a control (Amendment 1c).** These are what make a count in the small problem a count for the original
block.
1. **Reproduce level 1 first.** On level 1 the reduced code must reproduce square 1:
   - $N(5)=0$, $N(7)=2$, and two lines below 40 and below 79;
   - one line of each parity, $+1$ below and $-1$ above;
   - enclosures consistent with square 1's, meaning they intersect them (Amendment 2);
   - an overlap bound within 0.02.
2. **Verify on V2 that the weighted maps respect the reduction.** The Hessian, the mass $M_1$, the gauge map $G$ and
   $G^\top M_1$ each carry the weight subspaces into the weight subspaces, checked with their residuals reported.
3. **The mirror preserves it**, on link fields and on gauge fields.
4. **All 52 gauge constraints are independent:** the reduced constraint has certified full row rank, with its smallest
   singular value above ten times its error radius.

The code is committed before the level-2 run. The environment is the host's Python 3.11 (numpy 1.26.4, scipy 1.10.1,
mpmath 1.3.0), as for square 1b, because Docker's engine still cannot start containers.

## 7. Predictions

| | prediction |
|---|---|
| the reduction controls | pass. |
| identification | passes. $N(5)=0$, $N(7)=2$, one line of each parity, overlap well under 0.02. |
| scored gates | both pass. |
| stronger targets | both pass, with low confidence. From level 0 to 1 the centre error fell 7.2× and the split 5.4×. The level-1 to 2 rule is different, but it halves the longest link, so I expect at least the halving. |
| gradient and coupling | both smaller in absolute terms than on level 1, with low confidence. |

## 8. What the outcome means

- **Pass:** the discretization at the prescribed field improves from level 1 to level 2 for this block, on these two
  fixed meshes. It is not a rate.
- **Miss:** this mesh pair and scheme did not earn the improvement.
- **Identification or a reduction control fails:** the obstacle at level 2 is identifying the pair, or the reduction
  itself, not approximating the pair.

**Either way:** restricted to restricted, one block, two fixed meshes, not a convergence theorem.

## 9. Amendment 1 (15 December, after my review of the draft, before any level-2 spectrum)

| | amendment | reason |
|---|---|---|
| a | Level 2 is V2, level 1 plus its link midpoints, recorded as a geometry-only amendment. | It preserves the symmetry, has positive weights, and avoids V1's mass condition number of about four million. The refinement rule changed; the weighted Wilson scheme did not. |
| b | Identification requires the actual counts $N(5)=0$ and $N(7)=2$ in the reduced block. It keeps one copy of each parity without prescribing which is lower. | A difference of two alone would let a hidden lower copy coexist with a perfect-looking pair inside the window. |
| c | The 392-to-340 reduction is a level-2 control (§6). | That is what makes a count in the small problem a count for the original block. |
| d | The ratio trigger in §5 (coupling above 3.2% of the split) is dropped. The absolute gradient and coupling are reported alongside the ratio. | The ratio can double while the coupling is unchanged, just because the split halved. |
| e | Bookkeeping: link lengths on stage B's arc convention (1.991×). | The draft's 1.98× was a chord ratio. |

## 10. Amendment 2 (wording only; after the level-1 validation, before any level-2 computation)

The validation criterion in §6 said the reduced code's level-1 enclosures must contain square 1's. The reduced problem
is smaller, so its certificate is sharper; on level 1 its intervals lie inside square 1's. The criterion that tests
correctness is consistency: two correct enclosures of the same exact quantity must intersect. §6 now says so. Nothing
else changes, and no level-2 spectrum had been computed.
