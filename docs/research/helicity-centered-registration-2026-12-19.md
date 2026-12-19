# Putting the face around the edge: centered helicity registration

Bee Rosa Davis, Davis Geometric. December 19, 2026.

## Question and limits

The [first study](helicity-pairing-results-2026-12-19.md), pinned at
`3eb9cdb15d1c8f1084f91c88bd9d524736cfb8e8`, proves the head-face
pairing exactly invariant under real Abelian cochain gauge additions on
a closed periodic cubic lattice. But its registered oblique wave gives
zero at L=12 despite nonzero continuum helicity. Does centering the
pairing remove this particular cancellation while preserving the proof?

Same branch, `research/helicity-pairing`. Push this registration before
executing any tests or evaluating new numerical comparisons. One local
day maximum, no cloud spending, GPU, dependency downloads, evolution
or spectral runs. No changes to the production HELICITY verb. No changes
to the preceding receipt or source. Freeze the new runner before running.

## Candidate and exact prediction

Use the same positive oriented edges, forward differences D_i,
vertex gradient G, curl C and complementary face cochain Omega=CA.
Write e_i for the corresponding coordinate shift. For any common
integer translation t, define

```
H_t(A) = sum_(s,i) A_i(s) Omega_i(s+e_i+t).
```

For an arbitrary gradient addition, Omega is unchanged
and periodic summation by parts gives

```
H_t(A+G phi)-H_t(A)
  = -sum_s phi(s) sum_i D_i Omega_i(s+t) = 0.
```

No translation symmetry of the field or
potential is required. The same t must be used for all orientations
in a term. Thus every fixed linear combination of these H_t is gauge
invariant, even if some coefficients are negative.

The previous H_+ is H_t with t=0. On a cubic grid of edge length h,
the edge center is h(s+e_i/2), and the complementary face center
used by H_t is h(s+e_i+t+(e_j+e_l)/2), where (i,j,l) is cyclic.
Their separation is h(t+(1,1,1)/2), regardless of orientation.

Preselect two reflection-symmetric tensor-product stencils:

| Name | one-axis t | one-axis weights | total denominator |
| --- | --- | --- | ---: |
| C8 (positive centered) | -1,0 | 1,1 | 8 |
| C64 (cubic midpoint interpolation) | -2,-1,0,1 | -1,9,9,-1 | 4096 |

In each case sum H_t over the tensor-product support with product
weights divided by the stated denominator. C8 averages the eight
nearest complementary face centers about the edge midpoint. C64 tests
whether the standard signed cubic midpoint interpolation improves
the same measurement. It is not a convex average and can have
different noise behavior. No choice of coefficients is made after
seeing a result. Both stencils have unit weight sum and preserve
the integrated gauge identity exactly. Neither is a claim about
pointwise density invariance or exact continuum helicity for every field.

## Independent wave prediction (derived before computation)

For the preceding oblique wave, or any single transverse wave
`u=a cos(k dot x)+b sin(k dot x)` with `b=k cross a`, the integral
is `H=-|k|^2 |a|^2 (2*pi)^3`. Assume a dot k=0 and that twice the
frequency is not a zero grid frequency. Write theta_i=k_i h/2 and
sinc(v)=sin(v)/v (sinc(0)=1). The previous result gives

```
H_t/H = prod_i sinc(theta_i) * cos(sum_i (1+2t_i) theta_i).
```

The derivation uses exact edge integration and the Fourier factor
`(exp(i k_i h)-1)/(i k_i)`, with its continuous value h at k_i=0.
Averaging the common translations with the fixed separable symmetric
weights removes the overall phase. Consequently

```
H_C8/H  = prod_i sinc(theta_i) cos(theta_i)
        = prod_i sinc(k_i h)
H_C64/H = prod_i sinc(theta_i) (9 cos(theta_i)-cos(3theta_i))/8.
```

