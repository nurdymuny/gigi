# S_C (H1) proved at both controls: R2 results

Bee Rosa Davis · 15 December 2026 · Results of the registered R2 stage
([registration](helike-sc-R2-interval-lehmann-registration-2026-11-26.md), 26 November).
- **Amendments:** 1 on 26 November; 2 (`be462258`), 3 (`498fa81e`) and 4 (`ac922800`) on 15 December, each before
  the scored run it governs.
- **Receipts:** `research/sc-r2-20261215/`. The scoring is `score_sc.py` → `score_sc.txt`.

## In plain words

**S_C is proved.** At both controls (g² = 0.002 and 0.004, t = 3, s = 1.15), and for all four Temple certificates
(Mq 6 and Mq 8 at each), the charge-0 sector has at most two eigenvalues below the frozen threshold ρ_C.

**What that settles.**
- Theorem (A) was proved on 25 November, so S_C was the last hypothesis under the Helike ordering.
- The Helike ordering is now unconditional at both couplings, in the reduced model, supported by three certificates.
  Helike's level lies strictly below the second charge-0 level (the competitor), with certified margins:
  - +0.00718 at (0.004, Mq 8);
  - +0.01004 at (0.002, Mq 6);
  - +0.01206 at (0.002, Mq 8).
- The fourth certificate, (0.004, Mq 6), cannot resolve the ordering on its own, because its residual is too wide.
  The Mq 8 certificate proves it at that same coupling. S_C itself is proved at all four.
- These are statements about the exact quantum operator of the reduced model at the controls, with every rounding
  error counted.

**How wide the inside margins are.**

| | inside interval Lehmann bound ℓ₅ (shifted scale, E − V_bg) | threshold τ = ρ_C − V_bg | inside margin |
|---|---|---|---|
| g² = 0.002 | 7.547907 | 7.316862 | 0.23 |
| g² = 0.004 | 7.503461 | 7.314045 | 0.19 |

- These bound the fifth level of the inside homotopy operator, not of the full operator.
- The outside bound clears the frozen threshold ρ_C, not these larger numbers.
- Together they give λ₅(H) ≥ ρ_C for the full reduced operator, which is exactly what H1 needs.
- The rigorous error budget of the last inside step is 3·10⁻⁶ or less. The inside margin was not close.

**What had to be fixed first**, all found and registered before the scored runs:
1. A NaN bug in the verified pencil (amendment 2).
2. Base constants passed as rounded prints, four of six on the unsafe side by up to 4.5·10⁻⁷ (amendment 3).
3. Rounding to nearest where a proof needs rounding down (amendment 3).
4. An O2 budget that the November proofs had quietly exceeded (amendment 4).

**A consistency check.** The scored g² = 0.002 bound sits 3.37·10⁻⁷ below the provisional one, which was run with
the old constants. That is exactly the amount the corrected v_J lowered the base operator (3.37·10⁻⁷).

## The chain

For each control and each frozen ρ_C:
1. **Neumann bracketing.** It splits H into the gauge-swept product tube around the background orbit and its
   complement, so λ₅(H) ≥ min(λ₅(H_in), inf of the outside potential).
2. **Outside.** inf V ≥ ρ_C off the tube: O1 near the ring, O2 far out, rerun at each frozen threshold.
3. **Inside.** H_in ≥ H₁ = H₀ + D:
   - V_J ≥ v_J and the Robin coefficients β, with outward-rounded constants;
   - D ≥ 0 by the proved fold;
   - so the homotopy H_s = H₀ + sD increases in s, and λ₅(H₁) ≥ λ₅(H_s).
4. **Interval Lehmann.** The verified pencil, chained from the enclosed base, gives ℓ₅(H_s) ≤ λ₅(H_s).
5. **Lemma R.** ℓ₅ ≥ ρ_C gives λ₅(H) ≥ ρ_C. Two Helike levels and two charge-0 levels already lie below ρ_C (the
   windows check and Lemma 3), so charge 0 has at most two.

## Results

**The interval Lehmann chains.**

| control | step | s | N | ρ | interval ℓ₅ | interval ℓ₁₁ | η | Weyl shift |
|---|---|---|---|---|---|---|---|---|
| 0.002 | 1 | 0.385 | 23 | 8.1745573823 | 7.091663617 | 7.466450285 | 4.9·10⁻⁷ | 5.7·10⁻⁶ |
| 0.002 | 2 | 0.98625 | 13 | 8.0590749201 | **7.547907055** | 7.735955112 | 2.8·10⁻⁷ | 2.5·10⁻⁶ |
| 0.004 | 1 | 0.22875 | 168 | 10.5771771984 | 6.811046623 | 7.295144884 | 3.6·10⁻⁶ | 4.1·10⁻⁵ |
| 0.004 | 2 | 0.5075 | 47 | 9.1281068223 | 7.095972965 | 7.469136665 | 1.0·10⁻⁶ | 9.6·10⁻⁶ |
| 0.004 | 3 | 0.99375 | 13 | 8.0700146373 | **7.503461460** | 7.662401742 | 1.3·10⁻⁷ | 4.3·10⁻⁷ |

