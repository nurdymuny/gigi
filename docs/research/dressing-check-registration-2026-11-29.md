# Registration: can the fast dressing be absorbed into a renormalized superpotential?

29 November 2026. Written before any number is computed. This is the check named in
`synthesis-2026-11-29.md`.

## The question

In the reduced model, V₁(p) = ½|∇W₁(p)|² with W₁(p) = ½Σ_k ω_k‖p_k‖² − det p, p = gq, ω = (√t, u, u), u = 1/√t.
At one loop the fast fibre adds the Born–Oppenheimer term g²·f(p), with f(p) = ½E₀^fast(2p) in the units of
`scripts/helike_m3_background.py`.

**Hypothesis (H-W).** Near the winding-one well, the dressing is a renormalization of the Chern–Simons superpotential's
own parameters. To first order there is a correction

  δW₁ = ½δω₁‖p₁‖² + ½δω_⊥(‖p₂‖² + ‖p₃‖²) − δg·det p,

three parameters in all, with f(p) = ∇W₁·∇δW₁ + const to second order at p_MC = diag(u, 1, 1).

A general invariant correction has enough freedom to fit any data, so it would not be a test. The content of (H-W) is
that only ω₁, ω_⊥ and g are renormalized.

## Data (seven numbers, t = 3)

The data are directional derivatives of f at p_MC, in the zeta scheme at μR = 1, from `helike zero-point` spectra and
`helike_m3_zeta.zeta_fast`. With e₁ = E₁₁, e₂ = (E₂₂ + E₃₃)/√2, n₁ = (E₁₂ + uE₂₁)/√(1+u²) and
n₂ = (E₂₂ − E₃₃)/√2:
- the gradient components ∂_{e₁}f and ∂_{e₂}f;
- the charge-0 Hessian block ∂²_{e₁e₁}f, ∂²_{e₁e₂}f and ∂²_{e₂e₂}f;
- the charge ±1 entry ∂²_{n₁n₁}f;
- the charge ±2 entry ∂²_{n₂n₂}f.

All are central differences in the field F = 2p with steps h ∈ {0.05, 0.1}, Richardson-combined. The Hessian of an
invariant function is block-diagonal in charge, so these seven numbers are all of the data at second order.

## Model and fit

For b ∈ {½‖p₁‖², ½(‖p₂‖²+‖p₃‖²), −det p} let φ_b = ∇W₁·∇b. The model is δV = Σ c_b φ_b, which is exact algebra.
I compute the same seven directional derivatives of each φ_b at p_MC symbolically, giving a 7×3 matrix M, and solve
the weighted least-squares problem M c ≈ D with weights 1/σ.

## Uncertainty σ (per datum)

σ is the largest of three changes:
1. **Step:** Richardson versus the h = 0.05 value.
2. **Truncation:** jmax versus jmax − 20 in the same run.
3. **Heat-trace window:** τ₀ = 0.02 versus 0.01 and 0.03.

## Verdict rule (fixed now)

Let r = Mc − D, with ‖·‖ the Euclidean norm over the seven numbers.
- **PASS:** ‖r‖ ≤ max(3‖σ‖, 0.02‖D‖).
- **FAIL:** ‖r‖ > 3‖σ‖ and ‖r‖ > 0.10‖D‖.
- **INCONCLUSIVE:** anything else. It is reported as such, never rounded to PASS.

## Known-answer gates (must pass before the verdict is read)

- **G1. Gauge direction.** ∂f along the colour-rotation direction E₂₃ − E₃₂ is 0 within 3σ.
- **G2. The scheme part.** The log coefficient dC (the κ-direction of the scheme, ∝ the Yang–Mills energy density,
  i.e. ∝ V₁) must pass the same fit with relative residual ≤ 10⁻³. It is the coupling's own renormalization,
  δW₁ ∝ W₁. This makes the verdict independent of κ.
- **G3. Rank.** M has rank 3.
- **G4. Units.** The existing K7 unit check (slow-sector j = 0 Yang–Mills Hessian = 4 × reduced Hessian) holds at p_MC.

## What each outcome means

- **PASS:** the Morse, offset and Bogomolny toolkit carries over to the potential half of the dressed room, which is a
  route into H2b.
- **FAIL:** the Chern–Simons organization stops at the undressed model.

Neither outcome settles the physical ordering, because the kinetic O(g²) term is not part of this check.

## Amendment A1 (same day, after a pipeline smoke test at jmax = 60, before the registered run)

A smoke test at jmax = 60 exercised the code only. Its derivatives were of order 10⁴ instead of order 1, because the
heat-trace window needs the high-j tail. Gate G2 failed there, so its verdict was not read. It also showed a hole in
the rule above: with uncertainties that large, "‖r‖ ≤ 3‖σ‖" would pass any data. I therefore add one condition, fixed
before the jmax = 200 run:

- **Validity:** the verdict is read only if ‖σ‖ ≤ 0.1‖D‖. Otherwise the result is INCONCLUSIVE, whatever the residual.

Everything else is unchanged. The registered run uses jmax = 200, as in the converged background run of
`research/m3-zero-point-20261127`.

