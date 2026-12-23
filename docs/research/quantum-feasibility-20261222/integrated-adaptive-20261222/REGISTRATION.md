# Integrated adaptive spin certification -- final finite feasibility test

December 22, 2026. Follow-up to the verified spin, exact link-moment
and direct permutation-cycle studies; most recent 29c8105488d4476e93e62efc7b6739c33cc1382e.
The primary adaptive study saved 67.3% of the projected matrix proxy
but exact moment acquisition was more expensive than direct solving.
The latest study demonstrated cheap order-two acquisition, not a
complete classical-cost win. This experiment tests the complete
staged method. Public protocol and implementation before new results.
Local CPU only. No hardware, paid or cloud use. Stop after this
registered panel; no automatic next experiment.

## Panel

One random.Random(2026122205), n=6 then 8 then 10, eight each (24
primary), n=12 two cases (diagnostic, not used for the primary gate).
Same sorted unique cycle/next-nearest edges, independent J from
[-3,-2,-1,1,2,3]. Require distinct labeled edge lists including
the four previous panels, save before execution. No redraw, tuning
or replacement. Stop and disclose any failure before any amended run.
Use the same Pauli normalization, M=3 sum |J|, A=M I-H, half filling.

## Exact native certificates

The order-two moments d=mu(0), a=mu(1), b=mu(2) come from the
closed permutation-cycle formulas in the previous source; no
matrix or trace enumeration needed. This isolated GIGI research
worker reuses that byte-identical implementation. T=M-U where U is
an exact admissible Rayleigh upper bound. If T<=0 refuse. Power is
b<T^2. For the full order-two atom test Delta=d b-a^2:

    Delta>0, d T>a, d T^2-2 a T+b>Delta.

Proof: f(y)=(d y^2-2 a y+b)/Delta-1 has vertex at a/d,
minimum 1/d-1<0 for PD counting moments (d>=2). Thus the test
f(T)>0 with no root in [T,infinity) is exactly the stated two
strict inequalities. For T=t/q, q>0, clear positive denominators;
use integer products. Singular and equality cases do not exclude.
This is precisely the existing atom-removal test, not a different
rule or a changed threshold.

Order-four moments come from the previous connected permutation
cycle implementation, computed once on demand. Higher orders for
a requested spin S come from the previous exact highest-weight
link-pattern half-power kernel, one sector directly through order
12, with integer overflow guard. Reuse cached lower coefficients;
verify prefixes match exactly on acquisition. Precompute higher-order
Hankel PD and polynomials z^T Q^-1 z-1 using exact rational
elimination; cache a rational Sturm sequence normalized to integer
polynomials. Evaluate signs at the rational threshold exactly,
reject singular/equality/unresolved inputs. Same order 2,4,6,8,10,12
and same order-first, power-before-atom-removal rule. Independently
compare native decisions with the original Python screen for every
request. All source reuse is in an isolated native research worker,
not a released GIGI verb.

## Trial and prefix calculation

Identical statevector settings to the prior adaptive study:
dt=pi/M, 5 symmetric bond-product repetitions per time step,
actual (non-Toeplitz) Gram and projected Hamiltonian, relative
Gram cutoff 1e-10, r=1,2,4,6,8,10, no change in tolerance 0.05.
Identical three spin trial families, minimum exact Rayleigh
quotient, ties FIXED,MATCH,PROJECTED_CAT, polarized S=n/2 energy
known exactly. FIXED first k-S adjacent singlet pairs, remaining
sites a weight-zero Dicke state. MATCH maximum sum J partial
matching, absents zero, lexicographic tie; use exact
subset dynamic programming instead of enumerating all perfect
matchings, verify on archived small inputs against old chosen
matching. PROJECTED_CAT uses the earliest minimum diagonal
computational state and integer spin projector
product_(j!=S)(C-j(j+1)I) for C=R^T R on weight zero.
Skip zero projection. Use sparse integer matrix construction
and exact seed quotient, so a dense implementation is not an
artificial bottleneck. Explicit norm, magnetization and spin
leakage checks at each prefix.

For a computed normalized Ritz vector, send its exact common
dyadic integer real/imaginary coordinates to the native worker,
which constructs the same integer half-weight A and C,
projects these entries exactly into the requested spin, and
returns exact rational H expectation (M minus A expectation).
Do not trust the floating Ritz value as a certificate. Zero
projection refuses; otherwise update U by min, retaining the
spin supplying the incumbent (strict updates only; ties
initially smaller S). The computational basis matrices used in
this reconstruction are charged as part of the actual workflow;
they are not needed to produce the low-order moment sequence.
No hardware measurement guarantee follows from an exact
reconstruction of a simulated binary64 state.

## Four matched policies

