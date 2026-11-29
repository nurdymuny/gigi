# Step 4: reuse the geometric floor at charge five

Registered before running the charge-five checker. Use the same reduced
colour-singlet SU(2) operator, t = 3, s = 1, and the exact T8 receipt
pinned by the [charge-six spec](charge-six-geometric-floor-spec-2026-11-29.md).
Only the charge changes, from both signs of six to both signs of five.
The five values of g^2 and all five ceiling values stay unchanged.

## Prediction and acceptance

Apply the [two-projection form bound](charge-six-geometric-floor-proof-2026-11-29.md)
without changing the proof or adding a potential term. At m = +/-5 its
square is 75/4 + 25/3 = 325/12. Enclose the square root outward on the
same ten-place decimal lattice and require the lower endpoint to be
strictly greater than every T8 ceiling. The ceiling test takes the actual
signed charge as an input; it must not calculate the charge-six bound
and relabel it.

## Gates

1. The two-projection code already used at charge six must be shared.
   Keep the original charge-six receipt and verify its replay is
   byte-identical. No change to the T8 input or to its digest.
2. Plant an exact charge-five control in the g = 0 oscillator. With
   z = q2 + i q3, the singlet polynomial (q1 dot z)(z dot z)^2 and
   its conjugate must give charges +5 and -5 and excitation
   sqrt(t) + 5/sqrt(t). Direct Gaussian moments on the positive
   state must also give the drift pairing -sigma and the charge pairing +5.
3. Require the charge-five radicand, both sign evaluations, both outward
   endpoints, all five original T8 rationals, and their strict margins.
   Run the new tests red first. Refuse if either projection is removed,
   a ceiling ties, or one sign disagrees. A planted charge-six substitution
   must fail the charge-five contract check even though it clears T8.
4. Replay the existing geometry, vacuum and origin-splitting controls.
   The original Ritz-specific controls at finite coupling are out of scope:
   no oscillator cutoff, matrix diagonalization, new coupling or grid.

Report a form lower bound, not a measured eigenvalue. Scope is charges
five and six only, not closure of all of Step 4 or H8.