## Result of the registered run (jmax = 200) and Amendment A2

**Registered result: INCONCLUSIVE.** Amendment A1 failed (‖σ‖ = 4892 against ‖D‖ = 24316, so 20%), and gate G2 failed
(relative residual 0.44). The verdict was not read. Receipt: `research/dressing-check-20261129/receipt.json`, kept.

The two gradient data were clean: ∂_{e₁}f = −1.36903 ± 0.001 and ∂_{e₂}f = −3.51532 ± 0.008. G1 passed (the gauge
gradient was 2.5×10⁻⁷), as did G3 and G4.

**Diagnosis.** At the exact flat point F_MC, the gauge slice of the j = 2 sector has 19 modes. At every displaced point
it has 18 (full dimension 27 in both cases). At a flat connection, three gauge directions lose their gauge character
(the larger stabilizer), so the slice is larger by one mode per copy, times multiplicity 3. The fast zero-point energy
is therefore discontinuous at the exact centre. The jump is a constant, E(centre) ≠ lim E(F_MC + σe), the same in
every direction.
- It cancels in the gradients (d₊ − d₋).
- It enters every second difference as −2·jump/h². That accounts for the Hessian entries of order 10⁴ and for the G2
  failure.
The jump is a gauge-fixing artifact at the flat point, not a property of the smooth Born–Oppenheimer potential
near it.

**Amendment A2 (written after seeing the INCONCLUSIVE result and this diagnosis, before any new number).** Second
derivatives use the centre-free stencil

  S(h) = [d₊(2h) − d₊(h) + d₋(2h) − d₋(h)] / (3h²),

with h ∈ {0.05, 0.1} and an added step 0.2, Richardson-combined, (4S(0.05) − S(0.1))/3. The step uncertainty is the
difference from S(0.05). The mixed entry uses the e₊ direction as before. Gradients are unchanged. The data, model,
gates, verdict rule and A1 are unchanged. Both runs are kept.

## Result of run 2 (amendment A2) and what the check can and cannot decide

**Registered result: INCONCLUSIVE.** Receipt: `research/dressing-check-20261129/receipt-run2-inconclusive.json`.

The centre-free stencil removed the artifact, and the seven data are now precise. With h-steps, truncation and window
combined, ‖σ‖ = 0.26 against ‖D‖ = 148.7, so A1 holds.

| datum | value | σ |
|---|---|---|
| ∂_{e₁}f | −1.36903 | 0.0010 |
| ∂_{e₂}f | −3.51532 | 0.0084 |
| ∂²_{e₁e₁}f | 97.441 | 0.034 |
| ∂²_{e₁e₂}f | −43.929 | 0.004 |
| ∂²_{e₂e₂}f | 32.502 | 0.051 |
| ∂²_{n₁n₁}f (charge ±1) | 94.236 | 0.254 |
| ∂²_{n₂n₂}f (charge ±2) | 26.921 | 0.024 |

- **The fit.** The best three-parameter renormalized W (δω₁ = 15.05, δω_⊥ = 5.90, δg = 7.95) leaves a residual of 9.5%
  of ‖D‖. That is far outside the uncertainty (up to 400σ), but inside the registered 2–10% band, so the verdict is
  INCONCLUSIVE.
- **Gate G2 failed** (relative residual 1.9% against 10⁻³), so the verdict could not have been read anyway.

**Why G2 failed: an error in my registration, now understood.** I assumed that the log coefficient dC (the scheme
direction) equals (b₀/8π²)·Vol·(energy density) at every field, and the energy density here is exactly 16·V₁(p),
checked at all 37 points. That holds **on-shell only**. The docstring of `scripts/helike_m3_zero_point.py` (check K5)
says so: off-shell, the slice value "is reported, not assumed".

The data confirm it. At p_MC, ∇V₁ = 0, yet the measured dC gradient is +0.29 along e₁ and −0.33 along e₂, stable across
the steps 0.05, 0.1 and 0.2. Along the gauge direction it is 0. So G2's known answer was wrong, not the computation.

**What this means for the question.** The gradient and Hessian of the one-loop *potential* at a classical solution are
not invariant under a change of gauge fixing. The change of the one-loop term is proportional to the classical
equation of motion, and its first and second derivatives at the well carry terms of the form Hess V₀ · X (a field
redefinition), which do not vanish. The log coefficient's failure to follow the energy density off-shell shows the
same dependence directly, in a quantity whose covariant value is known. So (H-W), stated for the potential alone,
tests an object that depends on the gauge slice, and no registered rule could make its verdict physical.

The gauge-invariant version of the question concerns the O(g²) shifts of the physical normal-mode frequencies, and
those need the kinetic O(g²) dressing as well. That is H2b. The check proposed in the synthesis note therefore cannot
be separated from H2b, and it is not the cheap decider it looked like.

What stands from these two runs:
- the clean data above, with the gauge gate G1 passing;
- the units gate G4 passing;
- the slice-dimension artifact at a flat point, with its fix;
- the measured off-shell deviation of the log coefficient from the energy density.
