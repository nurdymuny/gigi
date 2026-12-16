# S_C stage R2: interval Lehmann steps on the folded path (registration of design, before code)

26 November 2026. **REGISTRATION of design.** Nothing in this note has been computed. It is the last piece before
S_C can be stated as proved at the controls.

## What is already in place

- **Base.** B3′ with the ray-aware fold: (0.36, 0.17) at g² = 0.002 and (0.45, 0.25) at g² = 0.004. D ≥ 0 is
  proved (R1.8.4), so H_s = H₀ + sD increases in s. The base spectrum is enclosed by R1.4 (re-run at the folded
  constants: R2.0 below).
- **Outside.** inf V ≥ ρ_C off the tube, proved at both controls (outside-bound registration).
- **Floating path.** 2–3 real steps per control, with ℓ₅ − ρ_C = +0.21 to +0.24 at the last step (R1.9.2).
- **Route.** Lemma R, and λ₅(H) ≥ min(ℓ₅(H_s), ρ_C) for any step (R1.8.5).

## The trial functions: cut Hermite states (chosen over Kummer moments)

The floating VSCF trial functions are combinations of exact Robin eigenfunctions of the base: Kummer radials times
harmonics. Enclosing their matrices needs about 10⁵ rigorous radial moments ∫ r^{2+k} R_a R_b dr. A timing test of
Arb's rigorous integrator (`acb.integral`) took about 13 s per integral, so that route is weeks of CPU. It is not
taken.

**Chosen:** u = ηψ, with ψ a polynomial times a Gaussian in z (Hermite functions with per-block frequencies, so
VSCF-like coefficients fit) and η a smooth cutoff that is ≡ 1 well inside the tube and ≡ 0 near its wall.
- u vanishes near the wall, so u lies in the domain of every H_s (Neumann/Robin) and of H₁. No boundary condition
  needs checking.
- H_s u = η H_s ψ − ½[Δ, η]ψ. Polynomial moments of ψ against D and D² are exact (Kronecker or Gaussian moments, as
  in the exact-moment Rust solver).
- The cut corrections use the existing Arb enclosures:
  - the tail t_k ≥ ‖1_ext ψ_k‖;
  - the leakage ℓ_k ≥ ‖[H, η]ψ_k‖;
  - and τ_k ≥ ‖1_ext (H_s − σ)ψ_k‖ (registered in §3 of the Lehmann registration).
- A₀, A₁ and A₂ follow by the formulas of that §3, with H replaced by H_s.

## Steps

0. **R2.0.** Re-run R1.4 (`helike_sc_r1_base_enclosed.py`) at the folded constants. Every enclosed level must contain
   the floating level. The first step's ρ is an enclosed base level, taken at its lower endpoint.
1. **R2.1.** Interval A₀, A₁ and A₂ for cut Hermite trial states at each floating step's (s, N, ρ).
   - Tests: the exact parts reproduce the floating matrices to 10⁻¹⁰.
   - Mutants: drop t·t, drop ℓ, drop τ, and use the uncut moments.
2. **R2.2.** A verified pencil.
   - Positive definiteness of A₂ − 2ρA₁ + ρ²A₀ by interval Cholesky.
   - Enclosures of the negative τ_i: verified eigenvalue bounds for the symmetric definite pencil, via interval
     Cholesky of B and Gershgorin or Weyl on L⁻¹(A₁ − ρA₀)L⁻ᵀ, with the floating eigenvectors as preconditioner.
   - Then ℓ_k = ρ + 1/τ_i, rounded down.
3. **R2.3.** Chain the steps: each step's ρ is the previous step's interval ℓ_{N′+1}, rounded down.

## Decision rule, per control

- **S_C PROVED** if all three hold:
  - the Lemma R windows check passes;
  - some step's interval ℓ₅ ≥ ρ_C, using the **frozen** ρ_C of the Temple ordering receipt;
  - the outside bound holds at that frozen ρ_C (rerun the outside code with it).
- **UNRESOLVED** otherwise. There is no "S_C false" outcome.

## Risks, stated in advance

