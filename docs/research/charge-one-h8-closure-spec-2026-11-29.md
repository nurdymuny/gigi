# Step 4: charge one and the registered H8 closure

Freeze before running charge one. Base `755a06a1`. Same undressed
colour-singlet reduced SU(2) Hamiltonian, t = 3, s = 1. Same original
pinned T8 receipt, exact ceilings and five couplings. Register both
signs of charge one; do not change the model, output precision or
acceptance thresholds.

## Charge-one prediction

Use the existing [odd axial parity proof](charge-three-geometric-floor-proof-2026-11-29.md)
unchanged. At m = +/-1 it gives

    E_(0,m) >= (5/2) sqrt(3) + sqrt(10/3).

Enclose the sum of the two radicals exactly as at charge three and
require a strictly positive margin at each unchanged ceiling.
Before enabling the odd term, run the old split with ordinary axial
cost 3 sqrt(3)/2 against the real T8 input and require it to refuse.
Check both signed evaluations, independent exact radicands, and a
known-answer harmonic singlet q1 dot (q2 + i q3) and its conjugate.
Direct Gaussian moments verify the axial excitation and the
transverse derivative pairings; rerun the half-turn and the two
origin-splitting controls.

## H8 assembly gate

After the charge-one test passes, require a fresh exact replay of
all six charge-magnitude receipts (both signs) and all five rows
per receipt against the pinned T8 input. Archived outputs must match
the fresh output bytes modulo checkout line endings. A missing or
edited receipt, a sign not covered, or a missing or duplicate row
must not be accepted.

Use the published, monotone two-branch T7 bound for the remaining
infinite tail. Its minimum on |m| >= 7 is F7 = 274/(30 sqrt(3)).
Verify continuity at the branch junction and a strict comparison
against every T8 ceiling. The verifier must refuse if the tail
ties a ceiling. The closure receipt records the analytic premise
of a simple neutral ground state from the original model's
positivity improvement and symmetry; it does not simulate that
premise. The proof must combine the finite floors and uniform tail
to bound the infimum over *all* nonzero charges.

If the gates pass, record separately: Step 4 and H8 are closed at
the five registered couplings in this reduced model. Do not update
the posted PDF or claims about between-coupling behaviour, carrier
localization, the sourced switch, physical dressing, or H8 in the
full theory. No finite-coupling Ritz cutoff, eigensolve or grid.
Commit and push only after all gates pass.
