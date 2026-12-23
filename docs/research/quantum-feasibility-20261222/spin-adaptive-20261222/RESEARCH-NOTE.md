# Which quantum measurements are enough? A prospective spin-resolved check

December 22, 2026 | Research note for review

## The question

If an early trial state establishes that one energy is attainable, how much
of the remaining calculation can I prove is unnecessary? I revisited the
small isotropic exchange problem from the feasibility study, this time
registering the order of the calculation before opening a new panel.

There is a difference between excluding a state, excluding a whole symmetry
sector, and saving a measurement. I wanted to count the third, with the
first two mathematically justified, without quietly assuming that a better
trial energy or a finer partition comes for free.

The addendum was pushed at 0cabdb02. Its 15-file manifest and original
verifier passed. An independent reconstruction from integer swap matrices
and characteristic polynomials checked 108 magnetization and 108 spin
moment sequences, 192 frozen decisions and all 144 archived adaptive
Rayleigh bounds. The archived 15 rival exclusions at prefix six and the
588 excluded weight-zero states were reproduced. Those are development
results, not held-out evidence.

The prospective registration is 14f99e5f (remote verified); the runner is
177d6148. Both predate the first draw. The immutable labeled panel contains
32 six/eight-site problems and four ten-site diagnostics from a different
fixed seed, with no replacement or tuning. The original benchmark and Helike
replay gates and the signed-lift, equality, singular Hankel and missed-mode
controls passed. All calculations are local noiseless statevector simulation
and exact arithmetic, with no QPU or cloud use.

## Results at the registered tolerance

Primary panel: absolute error no more than 0.05 in the Pauli exchange units.
Jobs count nontrivial sectors actually requested by each logical policy;
the fully polarized one-dimensional spin sector has an exact trial energy
and needs no evolution in any spin arm.

| Policy | Jobs | Evolved columns | Matrix proxy | Correct / 32 |
|---|---:|---:|---:|---:|
| Parity all | 64 | 576 | 12,800 | 31 |
| Parity adaptive | 47 | 423 | 9,400 | 31 |
| Spin all | 112 | 1,008 | 22,400 | 31 |
| Spin static | 78 | 702 | 15,600 | 31 |
| Spin adaptive, power only | 81 | 707 | 15,648 | 31 |
| Spin adaptive, full | 52 | 350 | 7,320 | 31 |

Both registered primary resource gates passed. Parity adaptation saves
17/64 jobs (26.5625%). Full spin adaptation saves 15,080/22,400 matrix
proxy units (67.3214%), 60/112 nontrivial jobs (53.5714%) and 658/1008
evolved columns (65.2778%) against the matched unfiltered spin policy.
No case correct in either matched unfiltered baseline becomes incorrect.
All 257 primary policy exclusions passed the independent strict spectral
test. The fixed comparison is against identical seeds and prefix
construction; spin vs parity uses different seeds, not a controlled
seed-independent comparison. The two unscreened families miss different
cases: fresh-n8-03 (parity, error 0.517202) and fresh-n8-10 (spin, error
0.348282), so 31/32 must not be read as identical correct-case sets.

The full spin policy excludes 110 of 144 spin sectors, accounting for
921 of 1,440 weight-zero dimensions. These are not 110 saved jobs: some
sectors were partly evaluated, and 32 were already one-dimensional.
Of the 52 nontrivial jobs started, 18 stop at a prefix below ten
(8 at two, 8 at four, 1 at six and 1 at eight). The other 34 reach ten.
Its matrix proxy is also 53.08% below the static spin screen and
53.22% below the adaptive power-only screen. The final exclusion records
use the individual spin sequence first in all 110 cases (78 atom removal,
32 power); the nested test is present but supplies no additional credited
final exclusion in this panel under the fixed order. The policy difference
is not a new general moment bound.

## Mathematics

