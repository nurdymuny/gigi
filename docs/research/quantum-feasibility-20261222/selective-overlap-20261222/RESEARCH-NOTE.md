# Which Overlaps Are Enough?

## Selective exact spin certificates from shared local density matrices

December 22, 2026. Follow-up to *Which Spin Is Lowest?* (`b9d80a61`).
Registration `c4b0eb89` and frozen implementation `d60e0de5` were pushed
to the same research branch before the new panel was drawn. Local CPU,
existing numerical libraries, no cloud or hardware expenditure. This is
a second finite classical feasibility experiment, not a quantum benchmark.

### 1. The question

The previous experiment found that six-site reduced density matrices
give much stronger spin-resolved lower bounds than two-site correlation
constraints alone. Requiring entire overlapping marginals to agree made
those bounds tighter still, but at substantially greater cost. Is every
overlap equality necessary, and do I need to calculate every spin bound
after another certificate has already settled the question?

These two questions need different answers. The first has an exact
mathematical criterion for eliminating known redundant constraints.
The second uses strict lower and upper energy bounds to decide which
of the remaining spin sectors is worth investigating. This note tests
the two policies separately as well as in combination.

### 2. Exact elimination of redundant overlap families

Let W be a family of six-site windows, and rho_C a real SU(2)-invariant
trace-one PSD local density for C in W. In the preceding relaxation, two
windows sharing L must have equal reduced densities on L:

    R_{C,L}(rho_C) = R_{D,L}(rho_D),

where R_{C,L} means partial trace over C minus L. Equality on a larger
intersection K implies equality on every L contained in K, because
partial traces compose:

    R_{K,L} R_{C,K} = R_{C,L}.

Think of each included overlap equality as an edge between two windows,
labeled by its shared sites K. For a fixed set L, retain only edges whose
label contains L. Along any path in this graph, every local density on L
is equal to the next one after taking further partial traces. Hence any
omitted equality on L follows if its endpoints are still connected in
this graph. This is a sufficient implication certificate, not a claim
that a disconnected graph disproves equality in the underlying SDP.

The procedure begins with the original system of overlap stars, one for
each distinct intersection L of size at least three. Process larger
intersections first. For a given L, form components connected through the
previously kept edges with labels containing L. Visit L's original
star edges in order, adding an edge only if it merges two components.
After a group is processed, all its original edges have valid paths.
Subsequent additions never destroy a path. Consequently all omitted
equalities hold wherever the retained equalities hold. Conversely all
retained equalities were in the original system. The exact feasible sets
coincide. No optimality of the number of kept groups is asserted.

As before, rotation invariance and the common pair correlations handle
intersections of size one or two. Each retained equality of larger local
marginals uses *all* the independent symmetric highest-weight observable
entries, not an average energy or a single correlation. The sector spin
support, trace, local PSD constraints and earlier global correlation
inequalities remain unchanged. The mathematical argument concerns the
exact relaxation; it does not require different floating solvers to
return identical numerical dual multipliers.

### 3. Why one may skip an already settled sector

Write E_S for the ground energy in total spin S. The exact RDM dual
certificates give L_S <= E_S, and a physical upper witness in some sector
gives min_S E_S <= U. Thus L_S > U excludes S strictly. Moreover all upper
witnesses in that excluded sector must be above U, so skipping its
remaining upper requests cannot lower the incumbent. Since we only
decrease U, each exclusion remains valid. Inductively the minimum among
the fixed pool of upper samples is the same as if we had requested all
of them. Ties of holder are not needed for this energy argument. Finite
rounding is handled by retaining the repaired rational bound and testing
strict inequality in exact arithmetic.

The pair arm first runs the original upper-witness schedule using the
unchanged baseline and pair-RDM constraints and common spin-independent
global-overlap bound. Let U_pair be its final upper and S_holder the
sector supporting that upper witness. No subsequent calculation of full
overlap is needed for a sector already excluded at U_pair, nor can
the holder itself be strictly excluded at that upper. The only targets
are therefore still-live lower-spin sectors other than the holder.
Polarized and one-magnon sectors are treated directly as before.

To isolate the timing question, each demand-driven arm uses that same
exact U, holder and target list. Full-on-demand uses the uncompressed
overlap equations on those targets; Selective uses the mathematically
equivalent compressed equations. This is a fairer baseline than an
exhaustive run, which spends time on sectors that cannot affect the
decision. We also compute both exhaustive arms to measure the effect of
constraint selection without conditional skipping. The selected target
list and U are saved before any spin-overlap proposal for that case.

### 4. Exact certificate assurance

