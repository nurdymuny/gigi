# Step 4: charge six from two orthogonal directions

Frozen initial experiment: reduced colour-singlet SU(2), t = 3, s = 1,
both signs of charge six. Base `4b66286d`. Use exactly the five pairs in
[the Step 4 registration](charge-floors-registration-2026-11-29.md)
and the original [T8 receipt](../../research/h8-step3-certified-20261128/receipt.json).
This tests a direct form bound, not a Ritz or Lehmann--Goerisch run.

## Geometric construction

Keep the published operator, measure, form core and completed square. Put
`G = grad W` and `Z = X - Gamma_Y*`, with the published choice of colour
rotation `Y*`. The completed square says `|Z|^2 <= t |G|^2` on every rank
stratum. The two vectors are perpendicular: `Z` differentiates along
symmetries of `W`, whereas `G` is normal to its level sets.

Test whether the kinetic energy can pay for **both** directions at once.
For a normalized charge-m singlet on the form core, take the two vectors
`psi G` and `i psi Z` in the space of square-integrable vector fields.
Their pairings with `grad psi`, using the real part of the inner product,
are respectively `-sigma` by integration by parts and `+/- m` by the
charge identity. They are orthogonal. The proposed bound is what follows
from keeping both squared projections in one Bessel inequality:

    4 P K >= sigma^2 + m^2/t,
    E >= sqrt(sigma^2 + m^2/t),

where `P = int V |psi|^2`, `K = ||grad psi||^2/2`, and
`sigma = Delta W/2`. The proof must go through on the original form core
without division by a pointwise field norm, choice of determinant sheet,
or restriction to a neighborhood of either well. The original sharp
pointwise barrier must not be strengthened at its equality ray.

## Controls and gates

1. **Exact geometry.** Differentiate the original determinant superpotential
   in nine coordinates. Verify the constant Laplacian, the circle and colour
   tangencies, the full completed-square residual, and the nonzero rank-one
   equality fixture. A wrong sign in the compensating colour rotation must
   break the completed square.
2. **Independent normalization.** At zero coupling, differentiate the
   Gaussian times singlet polynomials to check the registered charge 0,
   +/-1 and +/-2 harmonic levels, and the charge +/-6 level. Direct
   Gaussian moments on the charge-six oscillator state must confirm the two
   pairings, their orthogonality and the projection factors. Rerun the
   existing origin splitting controls for the vacuum and the leading
   charge 0 versus +/-2 coefficients. The finite-coupling Ritz controls
   K3/K5 are not claimed: this route uses no cutoff or Ritz data, and the
   K3 perturbative check is not a finite-coupling Ritz check.
3. **Frozen release check.** Compute the lower endpoint outwards using
   exact rational/integer arithmetic and compare it strictly with the five
   exact T8 rational endpoints. Require both charge signs. Missing,
   duplicated, altered or uncertified rows and a changed setting must not
   be accepted. A lower endpoint equal to a neutral ceiling fails.
4. **Mechanism removal.** The gate must go red for the unchanged T7 bound,
   for a missing charge projection, and for a missing superpotential
   projection, without changing any of the five targets. Write the tests
   before the verifier; run all negative controls after the positive case.

Pass only with a written form proof, verified identities, and five strict
comparisons. No new couplings, estimated eigenvalues, matrix grid,
reclassification of other charges, or claims about kinetic dressing.
The expression may be reported as a bound, never as an eigenvalue.
