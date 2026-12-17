# Stage D, level 2b: relaxing the background on level 2 (results)

Bee Rosa Davis · 15 December 2026 · Results of the registered run
([registration](lattice-stageD-level2b-registration-2026-12-15.md), with Amendments 1 and 2).
- **The scored run** is the third, under Amendment 2 (`f58b1fff`). Its code and its level-1 validation were committed
  before it.
- **Receipts** are in `research/lattice-bridge-20261214/`. The scoring is `stageD_level2b_score.py` →
  `stageD_level2b_score.txt`.

## In plain words

**The level-2 improvement survives at the lattice's own stationary point.**
- On level 2 the background was relaxed from the prescribed midpoint field to the nearby stationary point of the
  weighted Wilson action.
- The same doublet was re-identified there.
- Neither error moved by a material amount: the centre by at most 3.3·10⁻⁵ against a threshold of 9.75·10⁻⁴, and the
  split by at most 6.5·10⁻⁵ against 1.77·10⁻⁴.

**The relaxed point is the real thing.**
- The gradient there is 6.1·10⁻¹², against 0.136 at the prescribed field.
- The doublet's coupling to the gauge directions is 7.4·10⁻¹⁴, against 2.4·10⁻⁴.
- So the coupling that made me ask this question (a seventh of the split) belonged to the prescribed field, not to the
  lattice's own critical point.

**What it took: three runs and two amendments**, all reported below. The first run crashed. The second certified the
stationary point but not the doublet. The third certified both.

**What this is not.** It is not a convergence rate, and it covers one block on two fixed meshes.

## Gates

| gate | registered | result | verdict |
|---|---|---|---|
| 1, the count | mirror-even invariant link fields minus the rank of the gauge map on mirror-even invariant gauge fields | 15 link directions (44 invariant, mirror trace −14, 21 orbits); the 4 invariant gauge copies are all mirror-odd, so the rank is 0 and n = 15 | pass |
| 2, one stationary point | a local interval root certificate in a gauge-fixed chart; coverage of the fixed tangent space | one root in a box of radius 1.61·10⁻¹², unique up to 1.42·10⁻⁴; DF eigenvalues in [147.2, 30454.0], none negative; coverage rank 15 (smallest singular value 3.14 against 1.6·10⁻⁸) | pass |
| 3, identification | reduction controls; N(5) = 0 and N(7) = 2; one line of each parity; sin θ_max ≤ 0.02 | controls pass (residuals ≤ 1.0·10⁻¹⁴); N(5) = 0 and N(7) = 2, certified (inertia radius 5.1·10⁻⁷); one of each parity, even lower; sin θ_max ≤ 0.013622 | pass |
| 3, the changes | each change inside its threshold | Δc ∈ [−3.2837·10⁻⁵, +3.1534·10⁻⁵], at most 0.034 of 9.75·10⁻⁴; Δd ∈ [−6.4532·10⁻⁵, +6.4208·10⁻⁵], at most 0.365 of 1.77·10⁻⁴ | **both below** |

**The lines.**
- Relaxed: 6.0088715313 and 6.0106415888.
- Prescribed field: 6.0088721020 and 6.0106423212.

The two lines moved by less than 10⁻⁶. The certified intervals are wider, about ±3.2·10⁻⁵ per line, because that is
the resolution of the registered enclosure grid at this inertia radius.

**Reported, not scored.**
- Relaxed to relaxed, level 1's relaxed lower bound over level 2's relaxed upper bound: 5.628 for |c| and 4.030 for d.
  At the prescribed field the same ratios were 5.646 and 4.170.
- The displacement: |t*| ≤ 9.7·10⁻⁵ in the M₁-normalised chart.

## Predictions, scored

| | registered prediction | outcome |
|---|---|---|
| gate 1 | n_link ≥ 2, n_gauge ≤ 4, rank = n_gauge, n between 4 and 22, most likely about 10 | n_link = 15, n_gauge = 0, rank 0, n = 15. Met. The structure was not what I expected: the four invariant gauge copies are mirror-odd, so none is subtracted. |
| gate 2 | one certified stationary point, with displacement comparable to level 1's 3.4·10⁻⁴ | certified. The displacement is about 3.5× smaller (9.7·10⁻⁵), not "comparable" in any strict sense. |
| gate 3 | the same pair, both changes below materiality, the centre more comfortably than the split | all three as predicted (0.034 and 0.365 of the thresholds) |

## The three runs

1. **Run 1** (`stageD_level2b_run1.log`).
   - Gates 1 and 2 passed, with a root box of 3.7·10⁻¹⁰.
   - Carrying the background over that box (1.3·10⁻⁹ per entry) inflated gate 3's radius to 3.4·10⁻⁴. Only the
     window counts certified.
   - The code then crashed in the joint-enclosure fallback.
   - **Amendment 1:** F evaluated in Arb balls, and the crash fixed.
2. **Run 2** (`stageD_level2b_run2.log`).
   - The box shrank to 6.6·10⁻¹¹, the background to 2.3·10⁻¹⁰, and gate 3's radius to 6.1·10⁻⁵. That is still above
     the 2.4·10⁻⁵ needed at the doublet's midpoint.
   - A bug appeared: the angle step printed a negative "certified bound", because the Davis–Kahan gap went negative
     with the inflated basis error. Identification failed anyway.
   - **Amendment 2:**
     - the chart built from orbit representatives, with a per-entry error bound;
     - the triangle weights as Arb balls from their orbit intervals;
     - 50-digit intervals entering Arb without passing through doubles;
     - Arb at 128 bits;
     - a guard on the Davis–Kahan gap.
