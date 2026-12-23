# Direct permutation-cycle moments and the classical cost hurdle

December 22, 2026. Prospective follow-up to 391b44964556b69e23299f1bbbbc4b8beb9c0f98,
which reduced exact moment acquisition by 98.86x versus the original
native adapter but failed both the optimized exact and practical
classical gates. No fresh cases drawn and no outcomes yet. Local CPU
only, no cloud, hardware or paid services. Stop after this panel.

## Mathematical question

Compute the same spin-resolved, unnormalized, integer trace moments
without constructing a spin or magnetization Hamiltonian matrix.
For H=sum J_e(2P_e-I), P_e a transposition, let M=3 sum |J_e|,
C=M+sum J_e, B=sum J_e P_e, A=C I-2B.
For a permutation pi of n sites set F_pi(z)=product over cycles
c of (1+z^|c|). This counts fixed computational basis states.
For p=n/2-S, the exact spin character of pi is
chi_S(pi)=[z^p]F_pi-[z^(p-1)]F_pi, coefficient -1 defined zero,
by subtraction of adjacent weight spaces. This uses SU(2) invariance
and holds with multiplicity and for signed exchange coefficients.

Closed order-two arm: W=sum J, Q=sum J^2, O=sum unordered distinct
edge pairs sharing one endpoint J_e J_f, D=(W^2-Q)/2-O.
For a simple graph:

    O = (sum_v (sum_e incident v J_e)^2 - 2Q)/2.
    mu_S(0) = d
    mu_S(1) = C d - 2 W chi_S(2)
    mu_S(2) = C^2 d - 4 C W chi_S(2)
              + 4(d Q + 2 O chi_S(3) + 2 D chi_S(2,2)).

Here d=chi_S(identity); cycle types omit the remaining fixed points.
Use exact checked integer arithmetic including negative weights.

General order-four and order-six arms: use the same character identity
but avoid enumerating all global words. Enumerate connected nonempty
edge subsets of size <=K, then their positive edge multiplicities
summing to r<=K. For one connected weighted multiset with vertex support
V, degree r, define L_(V,r)(z) as the sum over its DISTINCT ordered
multiset words of the cycle polynomial on V, times product J_e^m_e.
Aggregate all connected multisets with the same V,r. Within a
connected forest with each edge used once, every product is a single
cycle on V, independent of order: each added edge joins different
forest components/cycles. Use r! copies of that cycle polynomial.
Otherwise enumerate the local distinct words (r<=6), cache by local
relabeling and multiset. No approximation or orbit-sampling.

Now define T(X,k) = trace polynomial of B_X^k across all down-spin
weights, where B_X uses edges wholly within sites X. With the
smallest site v in X, every word either leaves v untouched or has a
unique connected component of its used edges containing v. Thus

    T(X,0) = (1+z)^|X|,
    T(X,k) = (1+z) T(X-v,k)
             + sum_{V contains v, V subset X, 1<=r<=k}
                   binom(k,r) L_(V,r)(z) T(X-V,k-r).

For empty X and k>0 the trace is zero. The binomial is exactly the
number of interleavings with the disjoint component's word, so
there is neither division nor double-counting. Memoize (X,k).
Recover the spin counting moments through K by the adjacent
coefficient difference and binomial expansion of (C I-2B)^j.
Order two must match the closed-form arm independently. All
operations are exact checked signed integers; overflow is a
refusal and registered failure, never wrapping. With n<=14,
K<=6 and |J|<=3, safe checked i128 suffices; verify during execution.
This is a variant of finite connected-support expansion, not a
claim about novelty of characters or clusters. Subset expansion is
still exponential in order and potentially in n; report actual
connected multisets, local words, support counts and DP states.
No claim to compute moments through twelve by this new method.

## Locked input and matched comparators

First reproduce orders 0..6 on the original 36 adaptive records
and the 30 exact-acquisition records, read-only; all 66 are
development validation, not the new panel. Then one Python
random.Random(2026122204) stream, n=6,8,10 eight cases each (24
primary); n=12 four and n=14 two (six scale diagnostics).
Same sorted distinct ring/next-nearest edges, weights from
[-3,-2,-1,1,2,3]. Require no duplicate labeled edge list within
or across all three previous panels and this panel; no redraw.
Save new panel BEFORE testing, after registration/source push.

Compare order-matched exact conventional sparse calculations:
assemble signed integer A_m on all nonnegative magnetizations,
then use symmetric sparse matrix powers up to K/2 and Frobenius
contractions for both odd and even trace moments. Subtract adjacent
traces as before. Guard sparse int64 products and contraction sum;
if only the total sum is unsafe, use Python integer reduction.
This reference assembles and computes only the same prefix K,
not order 12 for an order-two request.

