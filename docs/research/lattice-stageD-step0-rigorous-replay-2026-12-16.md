# Sweep step 0 and the V2w relaxation check, replayed rigorously (results)

Bee Rosa Davis · 16 December 2026 · The doublet certificate that the lattice-bridge draft quotes, rechecked after the
[replacement-chart certification](lattice-routeB-newchart-results-2026-12-16.md).

**Receipts** (in `research/lattice-bridge-20261214/`):
- the sign test alone: `stageD_level2w_verified.py` → `stageD_level2w_verified.{json,log}`;
- the sign test and the basis bound: `stageD_level2w_rigorous.py` → `stageD_level2w_rigorous.{json,log}`;
- the V2w relaxation check on the rigorous control: `stageD_level2b_w_rigorous.py` → `stageD_level2b_w_rigorous.{json,log}`;
- the scoring: `stageD_level2w_replay_score.py` → `stageD_level2w_replay_score.txt`.

## In plain words

**Nothing qualitative changed.** The V2w doublet is still identified with the smooth level-6 doublet:
- the same certified counts;
- one line of each mirror parity, with the even one lower;
- the overlap bound far under its gate;
- the centre error and the split both enclosed away from zero.

The relaxation check still finds both changes far below materiality.

**The digits changed, because step 0's certificate had two bookkeeping gaps.**
- **The sign test.** Its sign test was the old `count_detail`, the one the replacement-chart work replaced. That test's
  rounding allowance is not a bound as written.
- **The basis distance.** It took two floating quantities without their rounding:
  - the orthonormality defect of a product summed over 293,040 rows;
  - the projection residual, whose 2-norm also came from a floating SVD.

Closing both makes the error budget about six times larger: eA ≤ 4.5·10⁻⁸ against 7.8·10⁻⁹. So the line enclosures
widen tenfold, from ±3.2·10⁻⁷ to ±3.2·10⁻⁶.

**The digits to quote,** rounded outward:

| quantity | step 0 (in the draft) | rigorous replay |
|---|---|---|
| centre error | [0.0148334599, 0.0148340925] | [0.0148306139, 0.0148369386] |
| split | [0.0014206840, 0.0014219490] | [0.0014149919, 0.0014276411] |
| sin θ_max | ≤ 0.003064 | ≤ 0.003207 |
| relaxation: largest change in the centre error, in the split | 1.3·10⁻⁵, 2.1·10⁻⁵ | 1.6·10⁻⁵, 2.7·10⁻⁵ |

## What changed, exactly

### 1. The sign test

`count_detail` (in `stageD_square1_supplement.py`) has three problems:
- it omits the rounding of Q·μ in the residual;
- it scales the rounding of K·Q by a column sum of |Q| where a 2-norm bound is needed;
- it takes ‖QᵀQ − I‖ from a floating product without that product's rounding.

The replays use `verified_inertia` from the replacement-chart certificate instead:
- the eigenvector congruence QᵀKQ, with every rounding bounded;
- Sylvester's law, once ‖QᵀQ − I‖ < ½;
- Weyl's inequality for the signs.

The bordered matrix's error includes the rounding of forming A − σB. A sign counts as certified only with a margin above
1 + 10⁻⁹. The reduced mass of each of the three pencils (the full block and its two mirror parities) is checked positive
definite the same way.

### 2. The basis distance

Suppose o ≥ ‖VᵀV − I‖₂ and r ≥ ‖(I − P)V‖₂, where P is the exact weight projector of rank m, and o, r < ½. Then PV has
rank m. Its polar factor Q is therefore an orthonormal basis of the weight space, and ‖V − Q‖ ≤ r + o + r².

- **o:** VᵀV is summed in row chunks, with that sum's rounding (its γ-factor times |V|ᵀ|V|) and the rounding of
  subtracting I. The 2-norms are upper bounds, inflated for the rounding of their own row and column sums.
- **r** is the sum of three terms:
  - the norm bound of the floating residual;
  - the rounding of evaluating the projector. Each pass is a 120-term sum with at most two 3×3 products per term, so
    the bound is γ₁₃₀ times the absolute sum, and the first pass's error is carried through the second pass;
  - the projector's own error, dP‖V‖.
- **The dimension m:** 369 link and 52 gauge copies. These come from the review's interval character ranks for this
  block, conditional on the exact group action as there. The floating rank check is not used as proof.

