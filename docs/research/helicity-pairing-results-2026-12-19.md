# Where the edge meets the face: results

Bee Rosa Davis, Davis Geometric. December 19, 2026.

**PROVED** (integrated Abelian gauge invariance on periodic cubic cochains);
**CERTIFIED** (integer counterexample and finite incidence identities);
**COMPUTED** (native replay and smooth comparison).

I went back to the helicity calculation in GIGI from July. The question was
not whether the old numbers could be made more accurate by buying a larger
grid. It was whether the number was reading the geometry I thought it was
reading.

The old calculation pairs an edge with a face at the edge's tail. I changed
only which face it reads: the complementary face at the edge's head. The
face circulations themselves have not changed. The old pairing fails an
exact gauge test. The head pairing passes it for every real cochain, not
just for the fields I computed.

There is a second lesson here. On the coarsest grid of my new smooth test,
the corrected reading is zero even though the continuum helicity is
nonzero. Preserving the symmetry and measuring the size accurately are two
different obligations.

## 1. What was fixed before computing

The [registration](helicity-pairing-registration-2026-12-19.md) was pushed
to GitHub as `4ac7035108c7bb9d222bb2f2a043bb502f09f3b0`.
The runners were frozen and pushed separately as
`e688ad1e4193a0f9c21fa29573de39337cfe5b77`, before execution.
The original source is `ff87d8e484c922050f43a896e669f83d010c9db4`;
the Git blob ID of `src/helicity.rs` is
`0f0bb32a01c0190d4b7a822e84b39808901e7daa`. Neither that file nor
the historical integration tests was edited.

The run order was the unchanged Rust integration tests (including the
normally ignored L=48 case), the independent Python reproduction and
registered comparisons, the Rust GQL replay with the prototype and the
independent comparison of the two records. All numerical work ran locally
on CPU, with no cloud spending, downloads or PDE runs. All four registered
gates passed. No threshold or field was changed.

## 2. The exact result

Write D_i for the forward difference on the periodic cubic grid, and
A_i(s) for the real oriented edge cochain from s to s+e_i. Its curl
cochain Omega has complementary face components

```
Omega_x = D_y A_z - D_z A_y
Omega_y = D_z A_x - D_x A_z
Omega_z = D_x A_y - D_y A_x.
```

I compare three pairings, holding the face data fixed:

```
H_0(A) = sum_(s,i) A_i(s) Omega_i(s)
H_+(A) = sum_(s,i) A_i(s) Omega_i(s+e_i)
H_-(A) = sum_(s,i) A_i(s) Omega_i(s-e_i).
```

The third is a deliberately wrong-shift control, not a proposed fix.

**Proposition (proved).** H_+(A + G phi) = H_+(A) for every real edge
cochain A and vertex cochain phi, where (G phi)_i = D_i phi.

The differences commute, so curl(G phi) = 0 and the curl cochain is
unchanged. By a shift of the periodic summation index,

```
H_+(A + G phi) - H_+(A)
  = sum_(s,i) (phi(s+e_i)-phi(s)) Omega_i(s+e_i)
  = -sum_s phi(s) sum_i D_i Omega_i(s)
  = 0.
```

The last equality is the forward divergence of the forward curl: the six
mixed differences cancel in pairs. The shift in H_+ is what puts that
divergence into the adjoint identity. In H_0 the adjoint instead produces
the backward divergence of the forward curl. That expression need not vanish.

This is a statement about the integrated scalar, not each term of its
local density. It uses real Abelian cochains and periodic closure.
Shifted discrete pairings and forward/backward compatibility have
precedents in lattice Chern-Simons theory (see the reference in the
registration). The contribution here is the audit and exact repair of
this particular GIGI reading.

## 3. R0: the old measurements still work

The original GIGI integration suite passed 12/12 non-ignored tests,
and the separately invoked L=48 test passed as well: 13/13 in all.
The independent reproduction and native GQL test agreed with the targets:

| ABC mesh L | discrete target, rounded | original and shifted, rounded |
| ---: | ---: | ---: |
| 16 | 725.171345 | 725.171345 |
| 24 | 735.679177 | 735.679177 |
| 32 | 739.378291 | 739.378291 |
| 48 | 742.027324 | 742.027324 |

The right- and left-handed controls give +157.913670 and -157.913670;
the unlinked and zero fields give zero. The same numbers are obtained
with the backward shift. These are not new accuracy improvements.
On these historical fields each corresponding complementary curl
component is independent of the direction in which I shift it.
The historical scalar benchmarks cannot distinguish the three placements.

## 4. R1 and R2: the counterexample and the certificate

On the 3 x 3 x 3 grid, set A_z(0,0,0)=1 and all other edges to zero.
Set phi(1,0,0)=1 and all other vertices to zero.

There are just four nonzero oriented face circulations: Omega_x(0)=-1,
Omega_x(-e_y)=1, Omega_y(0)=1 and Omega_y(-e_x)=-1, with periodic
indices. These four values are unchanged exactly by the gauge addition.
The original pairing has a single new nonzero contribution, from the
positive x-edge at the origin. This contribution is -1.

| Read | Before | After adding G phi |
| --- | ---: | ---: |
| H_0 (original) | 0 | -1 |
| H_+ (head) | 0 | 0 |
| H_- (backward control) | 0 | 1 |

The actual GIGI original read returns -1, not a small nonzero rounding
error. The independent integer arithmetic and the local Rust prototype
reproduce all six entries exactly.

