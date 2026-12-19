# Putting the face around the edge: results

Bee Rosa Davis, Davis Geometric. December 19, 2026.

**PROVED** (a family of centered, integrated gauge-invariant Abelian
pairings and their single-wave transfer factors); **CERTIFIED** (three
integer incidence audits and a planted mechanism-removal control);
**COMPUTED** (two smooth fields and the native comparison).

In the [previous note](helicity-pairing-results-2026-12-19.md) I proved
that changing which face I read can fix the gauge symmetry without
changing what was measured on the mesh. But I still had a problem.
On a coarse grid a nonzero helicity read as zero. I could explain the
zero exactly, and it was not a failure of arithmetic precision.

Instead of making the edge listen only to the complementary face at
its head, I now let it listen to a symmetric neighborhood of faces
whose centers surround the midpoint. On the same coarse grid, with
the same edge integrals, the simplest average recovers approximately
half of the continuum helicity. A signed cubic interpolation recovers
nearly three quarters. Both keep the gauge identity exactly.

## 1. Registration and run order

The [registration](helicity-centered-registration-2026-12-19.md)
was pushed before the computations as
`435be572c783996f37de94be4cc755c6e146ec41`; the frozen runner
was pushed as `cbc7494b5431ee971dadbf5e56ab356dc476e5ae`.
The prior result is pinned at `3eb9cdb15d1c8f1084f91c88bd9d524736cfb8e8`.
The original GIGI kernel remains at its original source pin ff87d8e4.

C0 first checked all five archived receipt hashes and gate summaries,
then independently replayed the twelve previous before/after integer
and oblique records. All passed. The new exact and floating comparisons
came next. Finally I ran the actual original GIGI in-memory GQL read
alongside a separate Rust implementation of the two local centered
stencils. Nothing was retuned. Local CPU, offline dependencies,
no cloud spending and no time evolution.

## 2. The mathematics of centering

Use the previous notation: G is the forward vertex gradient, C the
forward edge curl, Omega=CA and e_i the positive coordinate direction.
All indices are periodic, and the cochains are real.

For any common integer translation t,

```
H_t(A) = sum_(s,i) A_i(s) Omega_i(s+e_i+t).
```

The old head pairing is t=0. For a gauge addition CA is unchanged
because CG=0. Shifting the summation index gives

```
H_t(A+G phi)-H_t(A)
  = -sum_s phi(s) sum_i D_i Omega_i(s+t)
  = 0.
```

The proof works for every t, every real cochain and every vertex
potential. Therefore any fixed weighted sum of these pairings
preserves integrated Abelian gauge invariance, whether or not its
weights are positive. It matters that each t is common to the
three orientations.

Why is this a centered read? The complementary face center and the
edge midpoint differ by h(t+(1,1,1)/2), independent of the edge
orientation. I choose offsets symmetrically about that midpoint in
each coordinate, then take the tensor-product weights:

| read | one-dimensional offsets t | weights (before normalization) |
| --- | --- | --- |
| C8 | -1, 0 | 1, 1 |
| C64 | -2, -1, 0, 1 | -1, 9, 9, -1 |

Normalize the sums by 8 and 4096 respectively. C8 is a positive
average of the eight nearest face centers. C64 is a signed
midpoint interpolation over a larger neighborhood. Its one-axis
weights divided by 16 reproduce cubic polynomials at the midpoint.
It is not a convex average. Neither stencil changes any measured
edge integral or face circulation.

### Where the old zero went

For one transverse Fourier wave

```
u(x)=a cos(k dot x)+(k cross a) sin(k dot x),  a dot k=0,
h=2*pi/L, theta_i=k_i h/2,
H=-|k|^2 |a|^2 (2*pi)^3,
```

assume that k is a nonzero integer wave vector and the wave at
twice that frequency does not alias to a constant grid wave. The
analytic edge integral factors are

```
f_i = h exp(i theta_i) sinc(theta_i),
sinc(v)=sin(v)/v, sinc(0)=1.
```

As in the preceding note, the real product averaged over grid sites
leaves only its constant Fourier component. The head read introduces
the phase exp(i sum theta_i); translating by t multiplies it by
exp(2i sum t_i theta_i). Thus

```
H_t/H = prod_i sinc(theta_i) cos(sum_i (1+2t_i) theta_i).
```

The symmetric tensor-product weights cancel the net phase and give
two explicit transfer factors:

```
H_C8/H  = prod_i sinc(theta_i) cos(theta_i)
        = prod_i sinc(k_i h)
H_C64/H = prod_i sinc(theta_i) (9 cos(theta_i)-cos(3theta_i))/8.
```

The identity and stencils were recorded before computing. They also
explain the scope of the repair. For a nonzero wave with each
|k_i|<L/2, the factors in each product are strictly positive and
twice the wave frequency cannot alias to a constant. Neither centered
read can lose the helicity of such a single wave merely through
the overall phase cancellation that afflicted H_+.

Moreover, with c=cos(theta) in (0,1], the signed multiplier is
c(3-c^2)/2, which lies between c and 1: its derivative in c is
3(1-c^2)/2, and c(3-c^2)/2-c=c(1-c^2)/2. Thus in this single-wave
family C64 retains at least as much magnitude as C8. Both retain
the sinc loss from reading integrated edge data. The assertion is
not about sums of waves with different helicities, Nyquist modes
or arbitrary rough cochains. Nor does cubic interpolation of face
data imply fourth-order helicity accuracy.

