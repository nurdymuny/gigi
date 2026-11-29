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
