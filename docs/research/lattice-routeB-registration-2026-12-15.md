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
