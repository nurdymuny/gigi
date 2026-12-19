# Where the edge meets the face: registered helicity study

Bee Rosa Davis, Davis Geometric. December 19, 2026.

## Question, pin and budget

Can the original GIGI cubic helicity read preserve the integrated Abelian
cochain gauge symmetry, and does moving the complementary face read to
the head of the edge repair that symmetry while keeping the measured
edge and face data fixed? This is a finite mathematical and implementation
question, motivated by the earlier midpoint-reading work. It is not a
Navier--Stokes regularity, fluid evolution, or quantum gauge-theory claim.

The original source is `src/helicity.rs` at
`ff87d8e484c922050f43a896e669f83d010c9db4`; the historical anchors are
`tests/helicity_basic.rs` and
`theory/halcyon/HELICITY_SHIPPED_2026-07-17.md` at that revision.
Registration must be committed and pushed on `research/helicity-pairing`
before any program, test or scientific comparison is executed. No
production source, verb contract or old receipt is changed. The revised
pairing is a local research prototype. One day maximum from registration;
local CPU only, zero cloud services or spending, no network dependency
downloads, GPU work, PDE evolution, large spectral runs or threshold
retuning. Stop once the gates and evidence are complete or at the cap.

## Two pairings, one set of edge values

Use the periodic grid `(Z/LZ)^3`, oriented positive coordinate edges. Let
`D_i f(s) = f(s+e_i)-f(s)`, `G phi = (D_i phi)`, and

```
Omega_x = D_y A_z - D_z A_y
Omega_y = D_z A_x - D_x A_z
Omega_z = D_x A_y - D_y A_x
H_0(A) = sum_(s,i) A_i(s) Omega_i(s)
H_+(A) = sum_(s,i) A_i(s) Omega_i(s+e_i)
H_-(A) = sum_(s,i) A_i(s) Omega_i(s-e_i)  [wrong-shift control]
```

The original uses `H_0`. No face circulation is changed in `H_+`.
Summation by parts on the periodic grid gives

```
H_+(A+G phi)-H_+(A) = -sum_s phi(s) sum_i D_i Omega_i(s) = 0.
```

The proof uses `curl^+ grad^+ = 0` and `div^+ curl^+ = 0`, because
the translations commute. It predicts exact gauge-shift invariance
for every real cochain in exact arithmetic on this closed grid.
An arbitrary gradient need not be an admissible change of an
incompressible fluid velocity. The statement concerns the real Abelian
cochain functional, not physical equivalence of arbitrary fluid states.
No boundary, compact-group large gauge, or non-Abelian extension is
inferred. This is a variant of familiar discrete cup/shift pairings;
see B. Zhang, *Abelian Chern-Simons gauge theory on the lattice*,
Phys. Rev. D 105 (2022) 014507, doi:10.1103/PhysRevD.105.014507.

## R0: original reproduction before testing the new pairing

Run the existing GIGI `helicity_basic` integration tests at the source
pin via `cargo test --offline --locked --features halcyon --test
helicity_basic -- --nocapture --test-threads=1`. Build/run in a scratch
target directory; no server or deployment. Require the existing N1--N6
tests unchanged. Record actual counts and exit code, including failures.
If the full crate cannot build offline within the budget, explicitly mark
the live-engine gate unresolved and use the unchanged native module in a
small local input adapter if possible, without claiming a full-engine
replay. Historical values, for a field with exact edge integrals:

| field | sizes | exact discrete target |
|---|---|---|
| ABC, A=B=C=1 | 16,24,32,48 | `12*pi^2*L*sin(2*pi/L)` |
| right helical `(0,sin x,cos x)` | 4 | `+16*pi^2` |
| left helical `(0,cos x,sin x)` | 4 | `-16*pi^2` |
| unlinked `(0,cos x,0)` and zero | 4 | `0` |

The original and shifted reads have exactly the same contributions on
these fields (the corresponding face components are independent of their
complementary direction). In the prototype reproduce each value within
`1e-9 * max(1,abs(target))`; require the original native kernel or full
GQL path to satisfy the same tolerance. Compare separately with the
archived decimal values, not an invented continuum target.

## R1: exact planted counterexample and mechanism removal

