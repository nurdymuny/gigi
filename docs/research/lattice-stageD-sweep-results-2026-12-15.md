# Stage D, the all-blocks sweep: no spurious low modes on either mesh (results)

Bee Rosa Davis · 15 December 2026 · Results of the registered sweep
([registration](lattice-stageD-sweep-registration-2026-12-15.md); step 0 in
[its own note](lattice-stageD-sweep-step0-V2w-results-2026-12-15.md)). The code is `stageD_sweep.py`, with
`sweep_irreps.py` and `sweep_frob.py`. Receipts: `stageD_sweep_level{1,2w}.{json,log}`; the scoring is
`stageD_sweep_score.py` → `stageD_sweep_score.txt`.

## In plain words

**On both meshes, the lattice has exactly the smooth theory's low modes, and nothing else.** This is level 1 and V2w,
at the sphaleron s = ½.
- In every one of the 41 symmetry blocks, the number of lattice modes below every registered threshold equals the
  smooth count, each count certified with every rounding carried.
- That holds at the floor −3, at each gap midpoint, and at the cutoff 19.5.
- Both meshes have 14 modes below 19.5, the same 14 as the smooth theory, each in the right block.
- The blocks cover the whole field space exactly: 36,720 and 293,040 dimensions.

**This widens stage D from one block to whole meshes.** Squares 1 and 2 certified one doublet. The sweep certifies
that no other low mode, real or spurious, exists anywhere below 19.5.

**Refinement helps every mode.**
- From level 1 to V2w the error of every low mode falls: by 3.6 to 4.4 times for the lowest ones (−2, 1, 6, 7, 10),
  and by 10 to 22 times for those at 13, 14 and 17.
- These are factors between two fixed meshes, not a rate.

## Results

| gate | level 1 | V2w |
|---|---|---|
| S0 controls: invariance of every reduced space; independent constraints; the blocks cover the field space | ≤ 8.8·10⁻¹⁴; yes; 36,720 of 36,720 | ≤ 6.0·10⁻¹⁴; yes; 293,040 of 293,040 |
| S1 counts at σ = −3, −0.5, 3.5, 6.5, 8.5, 11.5, 13.5, 15.5 and 19.5, in all 41 blocks | all certified, all equal to the smooth count | all certified, all equal to the smooth count |
| S3 coverage | 41 of 41 blocks | 41 of 41 blocks |

**The 14 lines below 19.5**, as lattice line (error against smooth), from `stageD_sweep_score.txt`:

| block | smooth | level 1 | V2w | error ratio |
|---|---|---|---|---|
| 1⊠1 | −2 | −2.061426 (−0.0614) | −2.014123 (−0.0141) | 4.35 |
| 2⊠2 | 1 | 1.006877 (+0.0069) | 1.001797 (+0.0018) | 3.83 |
| 3⊠3 | 6 | 6.051396 (+0.0514) | 6.014123 (+0.0141) | 3.64 |
| 3⊠3 | 6 | 6.058784 (+0.0588) | 6.015544 (+0.0155) | 3.78 |
| 2⊠4s and 4s⊠2 | 7 | 7.078444 (+0.0784) | 7.020285 (+0.0203) | 3.87 |
| 1⊠5 and 5⊠1 | 10 | 10.081247 (+0.0812) | 10.022818 (+0.0228) | 3.56 |
| 4s⊠4s | 13 | 12.942666 (−0.0573) | 12.996262 (−0.0037) | 15.34 |
| 4s⊠4s | 13 | 12.951267 (−0.0487) | 12.997795 (−0.0022) | 22.10 |
| 3⊠5 and 5⊠3 | 14 | 13.966781 (−0.0332) | 14.001627 (+0.0016) | 20.41 |
| 2⊠6 and 6⊠2 | 17 | 16.908072 (−0.0919) | 16.991433 (−0.0086) | 10.73 |

Mirror-partner blocks (α⊠β and β⊠α) give identical lines, as the mirror requires.

## Predictions, scored