**The base.**
- The first ρ is the (N+1)-th enclosed product level, rounded down.
- The product list is complete below B: 13.603 at g² = 0.002 and 13.827 at g² = 0.004.
- Every enclosed radial level below each block's cut is used: 30 soft and 14 stiff at g² = 0.002; 36 soft and 14 stiff
  at g² = 0.004.

## Scoring, per (g², Mq)

| control | Temple | τ = ρ_C − V_bg | windows and Lemma 3 | best ℓ₅ ≥ τ | O1 | O2 (cells) | S_C |
|---|---|---|---|---|---|---|---|
| 0.002, Mq 6 | ORDERED | 7.31686183803 | pass (Helike windows end at −88.5324, ρ_C −87.7378) | yes | PROVED (5,167 boxes) | PROVED (1,463,179) | **PROVED** |
| 0.002, Mq 8 | ORDERED | 7.31685962553 | pass (−88.5537) | yes | PROVED (5,167) | PROVED (1,482,613) | **PROVED** |
| 0.004, Mq 6 | UNRESOLVED | 7.31404509908 | pass (−40.9837, ρ_C −40.2133) | yes | PROVED (6,131) | PROVED (1,068,669) | **PROVED** |
| 0.004, Mq 8 | ORDERED | 7.31402771269 | pass (−41.0242) | yes | PROVED (6,131) | PROVED (1,058,103) | **PROVED** |

**The R2.1c gate**, as amendment 3 replaced it: the worst exact-against-floating entry, with its radial moment checked
against an independent 40-digit quadrature.

| | worst entry | relative difference | exact Kummer moment | quadrature | difference |
|---|---|---|---|---|---|
| g² = 0.002 | the l = 7 pair at E ≈ 9.4521, k = 8 | 1.8·10⁻⁵ | 65654.081533 ± 5.7·10⁻⁷ | 65654.0815326124 | 5.7·10⁻¹¹ |
| g² = 0.004 | the l = 8 pair at E ≈ 9.6126, k = 8 | 9.8·10⁻⁶ | 110566.203329 ± 2.9·10⁻⁷ | 110566.2033289816 | 1.3·10⁻¹¹ |

**PASS** at both. The floating radial functions are the inaccurate side.

## Amendment 5: tests and mutants (PASS)

The scored code was mutant-tested after the results were first reported. This was registered as amendment 5, with
two corrections written before any test ran. Harness: `tests_r2.py` → `tests_r2.log`.

| test | result on the scored code |
|---|---|
| T1 base exactness (exact base eigenfunctions, N = 23, gap 0.503) | PASS: every bound finite and at most its level; the bounds are within 8.1·10⁻¹⁰ of the levels |
| T2 the first ρ against λ_{N+1}(H₀), enumerated independently | PASS at both controls: 8.1745573823 = λ₂₄ and 10.5771771984 ≤ λ₁₆₉ |
| T3 radius honesty (midpoints pushed up by 10⁻⁶ inside the radii) | PASS: the bounds stay below the levels, by at least 6.7·10⁻⁴ |
| T4 directed rounding | PASS |
| T5 completeness bound B, recomputed independently | PASS (13.602990663 both ways), and a missing low level is flagged |
| T6 the frozen threshold, recomputed independently | PASS (7.31686183803215), distinct from the recomputed 7.3168573 |
| T7 the constants against the full-precision bounds | PASS |
| T8 exact against the floating route at step 1 | PASS: the interval bounds are never above the floating ones, and are at most 5.33·10⁻⁵ below (allowance 5.83·10⁻⁵) |

| mutant | caught by |
|---|---|
| M1 no Weyl shift | T3 |
| M2 radii dropped | T3 |
| M3 the 28 November Frobenius bound | T1, T3 |
| M4 first ρ one index higher | equivalent, declared before the run: levels N + 1 to N + 3 coincide, so ρ is unchanged |
| M4′ first ρ at the next distinct level (8.58) | T2, T8 |
| M5 round-to-nearest in `down()` | T4 |
| M6 completeness bound as a max | T5 |
| M7 the recomputed threshold in the verdict | T6 |
| M8 the 26 November 6-decimal constants | T7 |
| M9 no s²·D² in A₂ | killed: B is no longer positive definite, and the pencil step refuses |
| M10 τ's upper end without the shift | T3 |

**Two harness bugs**, fixed between runs; no test or mutant outcome changed:
- M8 first read its constants from the provisional receipt, which does not record them. It now uses the 28 November
  command-line values.