- **Cutting costs residual.** η must be ≡ 1 where the states live (|u| ≲ 3.5, |v| ≲ 1.5). The tube gives room, but the
  leakage enters A₁ and A₂ linearly, against a margin of 0.21 on ℓ₅. The leakage gate measured leakage of order
  10⁻³–10⁻² on comparable states, so the margin should hold.
- **The middle steps** (s around 0.3–0.6, N = 23–92) need Hermite trial spaces good enough for many states. Fewer,
  larger steps are possible if the planner is re-run with the cut-Hermite trial quality.
- **Interval widening** in a 2,000-function pencil. The verified-eigenvalue route must use the floating eigenvectors as
  a preconditioner, or the Gershgorin discs will be too wide.

## R2.0 result, 26 November: done

This used `scripts/helike_sc_r1_base_enclosed.py --fold=a,b`, with ω²_red at the lower endpoint of w²_min − a (and
likewise for the stiff block), the enclosed β, and v_J. Log: `research/sc-r1-20261125/r2_0_folded_base_enclosed.txt`.

| | g² = 0.002, fold (0.36, 0.17) | g² = 0.004, fold (0.45, 0.25) |
|---|---|---|
| enclosed product levels below ρ_b (none ambiguous) | 23 | 23 |
| base λ₁ / λ₁₁ | 4.94169 / 7.26443 | 4.83880 / 7.14161 |
| floating Galerkin count, max diff | 23, 1.4·10⁻⁹ | 23, 1.1·10⁻⁹ |
| max enclosure radius | 9.1·10⁻¹⁴ | 9.1·10⁻¹⁴ |

For comparison, the uniform base had 38 and 92 levels, with λ₁₁ of 6.83 and 6.09 (R1.8.3).

## R2 amendment 1, 26 November: the trial functions are the exact base eigenfunctions (no cut); written before code

**Why the cut-Hermite plan is dropped.** A floating check measured the tails of the actual VSCF trial states, built on
proxy balls of radius 9 (soft) and 6 (stiff) standing in for R³ × R³
(`scripts/r2_cut_feasibility.py`; log `research/sc-r2-20261126/cut_tail_feasibility_g0.004.txt`).

At the early steps (s ≈ 0.2–0.5, N = 47), the worst norm left beyond the cut is:

| cut | worst tail |
|---|---|
| \|u\| ≥ 4.5 | about 2·10⁻² |
| \|v\| ≥ 2.0 | about 4·10⁻² |
| \|v\| ≥ 2.6 | about 2·10⁻³ |

Early in the homotopy the soft valley is shallow, so the higher states are broad. At the last step (s = 0.99, N = 13)
the soft tail at 4.0 is 8·10⁻³. Cutting would cost leakage of the order of the margin at the early steps, and
widening the box would not fix the soft side.

**The route taken instead.** The floating VSCF trial states are finite combinations of the exact Robin eigenfunctions
φ = R_{nl}(r)Y_{lm} of the base blocks. These lie in D(H_s) exactly, so no cut, tail or leakage is involved. The only
analytic input is their moments.
- **Radial.** ∫₀ᴸ r^{2+k}R_aR_b dr. With R = r^l e^{−ωr²/2} M(a, l + 3/2, ωr²), this is a convolution of Kummer
  series coefficients against lower incomplete gammas, ½ω^{−(p+1)/2}γ((p+1)/2, ωL²), plus an explicit geometric bound
  on the truncated tail. The eigenvalue E enters as its R1.4 enclosure. A prototype matches quadrature to 10⁻¹⁰ at
  about 20 ms per moment.
- **Angular.** uᵅ = r^{|α|}ûᵅ, and ûₖY_{lm} is an exact finite combination of Y_{l±1,m′}. The angular matrices of ûᵅ
  are exact products of these ladders, computed in Arb.
- **Assembly.** Block moment matrices and the trial matrices A₀, A₁, A₂ in midpoint–radius arithmetic (BLAS, with
  rounding inflated by an a priori γ_n bound). The pencil step is done in Arb at the final size (N ≤ 168).

The box stays at L_u = 5, L_v = 2. The decision rule is unchanged.

