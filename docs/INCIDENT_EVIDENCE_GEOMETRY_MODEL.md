# GIGI | Incident evidence geometry: worked mathematical model

Bee Rosa Davis · 19 December 2026 · Companion to the [design specification](INCIDENT_EVIDENCE_GEOMETRY_SPEC.md)

**Design only.** Everything below is an invented, hand-derived example, not an incident report, experiment, implementation, certification or performance measurement. The purpose is to make the intended semantics falsifiable before allocating engineering resources. Implementation and testing remain on hold until a signed engagement and explicit approval.

## 1. One case, several clocks (TRACE)

Use a common time unit of one second from an arbitrary origin. A source clock reports a reading $s_i$; the true time variable is $t_i=s_i+\delta_{q(i)}$, where $q(i)$ is its clock epoch. For this example the offset is constant within each epoch.

| Observation | Source clock | Raw reading | Admissible offset | True-time interval |
| --- | --- | ---: | --- | --- |
| A1, successful authentication | A | 10 | $[-2,-1]$ | $[8,9]$ |
| A2, session event | A | 14 | same offset | $[12,13]$ |
| B1, privilege change | B | 7 | $[4,5]$ | $[11,12]$ |
| C1, network event | C | 14 | $[-3,0]$ | $[11,14]$ |

These constraints give $t_{A2}-t_{A1}=4$ exactly, not merely the interval $[3,5]$ obtained by forgetting their shared offset. Also $2\le t_{B1}-t_{A1}\le4$, although the raw B reading is smaller. Finally $-1\le t_{C1}-t_{B1}\le3$: either order and a tie are possible. These conclusions assume the clock bounds hold. The bounds are not a claim about sensor accuracy outside those epochs.

### The exact constraint problem

Encode each bound $t_j-t_i\le c$ as a directed edge $i\to j$ of weight $c$; encode a lower bound by reversing the edge and negating the constant. Include a distinguished origin, and eliminate shared constant offsets by equalities to a reference event in the epoch (or explicitly represent a clock offset variable). Clock drift requires a separately justified model; do not silently treat it as a constant offset.

On a finite graph the constraints are feasible precisely when there is no negative cycle. A negative cycle sums to $0\le c_{\rm cycle}<0$, a contradiction. Conversely, attach a super-source with zero-weight edges and use the finite shortest distances as a feasible potential when there is no negative cycle. To pin the origin to zero, subtract its potential from all potentials.

For a feasible graph the tight implied interval for $t_j-t_i$ is

$$[-d(j,i),\ d(i,j)],$$

where $d(u,v)$ is shortest-path distance, with absent paths giving unbounded endpoints. Path sums prove the respective inequalities. Reachable shortest-path potentials attain the finite endpoints (unreachable components can be shifted without violating incoming bounds). Equivalently, add the desired opposite inequality and use the cycle criterion to test whether it is feasible. In the integer-tick model a strict positive lag is at least one tick. A necessary match satisfies its required constraints in every feasible realization; a possible match requires at least one joint realization of all required constraints, not a separate feasible realization for each pair.

For example, consider three events with

$$t_2-t_1\ge3,\qquad t_3-t_2\ge3,\qquad t_3-t_1\le5.$$

Every single constraint is individually feasible. Together they require $6\le5$. The graph contains a cycle with weights $-3,-3,5$, sum $-1$. That is an exact contradiction witness, not a low-confidence score. Bellman–Ford suffices for feasibility and a contradiction witness in $O(VE)$ on the declared finite graph. The number of candidate entity/path bindings can grow much faster; that search has a separate budget and completeness verdict.

Even if A1 and B1 have a necessary temporal order, A1 did not necessarily cause B1. A validated case-scoped principal, host and session binding is required for the proposed two-event motif. A common username alone is insufficient. If the link is only a candidate identity hypothesis, the trace carries that hypothesis explicitly rather than converting it to a fact.

## 2. How much of the timeline was visible? (VISIBILITY)

Consider a sixty-minute half-open query window $[0,60)$. Suppose there are independently established complete exports for the requested event classes:

