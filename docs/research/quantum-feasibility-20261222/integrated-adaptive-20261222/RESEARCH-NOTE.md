# What is left to calculate?

The final integrated finite spin-certification feasibility study

December 22, 2026 | Research note for review

## The decision

I wanted to find out whether exact information about a spin
Hamiltonian can save work before the ground energy is known.
The integrated experiment joins three things: direct cycle
moments, an improving variational upper bound, and strict
symmetry-resolved exclusion. It does not assume that obtaining
the moments, the upper bound or the state preparation is free.

**The registered resource and accuracy gate passes. The two
practical classical-cost gates fail.**

On 24 fresh primary cases, hybrid screening reduced the
projected matrix workload by **64.75%**, with all 24 ground
estimates still within 0.05 of the independent numerical
floor. Every exclusion is subject to independent exact
validation. But on the ten-spin cases, the total hybrid
moment/screen front end took approximately 27.4 times the
direct classical ground-solve time, and the entire local
simulated hybrid workflow took approximately 127.3 times that
time. It would be wrong to describe this as a classical or
quantum advantage.

The previous direct-cycle note, data and verification were
pushed at 29c81054. This protocol and the native worker,
respectively 40dbf2b3 and 7e60ac53, were pushed before
the new panel was drawn. There was one draw, 24 primary and
two twelve-spin diagnostics, no retuning, threshold change,
replacement or paid/cloud/device use.

## Integrated mathematics

The finite Hamiltonian remains

    H = sum_e J_e (2 P_e - I),
    M = 3 sum_e |J_e|,    A = M I - H.

Here P_e is the transposition of two spin sites. The individual Pauli bond has
eigenvalues 1 and -3, so A is positive semidefinite.
An admissible Rayleigh quotient U bounds the lowest H-energy
from above. A whole spin block is impossible as a global
minimizer if its largest A-eigenvalue is strictly below
T=M-U. That inequality cannot eliminate a tie.

### Direct moments, counted without a matrix

For a permutation pi, a fixed bit string is constant
on each of its cycles. If c has length |c|, then choosing
the down spin on that cycle contributes z^|c| to the
fixed-state count. Thus

    F_pi(z)=product_c (1+z^|c|).

Writing p=n/2-S, the trace on the spin-S highest-weight
multiplicity space is [z^p]F_pi-[z^(p-1)]F_pi. This follows
by subtracting the adjacent magnetization traces; every
copy of spin T>=S contributes exactly one weight-S copy.
The previous study uses this character to calculate
orders zero, one and two from an edge scan alone. A
second implementation builds connected edge-support
polynomials for order four. The present worker includes
both unmodified source files and reuses the exact
integer link-pattern half-power method as a per-spin
fallback through order twelve.

### Native order-two certificate

Let d,a,b be the first three unnormalized spin counting
moments. The order-two power test is b<T^2, for T>0.
For atom removal the two-by-two Hankel matrix is

    Q = [[d,a],[a,b]],       Delta=d b-a^2.

For positive determinant its Christoffel polynomial minus
one is

    f(y) = (d y^2-2 a y+b)/Delta -1.

Its minimum is 1/d-1 at y=a/d, strictly negative when
the counting Hankel is PD (there are at least two
distinct atoms and d>=2). Therefore strict positivity on
[T,infinity) is equivalent to

    Delta>0, d T>a, d T^2-2 a T+b>Delta.

Put T=t/q, with q>0. The last two predicates become exact
integer inequalities

    d t > a q,
    d t^2 - 2 a t q + b q^2 > Delta q^2.

Power becomes b q^2<t^2. This specialized test is the
full order-two test, not an approximation. Equality or
singularity cannot force an exclusion. The native worker
does not invert any matrix at order two. For higher
orders it computes the Hankel inverse by exact rational
elimination, builds z^T Q^-1 z-1, and caches the Sturm
sequence as positive-scaled integer polynomials. Exact
threshold evaluation and variation at positive infinity
determine the real-root count. The original power-before-
atom, ascending moment order is preserved. Native
decisions are replayed against the original Python exact
implementation, not just numerical spectra.