| registered | outcome |
|---|---|
| S1 passes on both meshes | yes |
| the 4s⊠4s pair at 13 is split at level 1 by an amount similar to the doublet's (about 10⁻²), and less at V2w | split 0.0086 at level 1 (the doublet: 0.0074) and 0.0015 at V2w. Yes. |
| run time under an hour for level 1 and a few hours for V2w | 4 minutes and 27 minutes. The Frobenius bases need no group average. |

## Disclosures

1. **The weight bases.** They are built by Frobenius reciprocity: stabilizer intertwiners carried over each orbit by
   one block per link. The construction was validated on level 1 against square 1's 3⊠3 lines and stage B's lines
   before any sweep run (`8bbbd6cb`).
   - A first version normalised the spin matrices wrongly. They were homomorphisms but not unitary, and 3⊠3 came out
     wrong.
   - That was caught by the same validation and fixed before the commit.
2. **The σ list.** The first level-1 run placed two σ's on degenerate smooth levels (6 = 6 and 7 = 7, with floating
   rounding). The registration says gaps between distinct levels. That run was replaced; no other count changed.
3. **Naming (S2), first version.** When this note was first written, naming by overlap had been run only for 3⊠3
   (certified, in squares 1 and 2 and step 0). It has since been run for every block; see the section below. The
   naming is floating point; only 3⊠3's angles are certified.
4. **Background.** All of this is at the prescribed field, the restricted midpoint. Step 0 flagged a larger
   doublet–gauge coupling on V2w, so the V2w relaxation is still to be measured.

## What it means

- **On these two meshes,** at s = ½ and below 19.5, the weighted Wilson scheme is spectrally correct: no spurious
  modes, no missing ones, and every mode in its right symmetry block.
- **For The Lowest Note,** this is the finite-mesh, classical form of what H2's statement asks of the quantum theory:
  multiplicities, and no extra low states outside the retained sector. It is still a COMPUTED, supporting entry, not
  a proof.
- **For the proof plan,** it is the empirical side of spectral correctness. The theorem has to explain it.
- **It is not a rate.** It covers only s = ½ and the round sphere.

## S2, naming by overlap (added 15 December, later)

Receipts: `stageD_sweep_naming.{py,log,json}`.

**The method.** For every block with lines below 19.5, the smooth cluster is carried to the mesh by the bridge, the same
transport as the squares. It is then reduced to the block's w-weight subspace, projected into the gauge slice, and
compared with the lattice lines by principal angles in the M₁ geometry. The registered criterion is
sin θ_max ≤ 0.05. This is floating point.

**The check.** The 3⊠3 doublet's floating angles equal its certified ones: 0.009454 on level 1 (certified 0.009454319)
and 0.003056 on V2w (certified 0.003055874).

| block | smooth | sin θ_max, level 1 | sin θ_max, V2w |
|---|---|---|---|
| 1⊠1 | −2 | 0.002011 | 0.000562 |
| 2⊠2 | 1 | 0.003238 | 0.001073 |
| 3⊠3 (2 lines) | 6, 6 | 0.009454 | 0.003056 |
| 2⊠4s, 4s⊠2 | 7 | 0.008363 | 0.002594 |
| 1⊠5, 5⊠1 | 10 | 0.011052 | 0.003390 |
| 4s⊠4s (2 lines) | 13, 13 | 0.021615 | 0.007185 |
| 3⊠5, 5⊠3 | 14 | 0.020181 | 0.006633 |
| 2⊠6, 6⊠2 | 17 | 0.023219 | 0.007650 |

**Result.** Every line below 19.5 on both meshes is named by its smooth cluster, the worst at 0.0232 (level 1) and
0.0077 (V2w), against 0.05.
- In every block the transported cluster's weight rank equals the number of lattice lines: 1, or 2 for the degenerate
  pairs.
- The angles shrink 3 to 4 times from level 1 to V2w, like the errors.

**S2 passes**, in floating point, for every block. With S0, S1 and S3, the sweep is complete: on both meshes, every
low mode is present, counted with certainty, in its right block, and named by its smooth partner.