The numerical dual solver and rational 2^-24 repair are unchanged from
the previous study. For a compressed certificate, insert a zero dual
multiplier for every omitted overlap observable and restore the original
full layout. The exact dual objective and every physical residual are
unchanged because the omitted terms contribute zero. An independent
verifier constructs the original tensor operators and recomputes all
positive principal minors by rational LDL, checking equality with the
stored receipts, as well as the older exact local bounds and physical
upper witnesses. This proves feasibility of each accepted certificate in
the original full dual, and does not depend on the graph selection
argument nor the numerical solver's status alone.

Separately, an independent breadth-first path checker verifies each
omitted edge using only the recorded retained labels, with a negative
control obtained by removing a retained edge on the eight-site fixture.
The planted physical singlet and a pair-blind disagreement on a four-site
marginal are tested with the original control code. Thus structural
equivalence of the constraints and exact validity of the numerical
proposals are checked independently.

### 5. Primary results

The new registered seed 2026122208 draws four independent labeled signed
ring/next-nearest exchange graphs each at n=8,10,12, and two each at
n=14,16 for scale diagnostics. Edge weights are selected from
{-3,-2,-1,1,2,3}. There are 12 primary cases and 48 lower-spin sectors
(S <= n/2-2), and four scale cases with 26 such sectors. The frozen panel
SHA-256 is `fb076f30aba4dbf888636d4c8854b07e5af9ef2ab1b4d517fc7fe5440ee4e85d`.
No redraws or method changes after the outcomes.

| Primary policy | Unique ground spin | Lower-spin exclusions | All exclusions | Upper within 0.05 |
|---|---:|---:|---:|---:|
| Pair (common) | 6 | 26 | 50 | 6 |
| Full | 8 | 29 | 53 | 6 |
| Compressed | 8 | 29 | 53 | 6 |
| Full-on-demand | 8 | 29 | 53 | 6 |
| Selective | 8 | 29 | 53 | 6 |

There are no lost or gained full-overlap decisions in Selective. In
particular, full and compressed exhaustive calculations and both demand
policies have identical final decision sets. Pair alone misses three
exclusions, and two of those are the decisive rivals for unique spin.
Only 10 of 48 lower-spin sectors require a spin-specific overlap solve
in either demand policy, selected without using the full results.

Three actual additional exclusions beyond Pair:

| Case | Excluded spin | Selective strict margin (rounded) | Effect |
|---|---:|---:|---|
| sel-n8-03 | 1 | 0.01671164 | Certifies S=2 |
| sel-n10-01 | 2 | 0.06331617 | Certifies S=1 |
| sel-n12-02 | 4 | 0.09425287 | Narrows live set to S=1,2,3 |

For `sel-n10-01`, Pair leaves just spins 1 and 2 in contention. Spin 1
supports the best upper energy. Only spin 2 needs investigation. The
selected overlap equations give a certified lower bound for spin 2 more
than 0.0633 above that upper. Therefore spin 1 contains the ground state.
The exact rational witnesses are in that case's JSON; the displayed
numbers are rounded differences, not the proof input.

As a bound-quality diagnostic, the mean gap between the independent
numerical sector floor and a certified lower bound for the primary
lower-spin sectors is 1.295654 (Pair), 1.119618 (Full), 1.119618
(Compressed), 1.257357 (Full-on-demand), and 1.257357 (Selective).
Demand policies intentionally leave some bounds at Pair quality even
though they preserve the exact decisions. This is not a claim of
recovering all the tighter numeric lower bounds on unqueried sectors.

### 6. Constraint and cost comparisons

| Sites | Full scalar overlap equalities per spin | Kept | Reduction |
|---:|---:|---:|---:|
| 8 | 488 | 328 | 32.79% |
| 10 | 580 | 260 | 55.17% |
| 12 | 696 | 312 | 55.17% |
| 14 | 812 | 364 | 55.17% |
| 16 | 928 | 416 | 55.17% |

Here one equality family means comparisons of the complete invariant
marginal entries for an intersection, not one numerical scalar. Across
all primary lower-spin sector solves, original full and compressed
systems have 29,056 and 14,336 scalar overlap equalities respectively.
Full-on-demand and Selective need only 6,636 and 3,084 respectively.
These counts refer to the added overlap part; the global/local PSD cones,
correlation and prior constraints remain in place.

| Primary policy | Added spin-overlap seconds | Common + added RDM seconds |
|---|---:|---:|
| Pair | 0 | 20.503 |
| Full | 65.156 | 85.659 |
| Compressed | 29.656 | 50.159 |
| Full-on-demand | 21.438 | 41.941 |
| Selective | 7.754 | 28.257 |

Thus exhaustive compression saves about 54.5% of the added spin-overlap
work. Selective saves about 88.1% of added work and 67.0% of total RDM
work relative to exhaustive Full. Against the *fairer* Full-on-demand
comparator, Selective saves about 63.8% of added work and 32.6% of total
RDM work, including shared pair/global work. Selection planning is charged
to the compressed arms. There is no claim of a universal time ratio.