- A covers $[0,20)\cup[15,35)\cup[45,60)$.
- B covers $[0,30)\cup[40,60)$.

Merging A's overlap gives $[0,35)\cup[45,60)$: fifty minutes, or $5/6$ of the window. B also covers fifty minutes. A rule requiring both sources has coverage $[0,30)\cup[45,60)$, forty-five minutes or $3/4$. If and only if the sources are validated alternative observers of the same event type, an either-source requirement can use the union $[0,35)\cup[40,60)$, fifty-five minutes or $11/12$. Neither percentage is the probability of detecting malicious behavior.

Suppose zero matching records appear in A's covered intervals and zero appear in its ten-minute hole. The first observation supports zero matches within the declared complete scope; the second says nothing about the actual count in the hole. If a complete export for the hole is acquired tomorrow, today's immutable as-of result stays partial. A new snapshot can change the answer. A heartbeat or the existence of a timestamp does not, by itself, establish completeness.

## 3. A separate ruler for an unusual event (BASELINE / SCAN AGAINST)

Start with a cohort of compatible events, a pinned historical interval and a distinct calibration interval. Freeze feature units, clock/coverage policies, cohort selection, normalization and fitted parameters before examining the evaluation observations.

### Exposure-aware counts

Twenty events in two hundred verified minutes give the illustrative rate $\widehat\lambda=0.1$ per minute. Four events in ten new verified minutes have reference mean $\mu=1$. The Poisson deviance against a fitted count for that interval is

$$D(n,\mu)=2[n\log(n/\mu)-(n-\mu)].$$

Thus $D(4,1)=2(4\log4-3)\approx5.09$. This is a score, not a probability of an attack or a calibrated tail probability. Use the continuous convention $0\log0=0$ for an observed zero. An unknown exposure, invalid zero expectation, incompatible event class or ambiguous count cannot be silently substituted into the formula.

For a continuous field, consider historical values $(9,10,10,10,11)$, median $10$, MAD $0$. A registered scale floor of one in the field's units makes $|14-10|/1=4$ a defined robust score. Without a justified floor or different estimator a zero MAD is a refusal, not infinite evidence of maliciousness.

### Why joint geometry can matter

Suppose two standardized features have a historical covariance

$$\Sigma=\begin{pmatrix}1&0.9\\0.9&1\end{pmatrix}.$$

The vectors $x=(1,-1)^T$ and $y=(1,1)^T$ each have marginal absolute z-scores $(1,1)$. An independent-feature squared distance gives both score $2$. The joint Mahalanobis score $v^T\Sigma^{-1}v$ is different: the two principal variances are $0.1$ and $1.9$, so the scores are $20$ and $20/19$, respectively. The former violates the historical relationship even though neither feature is extreme on its own.

This is a model of why correlated changes can be worth investigating; it is not a measured improvement over a classical detector. Covariance estimation, singularity, sample size, conditioning, robust alternatives and shrinkage must be handled explicitly. An optional regularization $\Sigma+\lambda I$ is a different ruler and must be pinned as part of the reference. Changing units requires transforming both features and their covariance; blindly reusing the old covariance can change the verdict.

### Calibration is not attribution

For a fixed score function and $m$ independent-of-fitting calibration scores $s_1,\ldots,s_m$, use the upper-tail rank

