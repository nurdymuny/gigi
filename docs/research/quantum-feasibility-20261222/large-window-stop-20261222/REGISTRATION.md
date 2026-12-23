# Larger windows: bounded final feasibility check

December 22, 2026. Continuation of verified `3d0b4ad7` selective-overlap
study. The original project asks whether this approach gives a credible
advantage over classical methods for finite spin-model ground energies.
No such runtime advantage has been demonstrated. The original study's
sector-job proxy is not a classical or quantum speed win. This is the
final bounded follow-up to assess the mathematical limitation, not another
attempt to declare a proxy victory. No cloud, paid APIs, devices or new
random panel, no production-engine changes. Push registration and source
before running any new proposals.

## Frozen unresolved cohort and stopping rule

Use exactly the previous four scale graphs `sel-n14-00`, `sel-n14-01`,
`sel-n16-00`, `sel-n16-01` with the eleven lower-spin rivals still live
(excluding the incumbent upper-witness holder): respectively [0,2],
[0,2,3], [0,2,3,4], [1,2]. Read the verified case files at `3d0b4ad7`
and require their exact archived hashes. No changes to U, its holder,
prior bounds, upper witnesses, or target lists. This deliberately
selects previously unresolved instances, not a fresh held-out generality
test. No new calibration, seed, or threshold. All four previously had
no unique spin and no energy within 0.05 of the ground reference.

Run at most these eleven eight-site proposals, in listed case and
ascending spin order. Each in its own serial local CPU worker, capped at
45 seconds wall time including startup and setup; failed/time-limited
workers are recorded as unresolved, never reattempted. No more than 600
seconds elapsed in the proposal phase; no second run, escalation in
window width, additional panel, or automatic follow-up. Save results and
verify completed work even if not all proposals finish. Report failures
and timeouts. Independent certificate replay is additional local work.

Primary business verdict: report the actual accumulated classical RDM
pipeline vs the previous exact same-problem numerical ground solver
assembly+solve time. Also rerun just the fixed sparse classical ground
and spin readout once per graph, including whole classical elapsed time
(no dense reference for n=14,16), compare with the archived energy and
spin(s); no truth feedback in proposals. The six-site pipeline alone
already cost far more than the direct solve; adding nonnegative work cannot
reverse that on these cases. No end-to-end speed claim from the new stage
even if it passes its mathematical gate. A numerical eigensolve is not
the same output as an exact exclusion proof, so neither comparator is
misrepresented. Record energy tolerance, absolute errors and spin labels.

Mathematical usefulness gate: zero invalid exact witnesses, at least two
of four previously unresolved ground-spin labels certified and at least
one additional strict lower-spin exclusion vs frozen six-site Selective.
Report separately all tightened bounds, how many excluded sectors, time,
and reasons for refusal. Even a pass does not establish the original
benchmark; unless an actual performance advantage is demonstrated,
recommend stopping this line of feasibility experiments and do not run
another study without a new explicit user instruction and different,
credible computational strategy.

## Model: 8-site cyclic windows, every second starting vertex

For even n=14,16, retain the windows C_a={2a,2a+1,...,2a+7} mod n for
0<=a<n/2, sorted site order. Every consecutive six-site window is
contained in at least one such eight-site window. Require the same global
X PSD correlations, diagonal 3, spin sum 4S(S+1), earlier pair/triple and
exact local cuts. For each C_a impose an invariant real trace-one PSD
RDM and equal pair correlations to X. Restrict local spin j to

    max(0,S-(n-8)/2) <= j <= S+(n-8)/2.

The complementary spin bound and Clebsch--Gordan argument are identical
to the six-site case. Use integer noncrossing highest-weight columns B_p,
divided lowering W_t and the same rational SU(2)-invariant density maps
but now m=8, spin j=4-p, multiplicities (1,7,20,28,14). Use the same
trace metric and local block PSD repair; no approximate representation.

All shared marginals agree via the prior exact structural compression:
start from the full star families of intersections L with |L|>=3; process
by descending sizes and keep original edges only when needed for
connectivity under already-kept supersets. Independently verify every
omitted edge's path of labels containing L. Smaller intersections follow
from invariant trace and pair equality. No cap on observable components
within retained overlap families. Verify every six-site window is
contained in an eight-site window and the six-site support implied: the
two sites removed have spin at most 1, so |j6-j8|<=1. Assign each six-site
marginal by restriction from any containing eight-site window. The complete
overlap consistency makes this independent of the choice and gives
consistent six-site marginals, tied pair correlations and admissible
spin support. Thus projecting a feasible exact 8-site system gives a
feasible full 6-site relaxation. This proves weak dominance of ideal
optima (not necessarily of finite rounded bounds). Keep the maximum of
the previous exact six-site bound and the new exact certified one.

## Exact feasibility and controls

Reuse the previous explicit dual objective, spin constraints, numerical
CLARABEL settings (same 1e-8 tolerances), exact 2^-24 rounding, lambda
nonnegativity and repair. A solver exception/nonfinite proposal may use
the existing SCS fallback only inside the same 45-second worker cap;
no external retry. Require positive principal minors in the global
residual and every allowed 8-site coefficient residual. No numeric
solver status or eigenvalue is accepted as a certificate. Independently
rebuild each physical 256x256 local residual from archived multipliers
and exact tensor lifts; construct divided-lowering basis independently
and reconstruct rational LDL minors on arbitrary-precision integers or
an explicitly safe fixed-width contraction. Compare objective, support,
labels, every minor, and all strict exclusions. Reuse pinned previous
exact upper and local-cut verification receipts by hash; independently
recompute strict decisions with rational arithmetic. A planted exact
eight-site physical singlet has trace one, allowed spin support and
identical overlapping marginal restrictions; a removed retained path
edge must be detected by the independent graph checker. Independently
compare 8-site maps, trace metrics, and selected observable lifts.

Archive the registration, source, input hashes, target ledger, every
completed/failed attempt, actual end-to-end worker times (including
timeouts), all physical dual multipliers and exact proofs, reference
comparison, exact replay and results. Preserve prior study files.
