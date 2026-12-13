# Uniqueness of the even-pair gap minimum at e = 0.005

Frozen 13 December 2026. Commit this specification and the folder
attributes alone before writing code, tests, or scoring eigenvalue
derivatives. Prior certificates establish existence and bracket all
global minimizers; neither their value bounds nor the leading-order
curvature establish uniqueness.

## Frozen domain and inputs

Use precisely the exact rational location bracket I of width 1e-7 from
the prior minimum receipt, including its two ends. It is centered at
the same recentered x as the wider slab, with radius 5e-8. Keep
e = 1/200, t = 3, y = 3/2, reduced sector j = 4, and the same
gauge-orthogonal compression. The gap g is the upper minus the lower
of the lowest two eigenvalues of the joint even-charge, even-half-turn
block: the wider certificate labels them lambda_3 and lambda_1.
The relative spectral variable is mu = lambda - lambda_H(x); the
common shift cancels in the gap and its derivatives.

Verify the following byte identities before assembly (paths under research/):

| File | SHA-256 |
| --- | --- |
| by-enough-even-gap-minimum-20261213/receipt.json | 3ed3fc4f7a86333bcbe8ce230acebda9f8ec6a5085d312880bd539bdf29b3de3 |
| by-enough-even-gap-minimum-20261213/controls.json | c7db2ccceb98e48e3f2ed0b6bc38bc0ebed299a8a69fe85c94782cf55fb6a3c5 |
| by-enough-even-gap-minimum-20261213/run_minimum.py | a9bf26ccc40dbb15cda601d6e37d236e97c1e9e1c01cb74ac313700688aa4a52 |
| by-enough-detuning-symmetry-20261213/receipt.json | 48154768e655fd0a5058cc92dd85cf2a5c955337a611798652bda82ff95da0dc |
| by-enough-detuning-slab-20261213/detuning_slab.py | 0cd01a4dc9577b5f4d042d0527092a3720e6a616d9173ef6579e8ff8c38971e1 |
| by-enough-finite-gaps-20261213/finite_gaps.py | ab84a79ea089e4236afa8e493fe82059bccd8ee71391a8e4814838581c313e49 |
| by-enough-finite-gaps-20261213/run_finite_gaps.py | 9808d55dd31815f66d8694f065a4242c5bdb833bb182df8cb11e149f39bcc4bb |
| by-enough-transverse-certificate-20261212/model.py | 64b722f83ead7c378096d70fe8e190d9cedb234ce1edf58264194c7f9cda4372 |
| by-enough-transverse-certificate-20261212/coupling.py | df3ee00771e5dffb92ee7aca6191e1d355acf78f3bbca73495c55b6a46e60765 |
| by-enough-transverse-certificate-20261212/run_certificate.py | db5f1d1909d6a2ba9eba95bec81fa944e2070f1190b55f11cb8c7e0be6a20da8 |
| by-enough-transverse-certificate-20261212/crossing_check.py | 49d145215c1dc2140c0ac8b61d4a58ee7ac9e1596d6d6ce119c6061de5489e33 |

Verify inherited CERTIFIED status, identical inputs, the strict
inclusion of all global slab minimizers in I, and the wider
certificate's parity, rank, order, norm remainder, and padding.
Use 160-bit outward FLINT arithmetic and verified linear solves.

## Branch enclosures and the full derivative

Reassemble the exact pencil, verify its two reducing symmetries, and
reconstruct the same two active chart columns at the exact center
(field-normalized twist and rival, same pivot), and the same remaining
coordinate columns R. Check the center chart equations and field mass.
The nonzero rival pivot and the unit twist coordinate make the full
change of basis Y = [Z,R] invertible. Do not differentiate the chart.

Enclose each eigenvalue on the whole I, and separately at the two
exact endpoints, using the same centered model, charge-two inverse,
and the inherited even Weyl error rho_plus + 1e-15 per level. Compute
the model splitting with the correct same-x formula, then enclose
each eigenvalue. Require disjoint lower and upper branch boxes inside,
respectively, [0.95,1.85] e-6 and [9.30,10.25] e-6. Point boxes must
be within those same caps and retain the same branch labels. No
spectral solve or extra x value is selected by inspecting the output.

On each box use the **full** bordered form
M = Y* (B(x,e)-mu D) Y, with exact coefficientwise x derivatives,
including the x-dependence of the gauge border. Star denotes the
conjugate transpose. Separate the two active coordinates t,r from
R, and write C = M_RR, U = M_R,[t,r]. Verify C invertible. The
r,r entry b of M_active - U* C^-1 U must be > 2.5e-6 for the lower
level and < -2.5e-6 for the upper level, over the respective boxes.
Fix w_t = 1 and solve the remaining equations by these two pivots.
Require the full residual to contain zero and w* D_Y w > 1/2, with
D_Y = Y* D Y. The exact root in each box has this chart because
otherwise its t coordinate would vanish with an invertible deleted
block. The root is simple by the inherited isolation; the chart
gives its differentiability since the scalar Schur derivative in
mu is -w* D_Y w.

Use normalized-chart differentiation along the exact root:

    mu' = (w* B_Y,x w) / (w* D_Y w)
    q = ((B_Y,x - mu' D_Y) w) on all coordinates except t
    mu'' = (w* B_Y,xx w - 2 q* (M_without_t)^-1 q) / (w* D_Y w)

Here B_Y is the full finite bordered B in Y coordinates, not the
second-order model. Evaluate the quadratic solve using the same C
and the scalar Schur pivot b:

    q* (M_without_t)^-1 q = q_R* C^-1 q_R + |q_r - U_r* C^-1 q_R|^2 / b .

Keep both terms, the correct pivot sign, and the mu' D_Y term.
These are interval enclosures for the exact derivatives, not
finite differences or derivatives of the plotted leading-order gap.

## Fixed pass / refuse criteria

1. Commit this spec by itself. Write planted tests and obtain red
   for missing implementation. Plant full derivatives for a symmetric
   pair coupled to a third coordinate (nonzero complement correction),
   and refuse a zero chart pivot, nonpositive mass, unseparated levels,
   nonpositive curvature or a bad endpoint slope. Remove the inverse
   correction in mu'' and the mu' D_Y term separately in memory and
   catch each with its designated test. Restore all tests to green.
2. Lock the preflight pins, controls and source hashes. The block,
   full-rank gauge test (rank three in this block), chart, spectral
   boxes, verified inverses, pivot signs, residual and mass must all
   pass. Use one whole x interval for curvature and just its two exact
   endpoints for slopes. Extra points or subdivision are prohibited.
3. Require the outward enclosure of g'' on all of I to lie strictly
   between 1e6 and 1e8. Require g'(left) strictly between -2 and -0.2,
   and g'(right) strictly between 0.2 and 2. Report all three intervals.
   With these gates, g' is strictly increasing and has exactly one
   zero in the interior. The gap has a unique minimum on I; inherited
   exclusion of the outer tails makes it the unique global minimum
   on the wider slab. No new location refinement or value estimate
   is required. Keep any refusal without retuning.
4. Preserve earlier receipts, manuscript, and deposits. Keep new
   evidence local: no push, sweep, or publishing.