Rigorous values on V2w (step 0's in brackets):
- **links:**
  - ‖VᵀV − I‖ ≤ 4.6·10⁻¹¹;
  - evaluation rounding ≤ 1.2·10⁻¹¹;
  - residual ≤ 1.2·10⁻¹¹;
  - distance ≤ 5.8·10⁻¹¹ (2.4·10⁻¹²).
- **gauge sites:** distance ≤ 3.4·10⁻¹² (5.7·10⁻¹³).

## Results (from `stageD_level2w_replay_score.txt`)

| | step 0 | sign test only | rigorous |
|---|---|---|---|
| N(5), N(7), N(6), N(40), N(79), N(mid) | 0, 2, 0, 2, 2, 1 | the same, certified | the same, certified |
| smallest sign margin (rounded down) | 2,416 | 972 | 367 |
| sign radius at σ = 5 | 9.5·10⁻⁹ | 2.3·10⁻⁸ | 6.1·10⁻⁸ |
| eA | 7.8·10⁻⁹ | 7.8·10⁻⁹ | 4.5·10⁻⁸ |
| line half-width | 3.16·10⁻⁷ | 10⁻⁶ | 3.16·10⁻⁶ |
| parities | one of each, even lower | the same | the same |
| sin θ_max | ≤ 0.003064 | ≤ 0.003064 | ≤ 0.003207 |
| identification (overlap, parities, counts) | pass | pass | pass |

**The relaxation check on V2w, rigorous replay.**
- **At the relaxed point:**
  - identification passes;
  - the line enclosures are unchanged at ±10⁻⁵, because there the box around the relaxed background dominates;
  - sin θ_max ≤ 0.003706, against 0.004062 before.
  - The bound went down because the projector's own error, 2.0·10⁻¹⁰, dominates the basis distance there. The
    rigorous bound counts it once and gives 2.6·10⁻¹⁰, where the old bound counted it twice and gave 4.0·10⁻¹⁰.
- **The changes:**
  - the centre error changes within [−0.000015760, 0.000010566], against the threshold 1.48·10⁻³;
  - the split changes within [−0.000026577, 0.000026073], against 1.42·10⁻⁴.
  - Both are below their thresholds, so the verdict is unchanged: the improvement holds at the lattice's own stationary
    point.

## What this does not do

- **It does not re-audit the rest of the certificate.** The overlap certificate's other terms (the transported smooth
  subspace and its image error), the relaxation's gates 1 and 2, and the operator bounds ‖δH‖, ‖δG‖ are used as
  before. They carry their own rounding allowances, which I have not rechecked line by line.
- **It does not remove the exact-group-action condition,** which stands as in the review.
- **It leaves the other Stage D receipts as they were.** Square 1 and 1b on level 1, and level 2 and 2b on V2, used the
  same sign test and basis code. They are not replayed here, and their printed digits carry the same caveat. The draft
  quotes none of them.

## Disclosures

1. **The order of the replays.**
   - The first replay changed only the sign test. While checking it I found the basis gap, and the rigorous replay
     closes both.
   - The sign-only receipts are kept.
   - A relaxation replay started on the sign-only patch was stopped before it finished, and nothing from it was kept.
   - Before the V2w runs, the rigorous code ran once on level 1 as a smoke test; its validation against square 1
     passed. That output is not a receipt and no number here comes from it.
2. **The replays are not bit-identical to step 0.** Each replay reruns the whole pipeline, and threaded sums are not
   bit-reproducible.
   - The floating lines differ from step 0's by at most 9.3·10⁻¹³.
   - Every bound is computed for the replay's own matrices.
   - Gate 1 of the relaxation reproduced exactly, and gate 2 to floating noise.
3. **A radius printed too small.** The level-2b note printed the relaxed root's box radius, 1.46209983·10⁻¹², as
   1.46·10⁻¹². A box radius is an upper bound, so it should read 1.47·10⁻¹². The uniqueness radius, 8.35·10⁻⁴, is a
   lower bound and was correctly rounded down.

## For the lattice-bridge draft (my call)

- **The doublet sentence:** use the rigorous digits above. The parities and the identification are unchanged.
- **The V2w relaxation paragraph** (the proposal on `feat/lattice-bridge-v2w-relaxation`): the shifts are "at most
  1.6·10⁻⁵ and 2.7·10⁻⁵", and the box radius is 1.47·10⁻¹².