For even n, let H be the sum of weighted Pauli exchange interactions and put
M=3 sum |J_ij|, A=M I-H. Every local bond has eigenvalues 1 and -3,
so ||H||<=M and A is positive semidefinite. If U is the exact energy
expectation of any admissible nonzero trial, the ground energy is at most U.
To exclude a block, it is sufficient to prove its largest A-eigenvalue
strictly below T=M-U. Equality is deliberately not an exclusion.

Rotational invariance decomposes the weight-m subspace into one copy of
each spin-S multiplet for S>=m (plus its multiplicity). For m>=0 write
t_m(k)=tr A_m^k. Then the spin multiplet-counting moments are

    mu_S(k)=t_S(k)-t_(S+1)(k).

In particular the difference at k=0 counts the eigenvalues with
multiplicity in that weight-zero spin sector. This is a full-block trace,
not a moment measured from a single chosen vector. The global bit flip
has eigenvalue (-1)^(n/2+S) on spin S at weight zero; summing those
sequences gives the two parity blocks. GIGI's exact signed-lift walk
adapter supplies the t_m through order 12. Product and quotient identities
of the exact integer characteristic polynomials yield an independent
moment check by Newton identities.

The spin projector is constructed from C=R^T R on weight zero, where R
raises one spin. Here C=J^2, whose eigenvalues are S(S+1). Multiplying the
integer factors C-j(j+1)I over j!=S gives a nonzero scalar multiple of
the orthogonal projector onto spin S. The same operator can project a
computed dyadic rational trial onto the exact spin sector. Dividing by
that scalar is unnecessary in a Rayleigh quotient. Singlet pairs and
symmetric Dicke states provide the other two spin-adapted trial families.
Their choice by exact initial energy is frozen, not tuned to ground
overlap. This is standard spin algebra, inspired by geometry-aware
state preparation, not a new Helike field calculation.

