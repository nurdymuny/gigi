# Exact spin moments without magnetization subtraction

December 22, 2026. Prospective local follow-up on
research/quantum-feasibility, following the verified adaptive study
228da61ea0c3363e3362ef14667645b4e5c5b273. The 32-case primary adaptive
study exceeded the original 25% projected-work target, but classical
eigensolving was far cheaper than obtaining the moments. This experiment
asks whether the exact moment acquisition itself can be made cheaper.
No fresh panel or outcome at registration. CPU only, no hardware, cloud
or paid services. Stop after this panel; preserve failures.

## Mathematical intervention

For H=sum J_ab (XX+YY+ZZ)=sum J_ab(2 P_ab-I), P_ab exchanges the spins.
M=3 sum |J| and A=M I-H. We require all spin counting moments
mu_S(j)=tr(A restricted to the spin-S multiplicity space)^j, j=0..12.
The previous method computes traces in all nonnegative magnetization
subspaces and subtracts adjacent sequences. It uses the pinned GIGI
signed-double-cover walk adapter, one query for each pair of lifted
endpoints at each source. Every component of that calculation is exact,
but it repeats work in nested spaces.

Candidate: construct the same operators directly on a highest-weight
link-pattern basis, rather than subtracting magnetization traces.
For even n and S=0..n/2 choose p=n/2-S arcs in a noncrossing partial
matching on the ordered sites; no arc encloses an unmatched site.
Unmatched spins are up. Every arc represents a singlet, oriented from
the even-numbered site to the odd-numbered site (zero-based sites).
The dimension is C(n,p)-C(n,p-1). This is the number of ballot paths
with p closing steps; each opening position is pushed on a stack,
and each closing position pops one. The unpopped openings are defects.
The leading down-spin bit mask of its tensor expansion is the set
of right endpoints: all other terms replace at least one right
endpoint by its earlier left endpoint. Thus the pivot submatrix is
triangular with diagonal ±1, proving independence. Every vector
is highest weight and the dimension is the multiplicity of spin S.

On adjacent sites i,i+1 the exchange is P_i=I-U_i, where U_i is twice
the singlet projector. On link patterns U_i acts by reconnection:

* two defects: zero;
* already linked: twice that link state;
* otherwise link i to i+1, reconnect their old partners if both
  exist, or leave the old partner as a defect if only one exists;
  coefficient +1 with the stated bipartite singlet orientation.

The rule follows by contracting the adjacent singlet, and can be
checked in the tensor basis. For a distant pair (a,b), compose the
adjacent exchanges in the palindrome P_a P_(a+1) ... P_(b-1)
P_(b-2) ... P_a. Use this also across the cyclic boundary; do not
assume defect patterns are invariant under naive cyclic rotation.
The resulting integer matrix is not symmetric in this nonorthogonal
basis. Its trace powers are basis invariant. Do not use a norm-square
formula on it.

For any real matrix B, compute only its powers through six:

    tr B^(2r)   = sum_i (e_i^T B^r)(B^r e_i)
    tr B^(2r-1) = sum_i (e_i^T B^(r-1))(B^r e_i).

Use sparse signed row/column propagation. For symmetric B the row
and column agree, so one propagation suffices. Count both directions
otherwise. This identity avoids twelve-step walks and the doubled
graph. Exact signed arithmetic throughout, with bounded fixed-width
fast path and checked overflow plus BigInt fallback rather than
wrapping. The spectral bound on A alone does not bound entries in
a nonorthogonal basis. Use actual maximum absolute row/column sum
for the fixed-width power bound; guard every trace accumulation.

## Matched comparators

1. Original native GIGI signed-lift adapter on all nonnegative
   magnetization sectors, unchanged, orders 0..12. Include bit matrix
   construction, adapter input/output and trace subtraction in total
   time. Pin original executable hash and verify signed/refusal controls.
2. Stronger exact classical baseline: directly assemble signed
   magnetization-sector matrices in Rust; compute row/column half-power
   traces using the SAME new kernel, exploiting symmetry, then subtract.
   No double lift or Python dense matrix products needed.
3. Candidate: directly assemble each spin multiplicity block using
   link patterns and the above local exchanges in Rust; use the SAME
   half-power kernel, no subtraction. Time basis/edge construction and
   trace acquisition separately and together. This is a prototype for
   potential GIGI integration, not a shipped GIGI verb.