3. **Run 3**, the scored run. The box is 1.6·10⁻¹², the background 1.9·10⁻¹² per entry, and gate 3's radius
   5.1·10⁻⁷.

## Disclosures

1. **Precision.** Amendment 1's Arb steps ran at Arb's default 53-bit precision, because the lattice scripts never set
   it. That is rigorous but coarse. Amendment 2 sets 128 bits.
2. **The angle bug.**
   - In run 2 the overlap step printed a negative bound (−0.0046) when the Davis–Kahan gap was negative. It is now
     reported as not certified.
   - The level-2 control (restricted to restricted) had a positive gap, with a pair term of 2.4·10⁻⁵, so its result is
     unaffected.
   - In run 3 the pair term is 1.1·10⁻², larger than at the control, because the relaxed basis error is larger.
     The bound still passes.
3. **The chart's two error bounds.**
   - The orbit construction gives a per-entry bound of 4.6·10⁻¹² at level 2 (3.0·10⁻¹³ at level 1).
   - Its column bound, 2.5·10⁻⁹, is looser than the projection route's 4.1·10⁻¹¹.
   - The per-entry bound is what shrinks F's ball. The column bound is used only where a norm is needed: the tangent
     error and coverage. Both still pass with room.
4. **Environment.** The host's Python 3.11 (numpy 1.26.4, scipy 1.10.1, mpmath 1.3.0) and python-flint 0.9.0, as
   registered. Docker still cannot start containers.
5. **Run time.** The run took 50 minutes at reduced priority, beside the S_C runs.

## What it means

As registered (§6), **both below**:
- the level-2 improvement holds at the lattice's own nearby stationary point, within materiality;
- the claim widens from the prescribed field to the lattice's own critical point, for this block, on these two meshes;
- it is still not a rate.

The restricted midpoint was a valid benchmark at level 1 (square 1b) and is again at level 2.

**Next**, drafted for review:
- the all-blocks sweep: every symmetry block on both meshes, so that "no spurious low modes" holds for whole meshes;
- the proof-route plan for the convergence theorem.

## Receipts

| file | what |
|---|---|
| `stageD_level2b.py` → `stageD_level2b.json`, `stageD_level2b_run3.log` | the scored run (Amendment 2) |
| `stageD_level2b_run1.log`, `stageD_level2b_run2.log` | the first two runs |
| `stageD_level2b_level1_validation*.{json,log}` | level-1 validation before each level-2 run (original, Amendment 1 `_a1`, Amendment 2 `_a2`) |
| `stageD_level2b_score.py` → `stageD_level2b_score.txt` | the scoring above, read from the receipts |

## V2w (Amendment 3), 15 December: the same check on the well-centred mesh

Receipts: `stageD_level2b_w.{json,log}`. The code is Amendment 2's, unchanged. The control is sweep step 0.

> **Update, 16 December 2026.** The [rigorous replay](lattice-stageD-step0-rigorous-replay-2026-12-16.md) of this
> check uses a corrected sign test and basis bound, on the rigorously replayed step 0.
> - The changes become Δc ∈ [−1.576·10⁻⁵, +1.057·10⁻⁵] and Δd ∈ [−2.658·10⁻⁵, +2.608·10⁻⁵], still both below.
> - The box radius in gate 2 is 1.46209983·10⁻¹². It is an upper bound, so it should read 1.47·10⁻¹², not 1.46·10⁻¹².

**In plain words.** On V2w the doublet's coupling to the gauge directions was 46% of the split at the prescribed field,
which is why this was measured. Relaxing to the lattice's own stationary point still moved nothing that matters: the
centre by about 1% of its threshold, the split by about 15%.

| gate | result | verdict |
|---|---|---|
| 1 | 14 mirror-even invariant link directions (41 invariant, mirror trace −13, 19 orbits); the 4 invariant gauge copies are mirror-odd, so the rank subtracted is 0 and n = 14 | pass (predicted 12–15) |
| 2 | one root in a box of radius 1.46·10⁻¹², unique up to 8.35·10⁻⁴; DF eigenvalues in [150.0, 9882.0], none negative; coverage rank 14; background carried over the box 9.21·10⁻¹³ per entry | pass |
| 3, identification | N(5) = 0 and N(7) = 2, certified (radius 2.8·10⁻⁷); one line of each parity, even lower; sin θ_max ≤ 0.004062 | pass |
| 3, the changes | Δc ∈ [−1.291·10⁻⁵, +7.719·10⁻⁶] against 1.48·10⁻³; Δd ∈ [−2.088·10⁻⁵, +2.038·10⁻⁵] against 1.42·10⁻⁴ | **both below** |

**Reported, not scored.**
- At the relaxed point: ‖∇S‖ = 4.2·10⁻¹² and coupling 7.6·10⁻¹⁴. The displacement is |t*| ≤ 1.9·10⁻⁴.
- Relaxed-to-relaxed, level 1's relaxed lower bound over V2w's relaxed upper bound: 3.712 for |c| and 5.127 for d.

**Predictions:**
- gate 1: met;
- gate 2: met;
- gate 3: met. I leaned toward "below" for both, with the split the one at risk. It used about 15% of its threshold,
  against the centre's 1%.

**What it means.** On both level-2 meshes, the improvement over level 1 survives at the lattice's own critical point.
On V2w it is at least 3.7× (centre) and 5.1× (split). The prescribed-field coupling, even at 46% of the split, did not
predict a material shift.