$$p(v)=\frac{1+\#\{i:s_i\ge s(v)\}}{m+1}.$$

With exchangeability of the calibration and test scores, this rank is conservative with ties. For nine scores $(0.2,0.5,0.9,1,1.5,2,3,4,5)$, a new score of six yields $p=1/10$, not zero. A score of three yields $p=4/10$. This calibration cannot reach $0.05$ with nine records. Time dependence, repeated windows, contaminated references and adaptive selection can invalidate the exchangeability argument. Do not label either example as a measured false-positive rate or a posterior probability of compromise.

## 4. The same actions, a different episode (temporal HUNT)

Use normalized action/role tokens and independently validate entity bindings. For a definite-order sequence $x_1,\dots,x_n$ of one-hot action vectors, define

$$c=\sum_i x_i,\qquad P=\sum_{i<j}x_i x_j^T,\qquad A=P-P^T.$$

The row of $P$ indicates the earlier token and its column the later token, counting all ordered pairs (not only adjacent steps). For the first two sequences in the table the marginal counts cannot distinguish them but the pair feature can:

| Sequence | $c_A,c_B$ | $P_{AA},P_{BB}$ | $P_{AB},P_{BA}$ | Number of $ABA$ subsequences |
| --- | --- | --- | --- | ---: |
| ABA | 2,1 | 1,0 | 1,1 | 1 |
| AAB | 2,1 | 1,0 | 2,0 | 0 |
| ABBA | 2,2 | 1,1 | 2,2 | 2 |
| BAAB | 2,2 | 1,1 | 2,2 | 0 |

The last two are an exact collision even with the full pair tensor. A geometric shortlist cannot replace a motif verifier. In a streaming implementation start with $c=0,P=0$ and for each token $x$ update $P\leftarrow P+c x^T$ before $c\leftarrow c+x$. This takes one pass for a fixed finite vocabulary; storage is quadratic in vocabulary size if dense. Reversing a definite sequence transposes $P$. Consistently renaming entities while preserving the declared roles gives the same token sequence. A monotone change of time preserves definite order but need not preserve dwell times or time-bound predicates.

A possible partial-order version only increments pairs whose order is necessary under the feasible clock constraints and records the number of unresolved pairs. It cannot claim to be the signature of an actual total order.

The exact verifier has a separate job. A successful authentication followed by a privilege change, for the same validated principal, host and session and a lag in $[1,900]$ seconds, is one illustrative pattern. The clock example in Section 1 establishes the lag requirement for A1/B1, but only if the other typed requirements are actually supported. A verified motif still does not establish malicious intent. A missing privilege-change record is not evidence of the absence of that event unless the appropriate event-class and source coverage is established. When budget exhaustion leaves candidates unchecked, return an incomplete search status, not an exhaustive no-match statement.

The planned evaluation therefore distinguishes candidate recall at fixed shortlist size, verifier correctness on known candidates, and end-to-end detection at a fixed review budget. A ranker that misses a real candidate has failed discovery even if its verifier has perfect conditional accuracy. A ranker accepting both collision sequences as the same exact motif has failed verification.

## 5. Three reports that cannot all be right (RECONCILE)

Consider clock-offset comparison records on a triangle with constraints $b-a=2\pm0.1$, $c-b=3\pm0.1$, and $c-a=9\pm0.1$ seconds. The first two require $c-a\in[4.8,5.2]$, disjoint from $[8.9,9.1]$. That is an exact inconsistent set; it does not identify a culprit.

For diagnostics only, consider a separate equal-weight least-squares problem over the centers, anchoring $a=0$. The residual vector and objective are

$$e=(b-2,c-b-3,c-9)^T,\qquad E=e^Te.$$

Setting the two derivatives to zero gives

$$\begin{pmatrix}2&-1\\-1&2\end{pmatrix}\begin{pmatrix}b\\c\end{pmatrix}=\begin{pmatrix}-1\\12\end{pmatrix}.$$

The minimizer is $b=10/3,c=23/3$, residuals $(4/3,4/3,-4/3)$, objective $16/3$. This solution distributes the mismatch; it does not repair any source claim. With no anchor the addition of a common offset leaves the objective untouched. That nullspace is a mathematical statement of what the observations cannot identify, not an opportunity to invent another measurement.

For heterogeneous measurements, replace each scalar difference with $R_{u,e}x_u-R_{v,e}x_v$, where the two maps explicitly land in the same comparison space. Stack the maps in $D$ and use declared positive semidefinite weights in $W$. With observed variables fixed, solve the normal equation

$$L_{mm}x_m=-L_{mo}x_o,\qquad L=D^TWD.$$

Uniqueness on the free variables follows exactly when $W^{1/2}D_m$ has full column rank. Without it, report the unidentified directions. A tiny residual does not certify exact consistency; trusted interval/equality constraints have their own verifier.

If coordinate changes $x'_v=S_vx_v$ and $e'_e=T_e e_e$ are invertible, the transformed comparison maps and weights are

$$R'_{v,e}=T_e R_{v,e}S_v^{-1},\qquad W'_e=T_e^{-T} W_e T_e^{-1}.$$

Then $e_e'^T W'_e e'_e=e_e^T W_e e_e$. This proves invariance of the declared diagnostic objective, not equivalence of real sensors. A firewall reporting payload bytes and an endpoint reporting total transport bytes do not have an automatic equality map. Shared definitions, scope, windows and units must be established before using them as restrictions.

## 6. Same histogram, different chronology (REGIME)

Use one unit of verified exposure per window. Let the predeclared Poisson baseline and alternative be $\lambda_0=2$ and $\lambda_1=8$. The one-sided cumulative score is

$$\ell_j=n_j\log4-6,\qquad C_j=\max(0,C_{j-1}+\ell_j),\qquad C_0=0.$$

For a window of two events, $\ell_j\approx-3.227$; for eight it is $\approx5.090$. Consider the count sequences $(2,2,2,8,8,8)$ and $(2,8,2,8,2,8)$. Both have exactly the same histogram. At the illustrative threshold ten, the first crosses on window five ($2(8\log4-6)\approx10.181$) while the second never crosses (maximum $28\log4-30\approx8.816$). This is a calculation using already fixed rates and threshold, not a claim about detection delay or calibration on operational logs.

Missing exposure interrupts the evidence sequence; it does not supply a zero-count observation. Planned shifts, backups, workload periodicity and collector/source changes are competing explanations to preserve. A candidate boundary is not a recovered attack commencement time.

## 7. The case result must retain the separate answers

The proposed workflow is:

1. Pin authorized evidence and its snapshot, normalize with typed provenance, and establish coverage.
2. Use exact constraints and candidate identity edges to construct a TRACE, retaining conflicts and alternative paths.
3. Rank unusual observations against a frozen BASELINE or locate candidate changes with REGIME. Separately use temporal HUNT to discover and verify candidate episodes.
4. Check cross-source compatibility with RECONCILE; add revision-pinned CVE and asset-inventory context through a documented join where applicable.
5. Return the observation IDs, verified constraints, hypothesis IDs, ranking features, coverage obligations and contradictions. A source record, candidate score, explicit logical conclusion and missing-evidence limitation must remain distinguishable in the receipt.

An example of the intended output is a verified authentication-to-privilege-change **pattern**, a merely possible later network link, and an incomplete network coverage interval. It should not be compressed into a probability of compromise. The analyst can investigate the possible link, ask for the missing export, examine alternatives and cite the actual witnesses. Nothing in this model authorizes action on an endpoint, account or clinical service.

## 8. Planted verification targets for later implementation

| Mechanism | Expected behavior from this model | Mechanism-removal control |
| --- | --- | --- |
| Shared clock epoch | A2-A1 exactly 4; B1-A1 in $[2,4]$ | Replacing the shared offset by independent intervals loses the exact difference. |
| Joint constraints | Three-constraint timeline infeasible | Checking single constraints independently misses the contradiction. |
| Coverage union | A: $5/6$; both: $3/4$; valid either: $11/12$ | Summing overlapping intervals overcounts exposure. |
| Joint reference | Scores 20 and $20/19$ | Identity covariance gives two equal scores. |
| Calibration | Nine scores cannot yield rank below $1/10$ | Omitting the additive one fabricates a zero tail rank. |
| Ordered ranker | ABA/AAB separate; ABBA/BAAB collide | Histogram alone fails first pair; pair tensor alone fails second. |
| Exact reconciliation | Clock triangle infeasible | Least squares by itself returns a fit despite the contradiction. |
| Anchor/coordinate semantics | Common-offset nullspace; invariant transformed energy | Removing anchors loses identifiability; stale weights can change the score. |
| Chronology | Sustained sequence crosses at five; alternating does not | Sorting counts before change detection erases the distinction. |

These are exact or algebraically specified design targets, to be supplemented with independent references and preregistered evaluation data if implementation is approved. They are not test execution receipts. No new incident data, code, experiments, infrastructure or services are required to review the two design documents.