**Order.**
- R2.1a: radial moments with tail bounds.
- R2.1b: angular ladders.
- R2.1c: block moment matrices, checked against the floating U^α to 10⁻⁷.
- R2.1d: trial matrices.
- R2.2: verified pencil.
- R2.3: chain the steps.

## R2 amendment 2, 15 December: what the first two runs showed, and the fixes (before any scored run)

**Run 1, 26 November** (`research/sc-r2-20261126/r2_g0.002_run1_matching_refusal.txt`). It refused at its own matching
check. One enclosed soft level differed from its floating partner by 1.0·10⁻⁶ (7.716279274 against 7.716280296). The
floating radial solver is only about 10⁻⁶ accurate at higher l.

**Run 2, 28 November** (`r2_g0.002.txt` and `.json`). It used two changes that were never committed until now:
- **Identity matching.** The enclosed level matched by (l, order) must be the nearest enclosed level of that l to the
  floating one, within 10⁻⁴ and by a margin of at least 100×.
- **A disk cache of the radial enclosures.** Enclosing the soft block took 129,209 s.

The run ended with η = NaN and every interval bound −∞, so the chain broke at step 1.

**Diagnosis, 15 December.**
1. **The trial matrices are right.** Step 1 (s = 0.385, N = 23) was recomputed in floating point twice, once with the exact
   moment matrices and once with the floating ones. The Lehmann bounds agree to about 5·10⁻¹²: ℓ₅ = 7.09167, ℓ₁₁ = 7.46645,
   and B is positive definite (smallest eigenvalue 0.0070). The run's check had found a 0.325 difference in the degree-8
   monomial matrices, but it sits in entries the trial states do not touch. No sign convention is at fault: a fit of
   one sign per radial function flips none.
2. **The NaN was a bug in the pencil step.** η = ‖XᵀBX − I‖ was bounded by summing squares of balls centred near 0.
   Squaring such a ball gives a ball with negative numbers in it, and the square root of the sum is NaN. The NaN passed
   the η < 0.5 test, because comparisons with NaN are false, and turned every bound into −∞.

**Fixes, registered now.**
- The norm is bounded from the upper bounds of |entry|.
- Any bound that is not finite now stops the step.
- The identity matching and the cache are kept as above.

**With the fix, step 1** gives interval ℓ₅ = 7.0916629 against floating 7.0916707, with η 5.7·10⁻⁷ and Weyl shift
6.7·10⁻⁶ (`research/sc-r2-20261215/`).

**Unchanged.** The decision rule stands as registered: the frozen ρ_C of the Temple receipt, the outside bound rerun at
that ρ_C, and the Lemma R windows. A run compared only against a recomputed ρ_C is provisional and not a verdict.

**The steps** are the floating R1.9 paths at planning loss 0.03, as recorded in
`research/sc-fold-homotopy-20261126/v2_proved_*.json`:
- g² = 0.002: (0.385, 23), (0.98625, 13);
- g² = 0.004: its three steps, with the values read from that receipt, not retyped.

## R2 amendment 3, 15 December: input checks before the scored runs, and what changes

Amendment 2's fix was followed by a provisional run at g² = 0.002 (`research/sc-r2-20261215/r2_g0.002.*`). It gave
interval ℓ₅ = 7.5479 against the recomputed threshold 7.3169. Before scoring anything I checked that run's inputs, and
four of them need fixing. That run is kept as a receipt, not scored.

**1. The base constants were rounded the wrong way.** The R1.3 receipts printed v_J and β rounded to nearest (6
decimals), and those printed values were passed to the runs. Recomputed at full precision
(`research/sc-r2-20261215/const_check.*`):

| | proven bound | value used | safe? |
|---|---|---|---|
| g² = 0.002, v_J ≥ | −0.00093933687526… | −0.000939 | no: 3.4·10⁻⁷ too high |
| g² = 0.002, β_u ≤ | 0.04628502571722… | 0.046285 | no: 2.6·10⁻⁸ too low |
| g² = 0.002, β_v ≤ | 0.00375612722564… | 0.003756 | no: 1.3·10⁻⁷ too low |
| g² = 0.004, v_J ≥ | −0.00161645126217… | −0.001616 | no: 4.5·10⁻⁷ too high |
| g² = 0.004, β_u ≤ | 0.07187555707059… | 0.071876 | yes |
| g² = 0.004, β_v ≤ | 0.00545653072913… | 0.005457 | yes |