The coarsest first wave has theta=(pi/12,pi/6,pi/4). H_+ cancels
exactly. The two centered products are strictly positive; the C64
multiplier exceeds the C8 multiplier for each theta in (0,pi/2),
because the difference is sin(theta)^2 cos(theta)/2. Neither is
forced to reproduce the full magnitude at coarse resolution.

## Gates

**C0 (reproduction).** Verify the five previous archived receipt hashes,
the registered gate summaries and original source identity. Independently
reproduce prior H_0, H_+ on the planted/dense integer cases and the
three oblique-wave grids using the pinned Python recipes; compare
integer values exactly and floating values within 1e-9 max(1,|target|).
Native GIGI source is unchanged. Do not proceed if this gate fails.

**C1 (exact certificate).** For L=3,4,5 assemble G and C from the
actual oriented edge and face boundary lists, independently of the
new separable face-filter stencil. For each centered stencil compute
G^T P C using the unnormalized integer weighted placement matrix P.
Require every entry zero. Retain CG=0 and original-placement nonzero
residual counts. As a mechanism-removal control change just the x
component of C8: replace its t=0 head face with the co-located face
(all other terms unchanged). Require the resulting matrix nonzero
and, on the planted A_z(0)=1, phi(e_x)=1 case, the mutant numerator
changes by exactly -1. Removing a COMMON translation from all
components would not be a valid gauge-breaking control.

Use the identical planted and dense L=4,5 cases from the first
registration, read both original and gauge-added fields. Require
the independently contracted incidence and separable numerator
agree exactly for both centered stencils, every face unchanged,
and numerator unchanged under addition of G phi. Preserve the old
readouts. Record integer numerators and denominators, not rounded
decimals. These finite checks support the general proof, not replace it.

**C2 (fixed old smooth field).** Reuse k=(1,2,3), a=(2,-1,0),
b=(3,6,-5), with exact analytic edge integrals evaluated in binary64
on L=12,24,48. Add phi(x)=sin(k dot x) by its endpoint differences.
Require unchanged face values within absolute 1e-12; each new
scalar change <= 1e-10 max(1,abs(base)); and agreement of the
unmodified centered reads with their independently evaluated Fourier
formula within 1e-9 max(1,abs(H)). Require that they retain the
correct sign at all three sizes, and at L=12 retain at least 45%
(C8) and 65% (C64) of |H|. These are deliberately conservative
analytic targets. Both centered errors must decrease by at least
1.5 per doubling; each must be below 10% at L=48. Report all
original, head and centered errors together. No rate claim.

**C3 (new fixed orientation control).** A single no-head-phase wave
`k=(1,3,-4), a=(3,-1,0), b=(-4,-12,-10)` has `sum k_i=0`,
a dot k=0 and target `-260*(2*pi)^3`. Same exact edge-integral
recipe, meshes and gauge addition as C2. Require the same
face/gauge and Fourier-agreement tolerances and correct signs.
On L=12, H_+ is predicted to be nonzero and closer to H than C8
and C64: the head's cosine factor is 1, while the centered
multipliers are strictly between zero and one. This is a
preselected control against claiming that centering is uniformly
more accurate. Report every error, without a new acceptance cutoff.

**C4 (separate implementation).** Run an independent Rust stencil
probe with the same recipes, through the original GIGI in-memory
GQL read as the baseline. New stencils are development-local only.
Compare the centered integer numerators exactly and all floating
readouts within the C0 cross-language tolerance, except where a
scalar theoretically vanishes, in which case the tolerance is
absolute 1e-9. The independent Fourier check uses the C2/C3
tolerance above. Archive all records, native test transcript,
and the validator output with immutable hashes.

The goal is a centered compatible observable, not an assertion that
helicity is conserved by a numerical time integrator or invariant
under arbitrary physical changes of fluid velocity. Real periodic
Abelian cochains only. Stop after the registered gates; no follow-up
stencil tuning or broader theorem from the finite smooth data.
