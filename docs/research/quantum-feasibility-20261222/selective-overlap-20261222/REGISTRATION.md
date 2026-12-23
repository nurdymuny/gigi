# Selective overlap constraints for exact spin certificates

December 22, 2026. Prospective continuation of the independently verified
RDM study at `b9d80a61`. That study passed its spin and overlap-specific
gates but the full spin-overlap step was expensive and did not add a strict
decision beyond the pair policy. No fresh instances or outcomes inspected at
registration. Local CPU and installed libraries only; no cloud, paid runs,
hardware, or changes to the production GIGI engine.

## Panel and frozen comparison

Use one `random.Random(2026122208)` with n=8,10,12 four cases each
(primary); n=14,16 two each (scale). Same sorted ring and second-neighbor
edges and independent integer weights chosen from [-3,-2,-1,1,2,3].
Check labeled edge lists distinct from every preceding panel including the
RDM panel. No redraw. Push registration and then frozen implementation first.

Reuse the preceding study's unmodified exact local cuts, correlation bounds,
global full-overlap RDM, spin-specific pair RDM, one-magnon and polarized
direct treatment, integer Krylov upper witnesses (same prefixes 1,2,4,6),
numerical references, spin support, rational dual grid and repair. All arms
share the same starting information. No truth feedback, fitting, changes to
the 0.05 energy check, or changes to strict certified L>U. Easy spin sectors
are directly handled and counted separately, not as lower-spin savings.

## Structural constraint selection (exact implication)

For every full-overlap intersection L of size >=3, all windows containing
L must have equal marginal on L. The previous layout imposes a star on
that set, separately for each distinct L. A selected equality on K with
L subset K implies equality on L by further partial trace. Therefore:

1. Process the registered full star groups in decreasing intersection size,
   breaking ties lexicographically by sorted L.
2. For this L construct a graph on windows containing L, joining endpoints
   of already selected equalities whose label K contains L.
3. Traverse this L's original star pairs in their original order. Keep the
   pair only if its endpoints are disconnected, then join them. Otherwise
   omit its entire observable family.
4. Return kept groups in original full layout order. Independently certify
   for every omitted pair a path with every edge label containing L.

This is a subset of existing equalities, not a change of the feasible set:
transitivity and partial trace recover every dropped equality. It is not a
claim of minimum-size selection. Trace, pair links, allowed spin blocks,
local cuts and global constraints remain identical. A retained overlap
equality still uses all its invariant highest-weight observables. The
proof is for the exact SDP; finite dual proposals and repaired bounds need
not be identical numerically. No thresholds or numerical tolerances adjusted.

Negative control: independently remove a retained edge and require the
graph validator to find at least one missing implication on the 8-site
window fixture. This tests the path checker, not a claim that the dropped
physical equation cannot follow by some different argument. Reuse the
physical singlet and pair-blind overlap fixtures. Independently reconstruct
each selected dual as a full previous-layout dual with exact zero
multipliers on omitted overlap observables, and use the previous independent
full physical reconstruction and rational LDL audit. The exact objective
and every leading minor must match, not just a floating bound.

## Policies and demand-driven selection

Compute prior and common RDM proposals exactly as before and run the pair
policy with the fixed upper-witness schedule. Let U_pair and holder be its
final certified upper and winning upper witness. A spin excluded by pair
has strict L>U_pair and needs no additional overlap test; the holder cannot
be excluded at U_pair. Target precisely the remaining lower-spin sectors
other than holder. Do not inspect any full-overlap or reference results
when choosing targets, and save the target list before new spin-overlap
proposals for that case.

Compare five policies:

- Pair: previous pair arm unchanged (including shared spin-independent
  global full-overlap bound).
- Full: original full spin-specific overlap in every lower-spin sector,
  same fixed upper schedule as prior work.
- Compressed: structurally selected equality families in every lower-spin
  sector, same schedule, no conditional skips. This isolates the effect
  of constraint selection from demand-driven scheduling.
- Full-on-demand: full spin-specific solves only on the target sectors,
  evaluated using their actual measured costs from the full run. Pair
  exclusions and its exact U/holder are kept. Add strict exclusions using
  max(pair bound, target full bound) > U_pair.
- Selective: physically run the compressed solves for target sectors first,
  apply the same demand test, no fallback to full, no truth feedback. Later
  solve the non-target compressed cases solely for the compressed exhaustive
  comparator. Both demand arms use identical U_pair and targets.

Full and compressed all-sector arms must end at the same minimum U as
pair: a strictly excluded sector has every valid upper >= its lower >
the incumbent, so skipping its later upper proposals cannot improve the
incumbent. Verify this exact identity and compare final strict exclusion
sets. On-demand decision sets must match their all-sector counterparts
given the same certified bounds and final U; log a discrepancy if not.
Actual schedule of upper requests need not be identical. Hold the shared
information and all upper-witness work fixed for the RDM cost comparison.

Use sequential single-threaded solves. On each case run shared pair first;
save targets and run selected compressed targets, then full and remaining
compressed. Alternate full/remaining-compressed order by case index and
reverse spin order on odd cases, to reduce systematic order bias. Timings
are one observed pass, no retries except the preceding registered solver
fallback. Record setup/solve/repair, variables, constraints, requested
sectors, certificates and full labels, exact differences, reference times.
Report both marginal spin-overlap cost and shared RDM + spin-overlap cost,
and all shared prior/direct/upper costs. Demand cost includes all target
runs, including inconclusive ones. Since shared measurements are charged
to each applicable arm, totals are counterfactual sums of observed
component times, not independent whole-program speed measurements. The
fair primary runtime comparator is full-on-demand, not full exhaustive.

## Verification and gates

Independent exact verifier on every case, including all previous controls,
dual sign/PSD and upper checks, exact sector characteristic-polynomial
comparisons n<=10, independent numerical sector floors n<=12, exact strict
decisions, held-out identities, path implications, archived counterexample,
and arithmetic of role times and variable counts. Any invalid certificate
fails the study. A numeric solver refusal is recorded, not a certificate.

Primary retention gate: Selective must retain every Full unique spin label
and each Full lower-spin exclusion, without an incorrect claim. Report
all gained/lost labels and exclusions by identity and spin. Nonvacuity:
require at least one Full primary unique spin and at least one targeted
spin-overlap solve. Report separately actual count of additional strict
exclusions beyond Pair; if zero, no evidence that either selective or full
overlap improves the decision set beyond pair on this draw.

Cost gate: primary Selective shared-plus-spin RDM total <=75% of Full and
<=85% of Full-on-demand (actual component seconds). Report gate vs each
comparator independently, as well as constraint retention ratios, full
and compressed lower-bound gaps/rounding differences at n<=12, all costs,
energy accuracy and scale diagnostics. An empty target set makes the fair
cost comparison non-informative; do not divide by zero. For the structural
control report raw constraint counts and compressed-all vs full-all times.
No quantum advantage, asymptotic complexity or ground-solve speed claim.
No automatic refinement, bigger panels or reruns after results. Archive
registration, source, inputs, raw duals, path checks, verifier and hashes.