## 3. C1: all-cochain finite certificates

With unnormalized integer placement matrices P, the three independent
incidence checks count nonzero entries as follows:

| L | CG | G^T P_original C | G^T P_C8 C | G^T P_C64 C | G^T P_mutant C |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 0 | 486 | 0 | 0 | 324 |
| 4 | 0 | 1152 | 0 | 0 | 768 |
| 5 | 0 | 2250 | 0 | 0 | 1500 |

The mutant changes only the x component of the t=0 contribution to
C8, substituting the co-located face for the head face. It breaks the
common-translation condition. On the old planted example its numerator
changes by -1 (its normalized value changes by -1/8), precisely as
registered. The original read changes from 0 to -1; both centered
reads remain zero. Removing a common t from all three components
would not have tested the mechanism, since such a sum would still
be invariant.

The dense controls are also exact. Below I record numerator
before / after the gauge addition; the denominators do not change.

| L | Original | Head | C8 (denominator 8) | C64 (denominator 4096) |
| ---: | ---: | ---: | ---: | ---: |
| 3, planted | 0 / -1 | 0 / 0 | 0 / 0 | 0 / 0 |
| 4 | 107 / 523 | -267 / -267 | 1456 / 1456 | 1321140 / 1321140 |
| 5 | 147 / 247 | -244 / -244 | 1220 / 1220 | 1099090 / 1099090 |

The face arrays and independent incidence contractions agreed
exactly. The centered values on the rough dense fields need not
agree with H_+; there is no continuum reference for these two
arbitrary cochain fixtures. The invariant at issue is equality
under gauge addition for each chosen functional.

## 4. C2: the original oblique wave

Use the identical k=(1,2,3), a=(2,-1,0), b=(3,6,-5), the analytic
edge-integral recipe, and the three grid sizes from the first study.
The continuum helicity is about -17363.514941. Relative error on the
unmodified field:

| L | Original | Head | C8 | C64 |
| ---: | ---: | ---: | ---: | ---: |
| 12 | 56.1357% | 100.0000% | 49.7248% | 26.9326% |
| 24 | 23.9878% | 32.0716% | 15.0049% | 4.9229% |
| 48 | 9.9409% | 8.5318% | 3.9347% | 1.0615% |

On L=12 the continuum value is negative. The head read is exactly
zero by the previous phase formula; C8 gives -8729.536070 and C64
gives -12687.075123. They recover 50.2752% and 73.0674% of the
magnitude respectively (registered minimums 45% and 65%).
Their error reductions on the two doublings are 3.3139 and 3.8134
for C8, and 5.4709 and 4.6376 for C64. Each meets both factor-1.5
tests and the final 10% gate. This is a finite comparison.

## 5. C3: the no-head-phase control

The new registered control uses k=(1,3,-4), a=(3,-1,0),
b=(-4,-12,-10), and continuum H=-260(2*pi)^3. Because the sum
of frequency components is zero, the old head pairing has no
overall phase cancellation. Relative errors:

| L | Original | Head | C8 | C64 |
| ---: | ---: | ---: | ---: | ---: |
| 12 | 55.1973% | 26.3920% | 74.8624% | 55.3477% |
| 24 | 2.5371% | 7.2081% | 26.3920% | 10.3704% |
| 48 | 7.0616% | 1.8425% | 7.2081% | 2.0661% |

As predicted, centering is not always an improvement. On L=12 the
head pairing retains 73.6080%, whereas C8 and C64 retain 25.1376%
and 44.6523%. The old head read is more accurate than both centered
reads at all three of these sizes. The uncorrected original happens
to be closest on L=24, but it still changes under gauge addition.

Both centered stencils pass the registered sign, face, scalar
gauge and independent Fourier checks on this wave and the old
oblique wave. In the independent Python reference the maximum
absolute change in a face is below 3.56e-15; the maximum absolute
centered-scalar gauge change is below 7.28e-12. The native direct
tensor calculation also passes the registered relative tolerances;
it is ordinary floating arithmetic, not an exact numerical result.

## 6. C4: independent implementation and decision

The original GIGI GQL read and separate Rust direct tensor
implementation agree with the independent Python read on 18/18
records, six of them exact integer records. The Python implementation
filters successively along the three coordinate axes, whereas Rust
contracts the product stencil directly. The integer incidence audit
uses oriented face boundary paths rather than either filter.

All five gates passed. The answer to the original question is yes
for the precise cancellation mechanism: a centered compatible
pairing preserves the integrated gauge identity and avoids the
overall phase zero for this family of resolved single waves.
The signed stencil recovers substantially more magnitude than
the positive average on the registered oblique input. It does not
recover all of it, and the separate orientation control demonstrates
why I should not promise a better number on every input.

I am keeping all three compatible choices as research readings.
I have not replaced the production verb, inferred a rate or a
noise bound, proved time-discrete helicity conservation, or extended
the statement to non-Abelian or nonperiodic systems. The original
GIGI scalar and local-density contracts are unchanged.

The [source, receipts and validation](../../research/helicity-centered-20261219/README.md)
preserve both successes and the accuracy counter-control.