Safe means that the base form lies below the true one: v_J used ≤ min V_J, and β used ≥ max |∂ₙJ|/(2J) on its face.
- **From now on,** each constant is its proven bound rounded outward at the 10th decimal place:
  - g² = 0.002: v_J = −0.0009393369, β_u = 0.0462850258, β_v = 0.0037561273;
  - g² = 0.004: v_J = −0.0016164513, β_u = 0.0718755571, β_v = 0.0054565308.
- The radial enclosures are therefore recomputed at both controls.

**2. Directed rounding.**
- **The base frequencies** are now the interval lower end of w²_min − a (and w²_min − b), rounded down to a double. It
  had been rounded to nearest. The fold proof (R1.8.4) holds with the frequency as an Arb ball, and D = P − W₀ only
  grows as the base frequency decreases, so any value at or below the ball is covered.
- **The first ρ** is the (N + 1)-th smallest lower end of the enclosed product list, rounded down.
- **Every interval Lehmann bound** is rounded down.

**3. Completeness of the base list** is now checked in the driver.
- The radial caches hold every level below their cut, for every l: the Prüfer count of R1.4.
- So the product list is complete below B = min(X_u + E_v,min, E_u,min + X_v), with X the first unused enclosed level
  of a block (or its cut).
- The run stops if the first ρ exceeds B. At g² = 0.002, with the old constants, B = 13.603 against ρ = 8.1746.

**4. Correction to amendment 2.** It said the degree-8 mismatch "sits in entries the trial states do not touch". The
accurate statement is that the error is on the floating side.
- The worst entry is a diagonal one, for the l = 7 soft function at E ≈ 9.452. Its relative difference is 1.8·10⁻⁵.
- Its radial moment with k = 8 was computed three ways:
  - exact Kummer series: 65654.080923 ± 5.4·10⁻⁷;
  - an independent 40-digit mpmath quadrature: 65654.0809226440;
  - the floating Galerkin functions: 65655.2452.
- The floating radials are accurate to about 2·10⁻⁵ in the tails, and r⁸ weights the tails.
- The R2.1c gate ("exact against floating to 10⁻⁷") was absolute, which is wrong for entries of size 10⁴. It is
  replaced by:
  - the relative difference, reported;
  - the independent quadrature of the worst pair, required to agree with the exact moment within its radius.

**5. The frozen ρ_C.** The Temple receipt has one value per (g², Mq). S_C is checked against each of the four, as
τ = ρ_C − V_bg in Arb (`research/sc-r2-20261215/frozen_tau.txt`).

| control | Temple verdict | frozen ρ_C (upper end) | τ | τ − recomputed |
|---|---|---|---|---|
| g² = 0.002, Mq 6 | ORDERED | −87.73782566196785 | 7.316861838 | +4.5·10⁻⁶ |
| g² = 0.002, Mq 8 | ORDERED | −87.73782787447246 | 7.316859626 | +2.3·10⁻⁶ |
| g² = 0.004, Mq 6 | UNRESOLVED | −40.213298650921786 | 7.314045099 | +9.8·10⁻⁵ |
| g² = 0.004, Mq 8 | ORDERED | −40.21331603731337 | 7.314027713 | +8.0·10⁻⁵ |

- **The outside bound (O1 and O2)** is rerun at each of the four values. Its old minimum O1 margin was printed as
  0.0001, so at g² = 0.004 this is a real test.
- **The Lemma R windows** use conservative upper ends, centre + s + μ + max(r, residual) of each window. At g² = 0.002
  the Helike windows end at −88.5324 (Mq 6) and −88.5537 (Mq 8), against −87.7378. Lemma 3 holds in the receipt.