Every arm uses identical seeds, ordering by initial trial energy
then S, exact projection and maximum prefix. Round r=2,4,6,8,10,
each still-active nontrivial spin in that order. Polarized spin
requires no trajectory. Preserve best exact U even when a
previous prefix is no longer requested. Strict exclusions are
permanent. All arms stop after rung 10. Simulate each arm
independently and reset worker/cache; no cross-arm trajectory
reuse for timing. Within an arm extend existing prefixes only.
Record exact U, whether a new moment sequence was acquired,
every screening call, all actual prefix costs and raw vector hex.

1. **all**: no moments, no screen, all nontrivial spin sectors
   complete through ten.
2. **full**: acquire exact link moments through 12 for all spins
   at the start, screen at initial U and after each received
   upper bound.
3. **cycle2**: acquire direct order-two moments for all at start,
   use only the native quadratic/power test at initial U and
   after each received upper bound; no higher moments.
4. **hybrid**: same initial order-two arm. At end of r=2 round,
   acquire direct order-four moments for all spins only if some
   active nontrivial rival other than incumbent holder remains.
   Screen immediately. At end of r=4 and r=6 rounds, if a
   nontrivial rival remains and has not received its full
   sequence, acquire that rival's exact link moments through
   12 individually, screen immediately, repeat in frozen
   ascending initial-energy order until none eligible. Do not
   buy full moments for the current incumbent holder. An old
   incumbent which becomes a rival can be eligible at the next
   scheduled checkpoint. No new acquisitions after r=6. This
   schedule is deliberately frozen before outcomes. Acquiring
   the order-four shared prefix recomputes its lower moments
   and is charged; buying a full spin recomputes lower moments
   and is charged. No claim the higher moments are free.

The full arm has strictly more initial evidence; its different
schedule may receive a different set of prefix upper bounds.
Do not assert it always dominates hybrid work or accuracy.

## Costs and classical baseline

Measure whole local workflow per arm (seed setup, worker init,
moment acquisition, native screens, statevector extension,
Gram/Ritz, exact projection, requests and output parsing;
exclude only independent verification and final serialization).
Persistent native worker startup counted separately, all arms
run in the same process with explicit fresh initialization.
Charge per-request overhead, recomputation, matrix assembly and
projection. Record absolute seconds and separately moment +
screen front-end, source assembly, projection time, seed support/
matching complexity, job count, sum(r-1) evolved columns,
matrix-element proxy sum 2r^2 and local bond exponentials.
These are CPU observations and finite projected resource proxies,
not measured QPU shots or speed. No cross-arm cache advantage.
One run per arm, order rotated by case index, same physical
machine with one BLAS thread; timings observational.

Classical benchmark: previous vectorized sparse half-weight
assembly, sparse eigsh(SA) tol=1e-10 deterministic v0 with
residual<1e-6; dense symmetric eigen solve through n<=10
with agreement<1e-8. Three timed repeats, medians per case,
fastest validated direct solver per case including assembly.
Scale n=12 sparse only, residual diagnostics. Evaluate estimates
post hoc against independent numerical floor within 0.05.
Do not use floor or true spin labels in screening, seed choice
or round scheduling. At n<=10 independently construct exact
characteristic polynomials of all nonnegative weight sectors
via the swap matrix, quotient to spin polynomials, check all
moment sequences against Newton sums and every excluded spin
strictly by positive coefficients of q^d P((x+t)/q).
P real-rooted monic, so all positive coefficients iff all
roots before shifting below T=t/q. At n=12 independent exact
magnetization half-power traces from the previous optimized
comparator and exact rational screening implication; no numerical
floor used for strict sign. Replay every native screen, including
refusals, using original Python power/Christoffel implementation.
Recompute every archived exact dyadic projected quotient in
scratch by independent integer spin algebra. Compare trial
matching on previous n6/8 archive and check multiple small
planted spectra/sign/equality/singular/overflow cases. Preserve
all receipts, intermediate U and negative controls.

## Decision rule

The final mathematical/resource feasibility gate is zero wrong
strict exclusions, no case correct in all becoming incorrect
in hybrid, and >=25% reduction of hybrid matrix-element proxy
versus all on the 24 primary cases. Report same metrics separately
for full and cycle2, with no selecting a winning arm after the
fact. The separately registered practical classical hurdles:
on the eight n=10 cases, sum of hybrid moment+screen acquisition
and processing times <= sum of fastest validated classical
ground times (necessary front-end condition); and sum of
whole measured hybrid simulated workflow <= same classical
ground times (local CPU comparison). Report both independently,
including scale diagnostics and actual error. Even a pass does
not demonstrate quantum hardware cost/accuracy or suitability for
the NSF energy challenge. A failure does not invalidate the
rigorous certificate, but means do not present this finite
workflow as a classical advantage or automatically invest in
larger runs. Before a real materials benchmark we would need
a credible end-to-end hardware resource model and competitive
classical methods at matched accuracy. Stop after the registered
comparison and prepare author-review note and evidence.