Also use the previous exact spin link-pattern executable through
order 12 as a full moment reference on every fresh case. Compare
all acquired prefixes exactly; verify order 2,4,6 of the
closed/connected methods against both references.

Numerical ground benchmark from the previous study: vectorized
sparse half-filling construction, eigsh which=SA tol=1e-10 fixed
v0 with residual <1e-6; dense eigensolve on n<=10, agreement<1e-8.
Use per-case fastest validated ground solver including assembly.
This produces one numerical ground estimate, not an exact trace
ledger. Reuse the previous sparse-ground implementation unchanged.

## Timing and real costs

Native Rust cycle worker stays alive across cases and repetitions
(request/response over stdin/stdout; startup measured separately);
charge per-request writing, calculation and parsing in measured
end-to-end time. This avoids counting a process launch for every
small moment query while classical SciPy is also persistent.
Record Rust internal time and counters and persistent startup,
not just the timer around a hot arithmetic loop. Do not hide
memory, combinatorial or fallback costs. Offline build cost
separate. Both cycle and sparse exact arms compute each requested
prefix from scratch. Run 3 fixed repetitions of all candidate
orders, all matching sparse orders and both ground methods per
primary case, order rotated by case index. Larger diagnostics one
each, no dense ground solves there. Record medians then sums by
size. A single untimed prior link-kernel K=12 validation per
fresh case, separate from timing arms.

## Does a cheap prefix actually certify anything?

Fresh static incumbent (no KQD run): minimum of three exact
Rayleigh energies on half filling: fully symmetric spin S=n/2
energy sum J; alternating computational spin product energy
sum J_ab (-1)^(a+b); nearest-neighbor singlet product with pairs
(0,1),(2,3),... energy -3 sum coupling on those selected pairs
(absent=0). Bonds between different singlets have expectation
zero. This deterministic upper bound costs only the edge scan.
Record time. Test the unchanged strict power/atom-removal
certificate on every individual spin sequence at ladder orders
2,4,6,8,10,12 (full reference); compare first-success counts by
maximum moment order 2,4,6 and 12. Exact threshold equality
and singular Hankel refuse. Validate each actual exclusion
by exact highest-weight characteristic polynomial on n<=8;
for larger sizes use independently matching exact sequence
and the mathematical atom-removal proof, not a floating sign.
Time screening for each truncated prefix separately on each case
(fixed threshold, no candidate retuning), and charge acquisition,
incumbent and screening as a separate total. No claims about
new quantum job counts or numerical error because no new trajectory
simulation. Report how much of full-order static exclusion count
early moments earn, and how much cost the screen itself adds.

Retrospective diagnostic only: on each final spin exclusion in
the previous 36 adaptive ledgers replay the exact recorded U and
its spin sequence with the new prefixes; count correct exclusions
at 2/4/6. This DOES NOT rerun the old schedule or imply all of
those exclusions would have occurred at the same times under a
new policy. Actual first-success order and U recorded as before.

## Controls and success/failure rules

Two-spin both signs, identity edge-free, disjoint transpositions,
connected repeated edges, triangle and wrap edge. Compare the
closed formula and connected expansion against an independent
direct permutation-word enumerator for small K<=4, and exact
sparse magnetization sequence; compare connected forest
shortcut against explicit words. Negative control: lose a sign
or an interleaving multinomial and detect a different moment
(use planted disjoint unit couplings with two distinct edges).
Check all previous signed-lift and strict-equality controls.
Fresh n=6,8 independently reconstruct integer charpoly/Newton
moments. Complete array comparisons, not sampled numerics.

1. Exactness absolute: all controls, 66 archived and 30 fresh
   comparisons pass, all actual exclusions strictly valid.
2. For each order 2/4/6 report reduction versus exact sparse
   comparator on the eight primary n=10 cases. The registered
   cheap-prefix gate is >=2x order 6 versus exact sparse 6 by
   sum of per-case end-to-end median times; separately report
   orders 2 and 4, even if this gate fails.
3. Practical classical hurdle per order: sum of median acquisition
   time no greater than fastest validated direct ground solver
   on primary n=10. Separately report acquisition + incumbent +
   screening time vs direct ground, at same order. Neither is
   sufficient for quantum advantage; report misses and scale.
4. Utility gate: full exact order 12 makes at least one strict
   individual spin exclusion on the fresh primary panel and
   prefixes through 6 recover >=80% of those exclusions without
   one wrong decision. Quote counts and stable ratio; order 2/4
   secondary. This is static exclusion coverage, not a claim of
   full quantum accuracy or benefit.

No threshold or order change after viewing data; no replacement.
Preserve stopped runs or amendments explicitly and push amendments
before further scoring. Store code, exact values, timing receipts,
validation, source pins, panel, SHA256 and review note. Public
registration and source before running; results for author review.