**6. Speed only.** The angular momenta of a radial enclosure run side by side. Each l is the same R1.4 computation, and
the scan still stops at the first l with no level below the cut. The serial soft block took 36 h, because Arb's
interval Kummer enclosures are wide and the zero counter subdivides deeply. Validation, stiff block of g² = 0.002 at the 28 November constants (`validate_parallel.*`):
- **Parallel against serial, in this environment:** the same 14 levels with the same l and identical midpoints. The
  radii differ by at most 10⁻¹⁶, because Arb's error bounds depend on its internal caches, which a fresh worker
  process does not share. The enclosures overlap.
- **Against the 28 November cache:** the same levels and identical midpoints.
- **The check is therefore** the same levels, the same l and overlapping enclosures, not identical strings.

**The scored runs.**
- Both controls use the constants of item 1 and soft cut 10.
  - At g² = 0.004, a floating probe puts the trial norm² lost at that cut at ≤ 3.1·10⁻⁶ (`probe_cuts_g0.004.log`).
- The steps are the LOSS 0.03 paths with the receipt's values:
  - g² = 0.002: 0.385:23, 0.9862500000000001:13;
  - g² = 0.004: 0.22875:168, 0.5075000000000001:47, 0.99375:13.

**Decision, per (g², Mq): S_C PROVED** if all three hold:
- the windows check passes;
- the best interval ℓ₅ is at least that τ (as an Arb comparison);
- O1 and O2 are PROVED at that frozen ρ_C.

Otherwise the result is UNRESOLVED.

## R2 amendment 4, 15 December: the O2 budget (written after the frozen O2 runs at g² = 0.004 stopped, before any rerun)

**What happened.** The outside registration allows O2 1,000,000 cells. The frozen-threshold reruns used that budget,
and at g² = 0.004 both stopped there, UNRESOLVED at 1,000,001 cells:
- Mq 6: 469,714 clear, 24,077 near the ring; open cell at r ≈ 32.9–34.1;
- Mq 8: 472,879 clear, 23,900 near the ring; open cell at r ≈ 25.3–26.6.

Receipts: `research/sc-r2-20261215/outside/o12_g0.004_Mq{6,8}_frozen.txt`. The runs at g² = 0.002 were still going
when this was written.

**A disclosure about the November record.** The November O2 verdicts, PROVED at 1,456,309 cells (g² = 0.002) and
1,065,667 cells (g² = 0.004), are over that same 1,000,000-cell budget. No amendment raising it is on record. The
command line, not the receipt, must have carried a larger `--budget`. Each of those cells was cleared rigorously, so
the bounds hold. By the letter of the registration, though, those runs were over budget, and the record should have
said so. I found this on 15 December.

**The change.**
- The budget is a stopping rule, not a mathematical condition. A cell counts only when it is rigorously cleared, so a
  larger budget can turn UNRESOLVED into PROVED only if the bound is true. It cannot manufacture a pass.
- O2 at the four frozen thresholds is rerun with a budget of 4,000,000 cells, about 2.7 times the largest November
  need, set now before the rerun.
- O1's budget (400,000 boxes) is unchanged; it needed about 6,000.
- PROVED still means every cell is cleared. If a rerun stops at 4,000,000, that threshold is UNRESOLVED, and the open
  cell is reported.

## R2 amendment 5, 15 December: tests and mutants for the scored code (written after the results, before any test is run)

**Why.** The protocol says that no result is reported from code whose mutants survive. The only mutants this
registration listed (drop t·t, ℓ or τ; uncut moments) belonged to the cut-Hermite design, which amendment 1 dropped.
The code that produced the 15 December results (`498fa81e`, scored in `1a19fcea`) was never mutant-tested. I reported
S_C as PROVED before closing that gap, and I should have flagged it. Until the battery below passes, the register
update waits.

**Tests**, on the scored code, at g² = 0.002 unless stated:

