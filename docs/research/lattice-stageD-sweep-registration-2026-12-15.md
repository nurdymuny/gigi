# Stage D, the all-blocks sweep: no spurious low modes on whole meshes (registration)

Bee Rosa Davis · 15 December 2026 · Registered before any computation; reviewed and approved with one change: the level-2
mesh is **V2w**, the well-centred refinement found by D3 ([D3](lattice-D3-wellcentred-search-2026-12-15.md),
`e9e01031`), not V2. It widens stage D from one block to every symmetry block, on level 1 and V2w. Background: the restricted midpoint,
s = ½. Scheme: the weighted Wilson Hessian, w = 4⋆₂, M₁ = ⋆₁, slice ker(GᵀM₁), as in squares 1 and 2.

## In plain words

**The claim, if it passes.**
- On each mesh, below the cutoff Λ = 19.5, the lattice has exactly the smooth theory's low modes: the same number in
  every symmetry block, each one named by its smooth partner, and nothing else.
- Stage D so far has certified this for one block (3⊠3). The sweep certifies it for the whole mesh.
- This is the finite-mesh form of "no spurious modes" that the proof plan needs and H2's statement mentions ("exclusion
  of extra low states outside the retained sector").

**Why 19.5.** The smooth slice spectrum at s = ½ has gaps at 10→13, 17→22 and 26→33 (`smooth_round.json`). The cut at
19.5 sits 2.5 from both sides of the 17→22 gap. The largest level-1 error measured so far is 0.095 (stage B), so the
margin is more than 25 times that error.

**What is not claimed.** Convergence or a rate (that is the proof plan), any other background, or anything above Λ.

## 0. First: the 3⊠3 doublet on V2w

V2w replaces V2 for this and later level-2 work.
- It is well-centred (smallest barycentric coordinate 0.0386, against V2's −0.40), so the well-centred DEC theory of
  the proof plan can cover it.
- It is better conditioned: M₁ condition 229, against 1,836.

**Before the sweep,** the midpoint doublet is certified on V2w with the level-2 code, unchanged except for the mesh:
- the reduction controls;
- identification I1–I3 (overlap ≤ 0.02, one copy of each mirror parity in [5, 7], N(5) = 0 and N(7) = 2);
- enclosures of the centre error c and the split d.

**Reported, not gated:** c and d beside level 1's and V2's, and the ratios against level 1.

**If identification fails on V2w,** the sweep stops there and the finding is reported. V2's results stand as certified.

## 1. The blocks

- Link fields decompose under Γ = 2I × 2I into isotypic components α⊠β, with α, β among the 9 irreducible
  representations of 2I (1, 2, 2′, 3, 3′, 4, 4s, 5, 6).
- (−1, −1) acts trivially, so only pairs of the same type occur: both spinorial (2, 2′, 4s, 6) or both not (1, 3, 3′,
  4, 5). That makes 16 + 25 = 41 admissible blocks.
- Which of them actually occur on each mesh is decided by characters, as in stage B's content control, and reported.

**The weight-vector reduction, generalised.**
- For α⊠β, use one weight vector per factor, with explicit unitary matrices: the spin-j matrices of unit quaternions
  for 1, 2, 3, 4s, 5, 6, their Galois conjugates (√5 ↦ −√5) for 2′ and 3′, and 4 ≅ 2 ⊗ 2′.
- Then P_w = (d_α d_β / 120²) Σ ρ_α(a)₀₀* ρ_β(b)₀₀* ρ(a, b). Each line of the block counts once.
- The mirror maps α⊠β to β⊠α. It acts within a block only when α = β, and parities are certified only there.

**Smooth predictions below Λ (reduced counts, one per cluster):**

| block | lines | smooth values |
|---|---|---|
| 1⊠1 | 1 | −2 |
| 2⊠2 | 1 | 1 |
| 3⊠3 | 2 | 6, 6 |
| 2⊠4s, 4s⊠2 | 1 each | 7 |
| 1⊠5, 5⊠1 | 1 each | 10 |
| 4s⊠4s | 2 | 13, 13 |
| 3⊠5, 5⊠3 | 1 each | 14 |
| 2⊠6, 6⊠2 | 1 each | 17 |
| every other admissible block | 0 | none |

That is 14 lines in all.

## 2. What is certified, per block and per mesh

1. **Counts**, by bordered inertia with every rounding carried, as in squares 1 and 2:
   - N(Λ) for every admissible block;
   - for blocks with lines, N at the midpoints of the smooth gaps inside the window (for example N(8.5) and N(11.5)),
     so that each line is placed between known neighbours;
   - N(−3) = 0 for every block, a floor below everything.
2. **Identification**, for blocks with lines: the overlap with the transported smooth cluster, sin θ_max ≤ 0.05.
   Where two lines share a block (3⊠3, 4s⊠4s), each needs one copy of each mirror parity, with order free.
3. **Enclosures** of each line, and its error against the smooth value. These are reported, not gated.

## 3. Gates

| gate | condition | on failure |
|---|---|---|
| S0 controls | the reduction controls of level 2 for every block (weighted maps respect the weight subspaces; the mirror pairs α⊠β with β⊠α; constraints independent); the character contents add up to the full link and site dimensions | stop |
| S1 counts | every certified N(Λ) equals the smooth prediction, on level 1 and V2w | a block with an extra or missing line below Λ is the finding; report it, do not explain it away |
| S2 naming | every line below Λ is named by overlap | report |
| S3 coverage | every admissible block either certified or listed as uncertified, with the reason | nothing is silently skipped |

## 4. Predictions

- **S1** passes on level 1 and V2w. This is low confidence for blocks never examined before, but stage B named every low
  mode on level 1 across the scored contents, and the errors are a few percent.
- **The 4s⊠4s pair at 13** is the closest analogue of the 3⊠3 doublet. I expect it to be split at level 1 by an amount
  similar to the doublet's (about 10⁻²), and less at V2w.
- **Run time:** under an hour for level 1 and a few hours for V2w, dominated by building the weight bases.
- **Block sizes.** The link space is about 40.7 copies of the regular representation of Γ/±1 at V2w (293,040 / 7,200),
  and 5.1 at level 1. So a block α⊠β has about 40.7·d_α·d_β copies at V2w: about 366 for 3⊠3 and about 1,470 for 6⊠6.

## 5. What it means

- **Pass:** on these two meshes the weighted Wilson scheme has no spurious modes below 19.5 at s = ½, and every smooth
  low mode is present and named. That is a whole-mesh version of the stage D trust result.
- **Fail in some block:** a localized defect of the scheme or the mesh. It is worth more than a pass, because the proof
  plan must then explain or exclude it.