I also assembled the incidence matrices G and C independently, by
vertex heads and tails and the four-edge boundary of every face.
Let P place the face array in the edge rows using the indicated
shift. Counts of nonzero matrix entries are:

| L | CG | G^T P_0 C | G^T P_+ C | G^T P_- C |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 0 | 486 | 0 | 486 |
| 4 | 0 | 1152 | 0 | 1536 |
| 5 | 0 | 2250 | 0 | 3000 |

Zero here means every integer entry is zero. This is a finite
all-cochain certificate for each grid. The proposition establishes
the same identity for the periodic grids without a size cutoff.

The two dense integer controls from the registration also agreed
exactly between the independently assembled matrices and the direct
stencil, including every face coefficient. Reading the same arrays:

| Grid | H_0 before / after | H_+ before / after | H_- before / after |
| ---: | ---: | ---: | ---: |
| 4 | 107 / 523 | -267 / -267 | 305 / -267 |
| 5 | 147 / 247 | -244 / -244 | 938 / 1972 |

All six integer input cases (three before/after pairs) agreed exactly
with the cross-language comparison.

## 5. R3: how much helicity did I read?

I used the fixed oblique wave in the registration on the torus of
side length 2*pi:

```
k=(1,2,3), a=(2,-1,0), b=k cross a=(3,6,-5)
u(x)=a cos(k dot x) + b sin(k dot x).
```

Its curl is -b sin(k dot x)-14a cos(k dot x). Since a dot b=0,
|a|^2=5 and |b|^2=70, u dot curl u=-70 at every point. The
integrated continuum value is -70(2*pi)^3, about -17363.514941.
I evaluated the analytic edge-integral formulas in binary64 and
added the gradient of phi(x)=sin(k dot x) by its endpoint
differences. Errors below are for the unmodified field.

| L | H_0 relative error | H_+ relative error | H_- relative error |
| ---: | ---: | ---: | ---: |
| 12 | 56.1357% | 100.0000% | 86.8908% |
| 24 | 23.9878% | 32.0716% | 39.3531% |
| 48 | 9.9409% | 8.5318% | 17.4366% |

The corrected read meets the registered finite accuracy test: the
errors fall by factors 3.1180 and 3.7591, each exceeding 1.5, and the
final one is below 10%. It is not more accurate on the first two
meshes. The gauge changes in the independent floating calculation were:

| L | H_0 change | H_+ change | maximum face change |
| ---: | ---: | ---: | ---: |
| 12 | +174.002221 | 2.514e-13 | 1.333e-15 |
| 24 | -215.487739 | 0 | 6.662e-16 |
| 48 | -199.932034 | 0 | 3.331e-16 |

The maximum face changes are rounded upward. The registered face
threshold was 1e-12; the scalar threshold was
1e-10 max(1,abs(H_+)). Both Python and the native local prototype
passed the scalar test. Across all registered records the native
GQL original and both local alternatives matched the independent
Python receipt (20/20 rows; exact on integer rows and within the
cross-check tolerance on floating rows).

### Why the coarsest corrected answer is zero

This is an analytical explanation after the registered run, not
another scored prediction or a new field. Set h=2*pi/L, c=a-i b
and delta_i=k_i h. The edge integral of the complex wave has factor

```
f_i = (exp(i delta_i)-1)/(i k_i)
    = h exp(i delta_i/2) sinc(delta_i/2),
```

where sinc(v)=sin(v)/v. Taking forward differences multiplies the
wave by i k_i f_i. Thus the complementary face amplitude is
i f_j f_l (k cross c)_i for each cyclic triple (i,j,l) of coordinate
indices. Reading the complementary face at the head multiplies its
amplitude by exp(i delta_i). The product of this factor with the
conjugate edge factor is f_i, since conj(f_i) exp(i delta_i)=f_i.

On all three registered grids the wave at twice the input frequency
sums to zero. Taking real waves therefore gives

```
H_+(L) = (L^3/2) Re(f_1 f_2 f_3 conj(c) dot i(k cross c))
       = -70(2*pi)^3 prod_i sinc(k_i h/2) cos(3h).
```

Here conj(c) dot i(k cross c)=-140 and the sum of the three frequency
components is 6. At L=12, 3h=pi/2, so the final cosine vanishes
exactly. The zero on that mesh is a geometric phase cancellation,
not something extra arithmetic precision would fix. The expression
tends to the correct continuum value as L increases for this one
wave. I do not infer a uniform convergence rate or accuracy for
arbitrary rough cochains from it.

## 6. Decision

All four registered gates passed. I have a counterexample to the original
integrated Abelian gauge property and an exact algebraic repair.
I also have a reason not to confuse that repair with an accurate
helicity read at every resolution. This recalls the lesson from the
midpoint lift: the measured data and the way I pair them are separate
mathematical choices.

The study says nothing about evolution, helicity conservation by a
time integrator, boundary flux, non-Abelian gauge fields, or
Navier--Stokes regularity. A change of velocity by an arbitrary
gradient is not necessarily admissible in an incompressible flow.
There is no change to the production HELICITY verb or its density output.

The [reproduction instructions](../../research/helicity-pairing-20261219/README.md),
[validation](../../research/helicity-pairing-20261219/VALIDATION.md),
and raw receipts are kept together. The source and recorded SHA-256
hashes make inspection possible without rerunning the engine.