Use L=3, all edges zero except `A_z(0,0,0)=1`; all vertex values zero
except `phi(1,0,0)=1`. Use integer arithmetic to certify both face
arrays are identical. From the four nonzero original circulations,
predict `H_0(A)=H_+(A)=H_-(A)=0`, and on `A+G phi`, predict respectively
`-1, 0, +1`. These values were derived on paper before registration;
no numerical pilot is used. The two wrong placements must fail the
invariance gate. Both native original reads must match the integer
values exactly; the corrected prototype must do so as well. Report
the nonzero face and gradient coefficients. Test orientation by the
mirror/chirality controls; record that `H_+(-A)=H_+(A)`.

## R2: exact independent finite incidence certificate

For L=3,4,5, assemble integer vertex-to-edge incidence G by its head
and tail and edge-to-oriented-face incidence C by explicit oriented
four-edge boundary lists, independently of the forward-difference
evaluation. Let P_+ map each edge row to the complementary face at
its head. Certify all matrix entries of `C G = 0` and
`G^T P_+ C = 0`. Count nonzero entries of `G^T C` and
`G^T P_- C`; each must be nonzero. This is a finite all-cochain
certificate, not a sample or eigenvalue calculation. The analytic
identity above handles all sizes for which the cochain incidence
conventions hold (the tested sizes are not degenerate).

As a fresh nonsparse control, for L=4 and 5, use periodic coordinate
representatives i,j,k in 0..L-1:

```
A_x = (3*i+5*j*k+2*k*k+1) mod 11 - 5
A_y = (2*j+3*i*k+i*i+4) mod 13 - 6
A_z = (5*k+2*i*j+3*j*j+2) mod 17 - 8
phi = (i*j+2*j*k+3*k*i+i*i+2) mod 13 - 6
```

Compare direct integer forward-shift evaluation to independently
assembled incidence-matrix application and require exact equality
for all three pairings and for all face coefficients, both before
and after adding G phi. The corrected pairing must preserve its
scalar exactly. Original and backward changes on these two inputs
are reported, not a required sign. Compare native original and local
corrected readings to the exact integer result where available.

## R3: fresh smooth comparison (finite accuracy, not a rate)

Use the unit-period coordinates on the torus `[0,2*pi)^3`, with
`k=(1,2,3)`, `a=(2,-1,0)`, `b=k cross a=(3,6,-5)`, and
`u=a cos(k dot x)+b sin(k dot x)`. Then `curl u = -b sin(k dot x) - 14 a cos(k dot x)`
and `u dot curl u = -70`. The continuum integrated helicity is
`-70*(2*pi)^3`. Set `phi(x)=sin(k dot x)`, and use exact analytic
arc integrals of u and its endpoint potential differences on L=12,24,48.
For each L, the input coefficient along edge i with tail phase theta
is `(a_i*(sin(theta+k_i*h)-sin(theta)) +
b_i*(cos(theta)-cos(theta+k_i*h)))/k_i`, with `h=2*pi/L`.
The gauge-shift control adds `sin(theta+k_i*h)-sin(theta)`.

Require all face differences after the shift to be at most `1e-12`
in absolute value in floating arithmetic and each `H_+` scalar shift
to be at most `1e-10 * max(1,abs(H_+(A)))`. Score shifted unmodified
relative absolute error below 10% at L=48, with at least a factor 1.5
drop at each doubled size. Report the original pairing's errors and
gauge changes and the wrong-shift errors without a prediction for their
sign, size or relative performance. All three use identical edge and
face data. The finite refinement score is not a convergence-rate claim.
Do not select a new field or add sizes after seeing R3.

## Decision and receipts

R0 original anchors, R1 planted counterexample, R2 incidence and dense
integer controls, R3 finite smooth checks are scored separately. A failed
gate remains in the record. The exact symmetry theorem does not depend
on floating R3. The study will preserve the original source identity,
scripts, native test transcript, exact arithmetic receipts, numerical
inputs or deterministic recipes, and a manifest of SHA-256 hashes.
Any implementation workaround is disclosed before interpreting its
outputs; do not silently change the registered mathematics. No claims
of improved runtime, universal pointwise helicity-density invariance,
stable dynamics or operational deployment.
