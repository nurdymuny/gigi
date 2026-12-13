# Sector 4: split the transverse field at the physical floor tie

Frozen 2026-12-12 before implementation, planted tests, or scoring the
anisotropic field. One reduced sector, one perturbation, no parameter sweep.

## Inputs and question

Use the classical SU(2) Yang--Mills Hessian, not the unit-penalty operator
and not a quantum Hamiltonian. Fix `t=3`, `y=3/2`, and `j=4`.
Use the same metric, generator conventions and reduced Peter--Weyl copy as
the earlier physical-slice receipt at commit `bbfd5b927a54cf25d2f4173ec23c38b50bb9535c`
(`research/by-enough-slice-incidence-20261210/slice.json`,
SHA-256 `1da1db485cbcef70c989fbd531a6de3368aed6352fa6a0fd9b2bd0fe2c3ac75f`).
Use the rational midpoint of the first bracket
`(-1001332/2848089, -748955/2130253)` for floating-point calculations,
and retain the exact bracket. Use the direct Hessian/gauge builder from
[By Enough v2](https://doi.org/10.5281/zenodo.25068826), Code/Data archive
SHA-256 `d860f8841cbd275c9ad5e961cdb994ade0362202d35592e28beb7d7a59da2bec`.

Set `M_0=x tau_0, M_1=(y+e) tau_1, M_2=(y-e) tau_2`, in the orthonormal
coframe. Examine the physical operator on `ker G(x,e)^*`. Retain the entire
three-dimensional cluster at the baseline: the two twist modes and the
charge-zero rival. No claim about the full theory or other sectors.

## Method and preregistered prediction

At the baseline let `N` and `J` be orthonormal bases of the physical slice
and its orthogonal complement. Use the smooth chart
`T=-solve(G^* J,G^* N)`,
`W=(N+JT)(I+T^*T)^(-1/2)`.
Compute Taylor coefficients of `W^* H W` through second order in `e`;
store coefficients of powers, not raw derivatives. At fixed metric the
builder gives quadratic `H` and affine `G`, so the input jet is obtained
by polynomial reconstruction from the base and symmetric unit offsets
without any eigensolves at the offsets. Use the same chart for the
linear `x` derivative. For the three-mode eigenspace E and orthogonal
complement R in the baseline slice, form
`F=E^* A1 E`, `S=E^* A_x E`, and
`K=E^* A2 E-(E^* A1 R)(R^*(A0-lambda I)R)^(-1)(R^* A1 E)`.
Include both slice motion and virtual transitions through the other modes.
An independent direct SVD of the moved gauge map supplies the spectrum
for the small-amplitude witnesses.

Prediction: the perturbation has only charges +/-2. One insertion cannot
connect charges -4, 0, +4 (or produce a charge-zero diagonal term).
The whole first-order three-mode matrix should vanish. Two insertions
allow 0 <-> +/-4 but not -4 <-> +4. Test, do not assume, that the allowed
second-order coupling is nonzero. If so, recenter at the equality of the
diagonal terms of `s S+K`, with `x=x0+s e^2`. This separates movement
of the crossing from opening of the local three-mode cluster. Report
both adjacent gaps, not only the outer separation.

## Gates, in order

1. **Planted controls before the real field.** Red on missing implementation.
   Check a moving-slice example with exact first/second coefficients, a
   virtual-transition example with a nonzero Schur term, a protected
   three-mode model with blank first order and known centered gaps, and
   refusal of a nonisolated cluster or unexpected first-order coupling.
   Remove respectively the chart-motion term and the virtual correction:
   each removal must fail its own designated test. Restore and rerun green.
2. **Baseline.** Verify input hashes; dimension 45 ambient, full gauge
   rank 15 (smallest singular value > 0.1), dimension 30 on the slice;
   exactly three modes within 1e-8 of the twist, at the bottom of this
   sector, and distance > 1e-3 to the complement. Resolve them by the
   published charge labels (-4,0,+4). Verify projections of the exact twist
   lines and block separation to 1e-9. At `x0 +/- 1e-4, e=0` reproduce
   the one-sided floor loss under direct SVD and signed counts (0 / 1
   below, with the two twist modes tied within 1e-8).
3. **Jet and first order.** Reproduce H and G at the held-out offsets
   `(dx,de)=(0,1/80),(1/80,0)` to absolute 1e-9. Require the transported
   slice jet to reproduce a direct normalized chart at `de=+/-1e-4`
   to 1e-8 in operator norm; require the full first-order slice operator
   to be nonzero (>1e-3) but forbidden charge entries <=1e-9 and
   `||F||<=1e-9`. Log raw vs transported first order separately.
4. **Second order.** Require that S is diagonal in the charge-labeled
   cluster, twist diagonals agree, and the rival slope differs by >1e-3.
   Require K to respect the predicted second-order mask and equal twist
   diagonals to 1e-8. If `||K_twist,rival||<=1e-6`, report no resolved opening
   at second order and stop; do not substitute another direction or scale.
   Otherwise compute `s0` by the unique equality of diagonal terms and
   require the two predicted adjacent gaps there to equal that coupling
   norm to 1e-8; log full matrices, their virtual and direct parts and the
   relative detuning. Require `|s0|<=100` or refuse the finite witnesses.
5. **Bounded independent witnesses.** Recompute the physical spectrum
   at exactly `(e,x)=(1/100,x0+s0/10000),(1/200,x0+s0/40000),`
   and `(-1/200,x0+s0/40000)`. Require full gauge rank, isolation >1e-3
   and both adjacent gaps positive. Require each gap divided by `e^2`
   to agree to 2% with the prediction and the two signs at the smaller
   amplitude to agree (three eigenvalues, abs 1e-9). Save values and scaled
   errors, not just pass flags. No optimizing the detuning or adding samples.

The gate describes an observational float64 test of an algebraically
motivated local second-order model, not an interval proof of a new global
floor or a claim of no crossings at finite perturbation elsewhere. If the
second-order matrix has nonzero coupling, its structured model excludes
a tie for any finite scaled detuning; the witnesses check the prediction
only at the recentered points above. No engine or paper change, push,
publication, or outreach.
