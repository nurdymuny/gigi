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