- The first summary line did not apply the registered exception for a declared-equivalent mutant. It now does, and it
  counts a run refused by the code's own checks as a kill.

All three logs gave the same per-test and per-mutant results; the last is kept.

## Disclosures

0. **Correction after review.** The first version of this note headed the margin table "the fifth level of the full
   operator is at least" 7.547907 and 7.503461. That overstated it:
   - those are inside Lehmann bounds, on the shifted scale;
   - the outside bound clears only ρ_C;
   - so what is proved for the full operator is λ₅(H) ≥ ρ_C, and 0.23 and 0.19 are inside margins.

   The table is relabelled. The ordering sentence now says that at g² = 0.004 the Mq 8 certificate proves the
   ordering, and Mq 6 cannot resolve it on its own. The theorem is unchanged.
1. **The base constants (amendment 3).**
   - The R1.3 receipts printed v_J and β rounded to nearest, and those prints were passed to the runs.
   - At g² = 0.002, v_J and both β were on the unsafe side; at g² = 0.004, v_J was (by up to 4.5·10⁻⁷).
   - The scored runs use the proven bounds rounded outward at the 10th decimal place (`const_check.*`).
2. **The O2 budget (amendment 4).**
   - The registered budget is 1,000,000 cells. The first frozen O2 runs stopped there, UNRESOLVED, at all four
     thresholds. Their receipts are kept.
   - The November O2 proofs had used 1,456,309 and 1,065,667 cells, over that budget, with no amendment on record.
   - The budget only sets when the search stops: a cell counts only once it is rigorously cleared. Amendment 4 raised
     it to 4,000,000 before the reruns, and all four closed with at most 1,482,613 cells.
3. **The O1 margin.**
   - O1's smallest margin prints as 0.0001 at four decimals.
   - At g² = 0.004 the frozen thresholds sit 8–10·10⁻⁵ above the recomputed one, and O1 needed one more box there
     (6,131 against 6,130). It closed.
4. **The provisional run**, at the old constants (ℓ₅ = 7.5479073922 at g² = 0.002), is kept as a receipt and not scored.
5. **The steps are the R1.9 floating paths** at planning loss 0.03, with values read from the receipts.
6. **Environment and speed.**
   - The host's Python 3.11 with python-flint 0.9.0, mpmath 1.3.0 and scipy.
   - The radial enclosures ran with the angular momenta side by side. That is a speed change only, validated against
     the serial code. The soft blocks took 9,005 s and 3,304 s, against 129,209 s serially in November.

## What it means

**For the Helike ordering.**
- "Helike lies below the charge-0 competitor" is now proved, with no hypothesis left, at both couplings, in the reduced
  model.
- It is supported by three certificates: (0.002, Mq 6), (0.002, Mq 8) and (0.004, Mq 8). At g² = 0.004 the Mq 8
  certificate proves it; Mq 6 cannot resolve it on its own.
- The switch still depends on H8.

**For The Lowest Note**, as proposed edits for the next version; posting is my decision:
- register line 11, H1 (S_C): CONJECTURE → **PROVED** at the controls (this note);
- line 12, Helike lowest at 3 of 4 certificates: CONDITIONAL on H1 → **PROVED** (3 of 4; the fourth stays
  UNRESOLVED);
- "A switch exists": conditional on H8 and line 12 → conditional on H8 alone;
- the quantum-probe report (page 15, "S_C is still a hypothesis"), its README and `sc-plot-data.json`
  ("STATED_HYPOTHESIS") need the same update.

**What it does not settle:**
- anything at the registered grid couplings;
- the location of the switch;
- continuum statements;
- H8.

## Receipts

| file | what |
|---|---|
| `r2_g0.002.{json,txt}`, `r2_g0.004.{json,txt}` | the scored interval Lehmann chains |
| `cache/r2_radial_spectrum_*.json` | the radial enclosures used (all four blocks) |
| `outside/o12_*_frozen.txt` | O1 PROVED, and the first O2 runs stopping at the 1,000,000-cell budget |
| `outside/o2_*_frozen_budget4M.txt` | O2 PROVED at the four frozen thresholds (amendment 4) |
| `frozen_tau.{py,txt}` | the frozen thresholds, converted, and the windows check |
| `gate_r21c.py` → `gate_r21c_g0.00{2,4}.txt` | the R2.1c gate |
| `const_check.{py,log}`, `r2_input_checks*`, `diag_*`, `validate_parallel.*`, `probe_cuts_g0.004.log` | the input checks and diagnostics behind amendments 2 and 3 |
| `r2_g0.002_provisional_amendment2_constants.*` | the provisional run, not scored |
| `score_sc.py` → `score_sc.txt` | the scoring above |