| test | what it checks | pass |
|---|---|---|
| T1 base exactness | trial states = the exact base eigenfunctions of the 23 lowest product levels, s = 0, through the same assembly and verified pencil | every bound finite, ℓ_k ≤ the upper end of λ_k(H₀), and λ_k − ℓ_k ≤ 10⁻⁸ |
| T2 the first ρ | the scored first ρ against λ_{N+1}(H₀), enumerated independently from the radial caches (every l, every level, multiplicity 2l+1) | ρ ≤ the lower end of the independent λ_{N+1}, at both controls (N = 23 and 168) |
| T3 radius honesty | T1's matrices with their midpoints pushed up by 10⁻⁶ inside declared radii of 2·10⁻⁶ | ℓ_k ≤ the upper end of λ_k(H₀) |
| T4 directed rounding | `down()` on ±1/3, ±π and 10⁻³⁰⁰ | the result is ≤ x exactly, and is the largest double ≤ x |
| T5 completeness | the scored B against B recomputed independently from the caches; and a case with a level removed below ρ | equal to 10⁻¹²; the removed level is flagged (ρ > B) |
| T6 the frozen threshold | the run's τ against arb(receipt ρ_C, upper end) − V_bg from the model, recomputed independently | equal within the radii, and different from the recomputed threshold |
| T7 the constants | the scored v_J, β_u, β_v against the full-precision R1.3 bounds | v_J used ≤ bound; β used ≥ bound (all six) |
| T8 exact against floating | step 1's bounds from the exact moments against the floating route (the diagnostic of amendment 2) | \|Δℓ_k\| ≤ 10⁻⁶ for k ≤ 11 |

**Mutants.** Each is a source edit of a copy of the scored code. **Each must make at least one test fail.**

| mutant | edit | expected to be caught by |
|---|---|---|
| M1 | the Weyl shift set to 0 | T3 |
| M2 | the matrix radii dropped when building Arb matrices | T3 |
| M3 | the 28 November Frobenius bound (squares of balls, no finiteness guard) | T1 |
| M4 | the first ρ taken one level too high (index N + 1) | T2 |
| M5 | `down()` replaced by round-to-nearest | T4 |
| M6 | the completeness bound B taken as a max instead of a min | T5 |
| M7 | the verdict compared with the recomputed threshold instead of the frozen one | T6 |
| M8 | the 6-decimal constants of 26 November | T7 |
| M9 | the s²·D² term dropped from A₂ | T8 |
| M10 | the upper end of τ taken without the Weyl shift (midpoint only) | T3 |

**Decision.**
- **All tests pass on the scored code and all ten mutants are caught:** the S_C result stands as reported, and the
  register update proceeds.
- **A test fails on the scored code, or a mutant survives:** that is the finding. S_C returns to UNRESOLVED until it
  is fixed and the affected runs are redone.

**Correction to amendment 5, before any test is run.** T8's pass rule ignored the certified widening. The interval bound
sits below the floating one by design, by about the Weyl shift (5.7·10⁻⁶ at step 1). T8 now passes if:
- ℓ_k(interval) ≤ ℓ_k(floating) + 10⁻⁹, so the rigorous bound is never above the floating one; and
- ℓ_k(floating) − ℓ_k(interval) ≤ 10 × (the step's Weyl shift) + 10⁻⁶,

for k ≤ 11. M9, which drops the s²·D² term from A₂, moves the bounds by far more than either margin.

T1 and T3 need a real gap between the N-th level and ρ. If the 23rd and 24th product levels are degenerate, the test
uses the nearest N with a gap of at least 10⁻², and says so.

**Second correction to amendment 5, before any test is run.**
- **M4 is an equivalent mutant at both controls.** I looked at the cached base levels before running anything. Levels
  N + 1, N + 2 and N + 3 coincide: 8.174557382 at g² = 0.002 and 10.577177198 at g² = 0.004, degenerate clusters of
  multiplicity at least 3. So taking index N + 1 gives the same ρ, and no test can catch it.
- M4 is kept, and is expected to survive as an equivalent mutant.
- **M4′ is added:** the first ρ taken as the next distinct level above λ_{N+1}. It is caught by T2 if T2 works.
- The battery passes only if every non-equivalent mutant is caught.

T1 and T3 keep N = 23: the gap from level 23 (7.672048) to ρ is 0.50.