4. Classical ground-energy benchmark: vectorized sparse half-filling
   matrix assembly in Python/SciPy, deterministic initial vector,
   eigsh(SA), tolerance 1e-10, check residual. Independently use dense
   eigh on n<=10 and compare floors within 1e-8; include matrix
   construction in both times. Use the faster validated solver for
   the practical comparison. This is a numerical ground-energy
   baseline, not an exact moment certificate, and larger sparse
   residuals alone do not prove no smaller unseen level.

No quantum evolution or threshold changes in this experiment. Exact
moment equality on archived cases implies the frozen certificate
receives identical inputs; no new scientific outcome is credited
for replaying those cases.

## Frozen panel and measurement

First gate: reproduce all 36 archived spin-adaptive cases' complete
spin sequences, using both new exact algorithms, without changing
old receipts. Then one random.Random(2026122203) fresh stream:
n=6,8,10, eight cases per size (24 primary); n=12, four cases and
n=14, two cases (six scale diagnostics). Same sorted unique ring and
next-nearest edges and independent J in [-3,-2,-1,1,2,3]. Save before
evaluating; assert disjoint labeled edge lists from the original and
adaptive panels and no duplicates. No redraw or replacement.

All comparisons use orders 0..12. Execute native GIGI on the 24
primary fresh cases, not the larger diagnostic cases (the original
adapter has a fixed 60-second process budget and dense request format).
Both new compiled exact algorithms and sparse classical baseline
on all 30. Dense ground comparator on n<=10 only. Three timing
repetitions per algorithm per fresh primary case, fixed order
rotated by case index, report median for each and sums of medians
by size. Scale cases one timing each to bound work; explicitly
diagnostic, not a performance claim. Include actual wall-clock process
overhead as a separate quantity, report internal assembly/trace
timings and total for Rust arms, and Python end-to-end baseline.
Both Rust arms use the same release build, one worker, identical
integer arithmetic and timing boundaries. Python BLAS one thread.
Build and compile time disclosed separately, not included in repeated
per-case acquisition. If an essential arithmetic/identity gate fails,
stop, preserve the original run and register a correction before retry.
No hidden case skipping.

## Independent checks

* Planted hand fixtures: two spins J=1 (S=0 shifted eigenvalue 6,
  S=1 shifted eigenvalue 2), their opposite coupling J=-1
  (S=0 shifted eigenvalue 0, S=1 shifted eigenvalue 4);
  exact m0 and each moment. Include a nonsymmetric conjugate
  matrix with a different trace than its Frobenius-square surrogate.
  Check adjacent signs, nonlocal/wrap transposition and exact
  highest-weight intertwining on independently built tensor vectors.
* Verify link basis triangular pivots, dimension and highest weight.
  Compare H_weight B = B H_link on every primary AND scale block
  using an independent signed computational-basis swap assembly,
  sparse exact arithmetic and all link columns, not sampling.
* Exact charpoly/Newton trace audit on every fresh n=6,8 case and
  archived first fixture per size n<=8, with spin polynomial
  quotient of adjacent weight polynomials. On every larger case
  independent exact magnetization recurrence and full intertwining
  certify the candidate. Compare every moment, not rounded values.
  Any mismatch is a failed case. Counters: dimensions, stored nonzeros,
  row/column propagations, multiply-add counts and fixed-width
  vs fallback usage; include cost of tracing and constructing operators.

## Criteria

The exactness gate is absolute: no mismatched moment or failed
intertwining, planted sign/equality checks passed. The cheaper-moments
gate is a >=2x reduction in sum of median total internal seconds on
the eight fresh n=10 cases versus the optimized magnetization
half-power comparator, AND >=2x improvement versus original GIGI
end-to-end time on those same cases using end-to-end candidate
times. Report both independently even if one fails. Smaller sizes
and larger diagnostics are visible, not substituted.

Separately, the practical classical-cost hurdle is <=1 ratio of
candidate full acquisition time to the fastest validated direct
classical ground-solve time on fresh n=10, by sums of medians and
with scale diagnostics disclosed. It is a necessary, not sufficient,
condition for further quantum resource investment. If exact moments
remain more expensive than a direct classical ground solve, state that
unambiguously even if the moment improvement gate passes. An exact
trace and a numerical ground solve are different outputs; timing
comparison is for the intended ground-energy workflow. This is a
finite bounded-order algebraic engineering study, not quantum advantage,
an industrial simulation or a proof of asymptotically scalable access
to moments. Nonorthogonal spin basis construction still enumerates
multiplicities; it is smaller, not dimension-free.

Archive registration, executable source, build/test receipts, fresh panel,
all archived replay comparisons, per-case results and timings, independent
intertwining/characteristic-polynomial evidence, SHA256 manifest and
research note. Registration and source pushed first, results reviewed
before any additional research.