Other shared primary work (not part of the RDM totals) was approximately
0.607 s local cuts, 1.557 s preceding correlation relaxation, 0.314 s
upper witnesses, and 0.173 s direct easy sectors. The numerical classical
ground reference alone took 0.072 s. It is still much faster for these
small graphs; the information supplied differs. All arms use the same
precomputed upper data for comparison. Timings are single observed
component sums with shared work charged to each applicable policy, not
independent timed end-to-end runs. No hardware, asymptotic or quantum
advantage follows. The claim is preserving the exact spin decisions
while making this particular certificate pipeline substantially cheaper.

### 7. Scale diagnostics and interpretation

On the four n=14,16 cases all policies excluded the same 11 lower-spin
sectors and 19 total sectors, but none identified a unique ground spin
or an upper energy within 0.05. Eleven of 26 lower-spin sectors were
targets. Thus the scale result demonstrates retained exclusions but
not successful unique-spin certification and not an extra decision
from overlap beyond Pair.

| Scale policy | Added spin-overlap seconds | Common + added RDM seconds |
|---|---:|---:|
| Pair | 0 | 18.886 |
| Full | 65.057 | 83.943 |
| Compressed | 27.438 | 46.325 |
| Full-on-demand | 30.951 | 49.837 |
| Selective | 12.914 | 31.800 |

The numerical ground calculation for these cases took 0.335 s. The
scale timings are exploratory; a brief read-only aggregation of finished
primary records also occurred while the scale run was still executing,
so shared-machine contention is not excluded. These are not repeated,
isolated benchmarks. The primary timings were collected before that
aggregation.

The natural follow-up is to apply the same exact constraint implication
to the common spin-independent global-overlap solve, which this
registration intentionally held fixed. But the main bottleneck on the
larger graphs is mathematical rather than only redundant equations:
none of the policies can settle the ground spin there. A better sector
lower bound or upper witness would be required before further speed
work can establish a useful crossover. One could examine which live
sector margins are closest to zero and choose a larger local window or
better upper subspace before requesting more expensive certificates.
That is a research direction, not a result of this study. The elementary
partial-trace argument and graph connectivity rule are not claimed as
novel general optimization theorems.

### 8. Registered gates

On the primary panel Selective retains all eight unique Full labels and
all 29 lower-spin exclusions. The three extra Full exclusions beyond
Pair ensure that the overlap decision comparison is not vacuous. The
registered upper and target identities hold. Its total RDM cost ratio
relative to exhaustive Full is 0.330 (required <=0.75), and relative
to Full-on-demand is 0.674 (required <=0.85). The latter two include
the common global and pair RDMs. The observed outcome meets both cost
thresholds; independent exact verification passed as detailed below.
All primary registered gates passed.

### 9. Evidence and reproduction

`panel.json` contains the single fresh draw; the 16 `-targets.json`
receipts are saved before the corresponding spin-overlap solves. Each
per-case JSON contains the full and selected star groups, all implication
paths, common and per-arm records, exact dual multipliers and residual
proofs, upper/reference data, demand and exhaustive decisions, and
component times. `controls.json` retains the deliberately deleted-edge
negative control, physical singlet and pair-blind overlap disagreement.
`results.json` contains the complete aggregate ledgers and gates.

All 238 RDM proposals produced repaired rational certificates. Four
CLARABEL proposals reported `optimal_inaccurate`, but no solver status
waived exact PSD repair or the independent audit. All attempts are in
the raw records. The preceding study's solver, local maps, dual repair,
upper references and full audit are reused unchanged at the linked
source pin; the only changed solve input is the chosen overlap subset.

Independent replay completed successfully on all 16 cases. The receipt
`verification.json` records the following checks:

| Verification item | Count |
|---|---:|
| Omitted overlap paths | 804 |
| Exact prior local cuts | 1440 |
| One-magnon root checks | 164 |
| Prior exact duals | 180 |
| RDM duals | 238 |
| Compressed RDM duals (subset of above) | 74 |
| Exact residual PSD blocks | 10666 |
| Upper witnesses | 296 |
| Exact small-sector spectrum checks | 44 |
| Strict exclusion replays across policies (including repetitions) | 512 |
| Target identities | 21 |
| Independent map checks | 12 |

The archived `results.json` SHA-256 is
`41297a7a54ba686efde01ad0d68e0d060065b053cd61db048c87d24df6a59959`.

From the study directory, with the preceding studies and Python NumPy,
SciPy, SymPy, CVXPY and CLARABEL installed:

    python manifest.py
    python verify.py

The verifier writes `verification.json`; run it in a scratch checkout
without the existing output receipt (the script refuses to overwrite).
`python run.py` is the original registered research run and will create
the panel and outcomes; it is not needed to verify the existing exact
certificates. Preserve the original files. `SHA256SUMS` covers the full
study packet.