The quadratic threshold is the classical Samuelson-type
trace bound of H. Wolkowicz and G. P. H. Styan, *Bounds for
Eigenvalues Using Traces*, Linear Algebra and its Applications
29 (1980), 471–506, Theorem 2.1, equation (2.3)
([author PDF](https://www.math.uwaterloo.ca/~hwolkowi/henry/reports/PAPER31.pdf#page=4),
[DOI](https://doi.org/10.1016/0024-3795(80)90258-X)).
Indeed with Delta>0 its right-hand endpoint is
(a+sqrt((d-1) Delta))/d, precisely the threshold above.
The contribution here is its exact use with the direct
cycle moments and the staged allocation procedure, not a
new bound on eigenvalues.

### Making an improving upper bound honest

The spin trial families are unchanged: fixed singlets and a
symmetric residual, maximal-weight partial matching, and
the exact spin projection of the minimum-diagonal bit
state. The partial matching is found by a subset dynamic
program with the same lexicographic tie rule (144 archived
matching decisions reproduced exactly). With a fixed trial family,
the native worker evaluates every reconstructed Ritz vector
as follows. On weight zero let C=R^T R, the squared total
spin operator, whose eigenvalues are S(S+1). The
unnormalized spin projector

    L_S = product_(j != S) (C-j(j+1) I)

is a nonzero scalar times the orthogonal spin-S projector.
Treat the simulated Ritz vector's binary64 real and imaginary
coordinates as exact dyadic rationals and clear their common
denominator. After applying L_S to both vectors p,q,

    U_r = (p^T H p + q^T H q)/(p^T p + q^T q).

The arbitrary common scale cancels. Only nonzero projections
allow updating U. Taking the minimum of all available exact
quotients means U is monotone nonincreasing. If a block
had energy strictly greater than the old U, it remains
excluded when U decreases. A certificate can therefore be
kept for the rest of the calculation. This construction
does not turn a noisy QPU Ritz output into a rigorous
upper bound; a future hardware method needs measurement
uncertainty and preparation costs.

## Four policies, same trial states and tolerance

Each arm starts afresh with the same spin states, seed
choice, simulator, order of sectors and maximum Krylov
prefix ten; the fully polarized one-dimensional sector
needs no evolved state. The local benchmark is a separate
direct numerical half-weight ground solve. The four policies:

* All: complete every nontrivial spin sector through ten.
* Full: acquire all order-twelve link moments up front
  and screen after every upper-bound update.
* Cycle2: acquire only the exact order-two sequence
  and repeatedly apply the native quadratic/power test.
* Hybrid: start at order two, conditionally acquire the
  cycle order-four prefix after round two, and buy
  order-twelve link moments only for unresolved nontrivial
  rivals at the fixed round-four/round-six checkpoints.

The current incumbent holder is not a high-order acquisition
target. All acquisition and repeated screen calls are charged;
recomputing low-order terms while obtaining higher orders is
not free. Neither higher-order fallback nor the full policy
has access to the withheld floor.

## Primary results

| Policy | Jobs started | Evolved columns | Matrix proxy | Strict exclusions | Correct / 24 |
|---|---:|---:|---:|---:|---:|
| All | 96 | 864 | 19,200 | 0 | 24 |
| Full | 40 | 268 | 5,648 | 94 | 24 |
| Cycle2 | 81 | 713 | 15,816 | 41 | 24 |
| Hybrid | 81 | 367 | 6,768 | 92 | 24 |

The hybrid saves 12,432 of 19,200 matrix proxy units,
497 of 864 evolved columns, and 82,560 of 144,000 local
bond-exponential applications against the no-screen spin
arm. The accuracy tolerance remains 0.05, and no case
moving from a correct unfiltered estimate to an incorrect
hybrid estimate occurs. Maximum absolute error is about
0.040580 in all four arms.

Full screening saves 70.58% of the matrix proxy rather
than the hybrid's 64.75%, but acquires all 120 full
spin sequences. Hybrid buys 33 full sequences (27.5% of
that number), one closed order-two and one connected
order-four calculation per case. The latter two cover
all spins at their respective orders. The hybrid starts
more jobs than the full method but terminates many early;
it would misrepresent this outcome to count 92 exclusions
as 92 avoided jobs. The cycle2-only policy saves only
17.625% of the matrix proxy, below the 25% feasibility
target, even though its moments themselves are extremely
cheap.

### Review correction: separate the simple high-spin sectors

The above is the frozen registered calculation, but counting
the S=n/2-1 sector as a nontrivial computational problem
overstates the case for quantum allocation. In the one-magnon
weight space the same Hamiltonian is (sum J) I-2 L_J,
where L_J is the signed weighted graph Laplacian. The uniform
vector is the polarized spin multiplet; restricting to its
orthogonal complement gives the complete S=n/2-1 spectrum,
including any additional zero Laplacian modes. This is an
n-dimensional classical eigenproblem. Exact exclusion would
require a certified eigenvalue bound, not just a floating
eigensolve. The fully polarized eigenvalue is already known
exactly. More generally a fixed number of magnons gives a
dimension polynomial in n. In the following table "lower spin"
means only S <= n/2-2, not an assertion of hardness for every
remaining sector.

I recomputed the accounting from the saved, verified traces
only, with these two high-spin sectors removed from the
projection-work denominator and numerator. This is a
post-hoc breakdown, NOT a new run of the policy with the
one-magnon sector precomputed; changing the available initial
upper bound might change the schedule. The registered gates
and original observations remain untouched.

| Policy | Lower-spin matrix proxy | Reduction vs all | Lower-spin exclusions |
|---|---:|---:|---:|
| All | 14,400 | -- | 0 |
| Full | 5,248 | 63.56% | 48 |
| Cycle2 | 14,200 | 1.39% | 1 |
| Hybrid | 6,304 | 56.22% | 46 |

The hybrid's 92 primary exclusions split into 24 polarized,
22 one-magnon and 46 lower-spin exclusions. The 41
order-two-only exclusions split into 24, 16 and 1; the
single lower-spin example is the singlet on integrated-n6-01.
The 46 lower-spin hybrid exclusions represent 1,540
weight-zero dimensions. The earlier 130 adaptive exclusions
split into 36 polarized, 33 one-magnon, and 61 lower-spin;
1,322 of the 1,569 excluded weight-zero dimensions were in
the lower-spin group. However, every one of the previous
cycle study's 22 fresh static exclusions was high-spin
(17 polarized, five one-magnon). Its order-two static
timing crossover should therefore not be described as
certifying any difficult low-spin sector.

Even under the stricter retrospective accounting the
hybrid saves substantial lower-spin projected work, while
the order-two-only policy nearly loses its signal. This
corrects the interpretation without retroactively altering
the experimental protocol. The archive remains readable
and reproducible with spin_breakdown.py and
SPIN-BREAKDOWN.json. The next prospectively registered
baseline will solve one-magnon directly in every arm.

## Complete local cost comparison

These are measured sums of one independently simulated
workflow per arm per case, with rotated arm order, one
BLAS thread, common persistent native worker explicitly
reinitialized each time. Direct classical ground-solving
uses three timings per case; through ten spins, the
fastest validated dense or sparse solver median is used
per case, including matrix construction. Startup of the
native process (0.13355 s) is separate; no process
startup per request is assumed. Exact independent
validation, run receipts and final serialization are
outside the workflow cost; the reconstruction and
communication of the exact native upper bound are inside.
These are local observational timings, not hardware
measurement counts.

Primary totals (seconds):

| Policy | Moment acquisition | Screening | Seed setup | Numeric evolution/Ritz | Exact projection | Workflow |
|---|---:|---:|---:|---:|---:|---:|
| All | 0 | 0 | .1653 | 3.3120 | 1.5484 | 5.1318 |
| Full | .0926 | 3.2224 | .1682 | .9500 | .4587 | 4.9318 |
| Cycle2 | .0048 | .0784 | .1869 | 2.5544 | 1.2958 | 4.2157 |
| Hybrid | .0970 | .5228 | .1656 | 1.3622 | .7391 | 2.9449 |

The direct classical ground solver totals 0.025568 s over
these 24 cases. Thus the hybrid is useful *relative to
the simulated spin workflow*, reducing local workflow
time about 42.6% versus All, but is still about 115 times
the numerical ground baseline. Its moment+screen front
end is about 24.24 times that baseline.

The registered practical comparisons are restricted to the
eight fresh ten-spin cases, preventing a favorable smaller
or diagnostic group from changing the gate:

| Policy | Matrix proxy | Moment+screen (s) | Workflow (s) | Correct / 8 |
|---|---:|---:|---:|---:|
| All | 8,000 | 0 | 3.0286 | 8 |
| Full | 2,088 | 1.6111 | 2.5379 | 8 |
| Cycle2 | 7,008 | .03939 | 2.6979 | 8 |
| Hybrid | 2,712 | .41026 | 1.9051 | 8 |
| Direct classical ground | -- | -- | .014964 | 8 |

Both practical gates fail: hybrid front-end / direct
ground = 27.42, hybrid full workflow / direct ground =
127.31. The direct method computes a numerical ground
energy, not an exact certificate ledger, but our intended
workflow is precisely ground-energy estimation. This is
why it is the relevant comparator. Cheap moments alone
cannot establish a practical advantage. Exact projected
upper bounds and repeated higher-order screens still cost
substantial work. In a quantum implementation the cost
and error model would differ, but no such improvement was
measured or established here.

## Larger diagnostic and stop condition

For the two twelve-spin cases, All and each screened
policy attain the 0.05 tolerance on only one. The other
has error about 0.747424 even without screening. Hybrid
still saves 58.33% of the matrix proxy, 2,400 to 1,000,
but its workflow is about 2.565 s versus 0.008466 s for
the two numerical sparse ground solves. These are isolated
diagnostics; the sparse residual is measured, not an
exact independent floor certificate. The scale study
also demonstrates that exclusion is a different question
from convergence in the surviving sector.

I would close the toy-model feasibility sequence here.
The mathematical and computational win is consistent:
exact symmetry-resolved statements drawn from counting
moments can determine what a costly projected eigensolver
does not need to calculate, and staged acquisition preserves
most of the resulting workload reduction. The competition
claim would require something not supplied by these runs:
an end-to-end, physically meaningful active-space benchmark
with a sound quantum upper-bound/measurement model,
credible preparation costs, and a strongest relevant
classical comparator. A finite exact-counting advantage
or proxy saving cannot be substituted for that result.
Further investment or larger research runs are not
recommended on the current resource evidence alone.

## Verification and reproduction

The source includes, rather than modifies, the prior
permutation-cycle and link-pattern Rust implementations in
an isolated native worker. The old GIGI engine remains
unchanged. Thirteen offline Rust tests passed: reused
cycle and link controls plus native quadratic-vs-Sturm,
strict equality/singular cases, higher-order Sturm,
spin-projected exact quotient and acquired-prefix identity.
The original signed-lift controls and matching replay gates
passed. case JSONs retain exact moments, every screen
request and result, exact upper bounds, raw dyadic vector
hexadecimals, moment acquisition and timing ledgers.
Independent verification reconstructs matrices, moments,
spectral exclusions, native decisions, ordered policy
actions and rational projected quotients; controls.json,
verification.json and SHA256SUMS identify the verified
packet. All 26 cases passed. It independently verified 576
acquired moment sequences, all 3,391 sector screen decisions
(including refusals; 1,304 distinct replayed tests), all 253
strict exclusion records and 1,425 exact projected upper
bounds (540 distinct vectors). The 24 primary cases used
integer characteristic-polynomial validation; the two
scale cases used independent exact magnetization moments.
The worst reconstructed span residual was 9.38e-12, and
the maximum numerical Rayleigh discrepancy was 4.98e-14.
Those two residual diagnostics are numerical; equality of
the projected quotients and the moment/exclusion checks
are exact. All cost arithmetic was independently checked.
No further research runs after this comparison.

The run was made with rustc 1.92.0, Python 3.12, NumPy,
SciPy and SymPy/FLINT in the same local Windows environment
as the preceding studies. For reproduction, use a scratch
copy of the repository with the prior exact-moment and GIGI
walk binaries available (their build receipts and source
hashes are recorded). The scripts write new receipts only,
and refuse to replace the submitted evidence:

    python -B run.py --prepare
    python -B run.py
    python -B verify.py

Use a one-thread BLAS configuration for the timed run.
Timing observations are machine dependent. On the unchanged
review folder, python -B review_manifest.py checks the revised
packet, including the spin-class analysis, without a new experiment.
The original SHA256SUMS belongs to the exact pre-review
snapshot at 6a5e7f98 and is preserved as historical evidence.