For PSD A the power-sum test tr A^k<T^k excludes the sector. The stronger
test uses the Hankel matrix Q_ij=mu(i+j) and z=(1,y,...,y^s).
At every eigenvalue y, Q-z z^T is PSD since at least one unit-weight
atom occurs there. When Q is PD this implies z^T Q^-1 z<=1. Therefore
if z^T Q^-1 z-1 is strictly positive throughout [T,infinity), no
eigenvalue lies there. This study uses the full real-root test, by exact
Sturm counting, as in the original registration and the comparator to
[Which Walks Are Enough?](https://doi.org/10.5281/zenodo.25430518).
Singular moment matrices refuse atom removal, and no test claims a
sector is good simply because it failed to exclude it.

At each registered Krylov prefix I compute the Ritz vector with the
actual overlap and energy matrices (not their forced Toeplitz versions).
Treat the real and imaginary binary64 entries as exact dyadic numbers,
project their coordinates exactly, then evaluate

    U_next = min(U_previous, (a^T H a+b^T H b)/(a^T a+b^T b)).

No trust in the numerical generalized eigenvalue is necessary for this
upper bound. The exact vector and nonzero norm are what make it valid.
Once excluded, a sector never needs reconsidering: subsequent U is
nonincreasing, so the requirement that every sector energy exceed U
becomes weaker. The policy asks for more columns only while a sector
remains active. Independently, the shifted monic characteristic polynomial
P(T+x) has all positive coefficients exactly when its real roots are
strictly below T before shifting. This verifies the actual sector
exclusions, not just a floating-point spectrum.

## One teaching example

The six-site case fresh-n6-14 started at U=-15, the exact fully polarized
energy. No spin sector was excluded by the static test. After the first
two columns in S=2, the exact upper bound (rounded here) was -15.540566;
the order-two power test could now exclude S=3. After the S=1 two-column
update, U=-16.336575; the order-four atom-removal test excluded S=0.
After the S=1 four-column update U=-18.172233, the same order excluded
S=2. That left S=1 alone to finish through ten.

The requested nontrivial prefixes are S=0:2, S=1:10, S=2:4.
Their matrix proxy is 2(2^2+10^2+4^2)=240 rather than 600 for three
ten-column jobs. The final upper estimate -18.200877802 is within
0.000005147 of the separate numerical floor -18.200882948.
All exclusions are exact at the archived rational bounds, not at the
rounded decimals above. This example illustrates the transfer from
attainable energy to a proof of which calculations can stop.

## Scale diagnostics and the cost that has not gone away

The four preregistered ten-site cases are separate from the primary gate.

| Policy | Jobs | Evolved columns | Matrix proxy | Correct / 4 |
|---|---:|---:|---:|---:|
| Parity all | 8 | 72 | 1,600 | 1 |
| Parity adaptive | 7 | 63 | 1,400 | 1 |
| Spin all | 20 | 180 | 4,000 | 1 |
| Spin static | 13 | 117 | 2,600 | 1 |
| Spin adaptive, power only | 16 | 144 | 3,200 | 1 |
| Spin adaptive, full | 11 | 67 | 1,304 | 1 |

Here the spin work proxy still drops 67.4%, with 40 exact exclusion
checks across policies, but parity saves only 12.5% of jobs and neither
unfiltered nor adaptive solver estimates three of the four floors to
the tolerance. Maximum spin error is 1.078579; maximum parity error is
1.236542. Certification of the wrong sector does not certify the energy
accuracy in a surviving sector. Better overlap, or a larger Krylov
space and a rigorously sound error bound, would be a distinct problem.

For the primary panel the 6,560 native walks took about 2.08 s in total;
the shared, cached exact screen took 1.67 s and the shared trajectory
calculation 3.20 s, including 0.72 s exact Rayleigh reconstruction.
The independent dense and sparse ground solvers took about 0.005 s and
0.020 s respectively. The four larger cases used 5,104 native walks,
6.76 s native time and 147.36 s independent exact verification (not part
of the proposed screening algorithm). These are single-machine
observations and shared-cache timings, not separate per-arm timings or
speed benchmarks. Classical diagonalization wins overwhelmingly at
these dimensions. The exact seed construction took 0.079 s for spin
and 0.011 s for parity on the primary cases, with preparation supports
and matching counts recorded; none of that measures the cost of
preparing the corresponding states on quantum hardware.

The proxy counts 2r^2 real entries per requested final prefix, and counts
evolution through r-1 separately. Reusing prefix matrix entries is assumed.
No shot counts, fault-tolerant gates, preparation circuit costs or hardware
confidence intervals have been established. Exact trace enumeration
still grows with the dimension of the classical Hilbert space. A useful
next prerequisite would be a non-enumerative, certified method to obtain
the necessary moments together with a hardware-realistic preparation
and uncertainty budget. At present the work is a finite prospective
success for allocation and exact exclusion, not a demonstration of
quantum advantage or a complete NSF application.

## Evidence

See REGISTRATION.md, panel.json, controls.json, results.json, the 36
fresh-case JSON files (including all raw vector hexadecimal entries,
exact upper bounds, moment sequences, policy histories and validation),
run.py, verify.py and verification.json. SHA256SUMS pins the review
packet. The independent verifier reconstructs trial vectors from
their metadata, computes C by the all-pair swap identity rather than
the raising matrix, checks exact projected Rayleigh quotients and
replays the registered screen and policy budgets. It also reconstructs
all exact characteristic polynomials and checks the combined counts.
The completed replay checked all 36 cases, 408 exact moment sequences,
1,020 exact prefix bounds, 297 policy exclusion records, and 4,864
policy screen requests (2,148 distinct replayed tests). Every check
passed. The largest independent span residual was 6.92e-12, and the
largest exact-versus-recorded numerical Rayleigh discrepancy was
3.56e-14. These two diagnostics are numerical; the quotient equality
and spectral exclusion tests are exact. Python 3.12.10, NumPy 2.4.0,
SciPy 1.16.3 and SymPy 1.14.0 with FLINT ground types were used.
The replay is validation of the frozen study, not a new draw or a
second research experiment. No additional research runs are proposed
until the author has reviewed the results.
