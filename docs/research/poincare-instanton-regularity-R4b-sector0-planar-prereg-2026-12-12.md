# REG-4b: sector 0 on the plane (registration, after REG-4 failed)

Bee Rosa Davis · 12 December 2026 · registered after seeing REG-4's failure, before any code for this step

## What failed, and why this is a new step

REG-4 ([registration](poincare-instanton-regularity-R4-sector0-prereg-2026-12-12.md); receipt
`reg4-run1-fail.json`) failed:

- **G1, genuinely.** The cross term (K′ + K²)_{fb} is not zero for general M. Its entries are proportional to
  curvature-type combinations (for example −8(m₂ − m₃m₇ + m₄m₆)), so the identity I registered "identically in M" is
  false, and REG-4 stands as a fail.
- **G3 and G5, in the checker only.** sympy could not decide the sign of −u + √(u² + 8) for u > 0, so the counts were
  left undecided. The values are right; the sign test was too weak.

The argument only ever needs the identity along the instanton, and the instanton lies in the plane M = diag(a, b, b)
(Paper A). So I register a narrower claim, openly after seeing the failure. The same caution applies as for R2′: this
step was designed knowing what failed.

## Gates

- **G1p:** the cross term (K′ + K²)_{fb} vanishes for every M = diag(a, b, b), with K′ = V(B(M)); and
  (K′ + K²)_{ff} = Σ DᵢᵀDᵢ there. Symbolic in a, b, u.
- **G2:** as before. K_bb is the linearized flow (REG-4 already passed this for general M; rerun).
- **G3s:** DB(α) has exactly one eigenvalue with positive real part, and a semisimple zero eigenvalue of
  multiplicity 3 (rank 6). The signs are settled by a rigorous rule: each eigenvalue is a closed-form continuous
  function of u > 0. If sympy finds no positive root of it (or of its real part), its sign is constant and is read at
  u = 1.
- **G4:** the translation mode solves the system on the plane (REG-4 passed; rerun).
- **G5s:** the closed-form spectra of K₀(α, t) and K₀(θ, t), with signs settled by the same rule. The counts must be
  4 positive and 0 zero at α, and 9 negative and 3 zero at θ.
- **C:** floating-point agreement to 1e-12.

## Prediction and pass rule

I predict every gate passes. **REG-4b passes** if all pass. Then, with the argument of REG-4 applied along the planar
instanton, sector 0 has kernel 1 and cokernel 0 for every t > 0.
