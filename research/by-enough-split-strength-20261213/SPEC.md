# Split-strength interval: both adjacent gaps in sector four

Frozen 13 December 2026, before new tests, proof code or scoring. Start
from `091922d3a83ff69690862ddd91f826c5bcaed913`, the published source of
*When the Symmetry Yields* v1. The Proposition 5 fixed-split control is
unchanged; do not edit published code, receipts, paper or deposit.

## Domain (one rectangle)

- Keep reduced sector j=4, t=3, y=3/2, and background
  (x tau_0, (3/2+e) tau_1, (3/2-e) tau_2).
- Use the closed, exact split interval E=[199/40000,201/40000]
  = [0.004975,0.005025] (0.5% either side of 1/200).
- Keep the *entire* published Proposition 5 detuning slab X, with exact
  center x_d=-42661407476252687736763109557/121343002730340000000000000000
  and half-width 1/1000000. Do not recenter x_d as e changes.
- Use the moving physical compression to ker G(x,e)*, never the
  unit-penalty operator or the slice at e=1/200. Use the same four
  charge-parity/half-turn blocks, relative spectral box
  mu in [-3/100000,1/25000], and the unsplit twist reference.

## Method and gates

Verify the published fixed-split verifier, control and receipt bytes
against the source commit and preserve them; check Proposition 5's
recorded domain, parities and finite-gap gates as the control. Reuse its
verified arithmetic and Schur reduction without modification. Use a
single outward-rounded E ball in the full bordered pencil, the gauge
Gram check, both couplings, the model and both remainder terms. Check
both endpoints of E and its square exactly against their ball endpoints.
No sampled spectral comparisons, subdivision, recentering fit, or sweep.
Use 160-bit FLINT balls.

Prove the same exact Hermiticity, mass, block symmetries, complete basis,
and same-point model twist cancellation. Check all four complementary
inertias and prove gauge rank 15 on the whole rectangle (with the actual
G(x,e)); the sum of complement negative counts must be 15. Verify both
baseline bath inverses and both finite Schur remainder norms <1e-7.
Keep |r-t|<1.2e-5, |t-o|<5e-9, and 4e-6 < |k| < 4.4e-6 for the
model quantities as in Proposition 5. The twist cancellation does not
set either finite remainder to zero.

With the same 1e-15 Weyl padding, require that the cluster hull stay
strictly within the spectral box, and both adjacent enclosures have
lower endpoints >1e-6 and upper endpoints <1.4e-5. Use same-point
monotone gap formulas for each adjacent gap, not subtraction of two
unrelated level ranges. Success certifies the lowest physical three
levels are simple and ordered (+,-,+), with both gaps enclosed uniformly
on X times E. It does not locate a minimum or establish a gap outside X
times E.

## Ordered controls and scoring

1. Commit this registration before adding tests or code. Plant tests
   that fail on a missing interval implementation, then implement.
2. Reproduce the inherited Proposition 5 control results (not a new
   actual-model fixed-e run). Test exact interval and square endpoint
   coverage, rejection of a non-positive/reversed interval, preservation
   of the fixed x domain, and a planted Hermitian bordered pencil with
   nonzero moving gauge entry and nonzero quadratic field term. Test
   the linear full-pencil Euler coefficient at both interval endpoints
   and the quadratic field entry at both endpoints.
3. Remove each of the following in memory and require the designated
   planted test to fail by assertion: full split interval (substitute
   its midpoint), linear e response in the full bordered pencil, and
   interval propagation into e squared (use the square of the
   midpoint). Restore; all tests must pass. Save source hashes, control
   outputs, mutation verdicts and exact artifact pins before scoring.
4. Run the actual-model certificate once, stopping on the first failed
   gate and preserving any refusal. Record exact and outward-decimal
   intervals, conditioning, parity and counts. No gate or domain changes
   after scoring, no paper updates, and no publishing.
