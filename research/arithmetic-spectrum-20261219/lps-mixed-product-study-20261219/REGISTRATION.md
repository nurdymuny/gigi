# Mixed generator products: a held-out sector prediction study

December 19, 2026 | Prospective registration

The preceding three experiments and the exact irreducible-sector
certificates are archived on research/arithmetic-spectrum at commit
8194a1015455812a697eaf93ce0d1de50fac5dd8. The question here is whether
short character-weighted walks can predict which irreducible sectors
will violate the Ramanujan bound when one inverse pair is conjugated
relative to the other generators. No larger arithmetic or L-function
claim is proposed.

## Inputs and holdout

Development uses the eight previously scored (p,q)=(5,13) replacements,
plus the original LPS graph for baseline features. Use the earlier exact
sector labels as development outcomes. Deduplicate H-14/H-28 by common
conjugation, retaining the first lexicographic case. More generally,
use the canonical lexicographically least simultaneous inner-conjugate
generator set as the duplicate key, inside each graph family.

Hold out the new LPS graph (p,q)=(5,17). Both primes are 1 mod 4, and
5 is nonsquare modulo 17, so the graph is on PGL(2,F_17), 4896 vertices,
degree six, bipartite. The earlier PSL(2,F_17) baseline had p=13;
it is not this graph, and neither its graph nor its spectrum enters
the fitting. No full spectrum of the new graph or replacements has
been inspected before registration. Reference for construction:
Lubotzky, Phillips and Sarnak, Ramanujan graphs, Combinatorica 8 (1988),
261-277, equation (2.1) and Theorem 4.1, DOI 10.1007/BF02126799.

For the held-out graph enumerate the LPS generators exactly, remove the
first sorted inverse pair, retain four generators. Enumerate all
conjugate replacement pairs in the group, excluding identity, overlaps,
the unchanged pair, and disconnected resulting graphs. Use the exact
same two strata H/L as before (overlap versus no overlap of projective-line
fixed points with the retained generators). Within each stratum sort and
select ranks floor(j*(n-1)/3), j=0,1,2,3, deduplicating ranks if needed.
Keep all selected cases; no replacement on the basis of labels.
Also compute the whole-generator conjugation control from the
lexicographically first element yielding a changed set. This control is
not used as a training or test observation.

Scored units are **nontrivial determinant-twist orbits of irreducibles**,
since squared block spectra are identical within each such orbit.
Use the lexicographically least exact central-factor/root label as
representative. Count each simultaneously conjugate graph only once,
retaining the least case name. Report the complete raw case labels and
deduplication map as well. One held-out graph family is not a population
of independent graphs.

## Mixed words, exact low-order information

Write S=R union U where R denotes the retained four generators and U
the replaced inverse pair. In an irreducible unitary representation
write B=B_R+B_U. Only U is conjugated, so pure U words have the same
conjugacy-class histogram after this change, while pure R words stay
fixed. For l>=1, let

    W_mix(l,K) = W_S(l,K) - W_R(l,K) - W_U(l,K).

This counts the words that use at least one generator from each part.
Handle l=0 separately (zero mixed words). Thus every difference in
tr(B^l) between a variant and its baseline is exactly the character
sum of the mixed histogram difference. In particular,

    tr(B_new^2)-tr(B_old^2)
      = 2 tr(B_R (B_U_new-B_U_old)).

**M0.** Using the private GIGI native BigUint walk adapter and independent
Python integer right-multiplication replay, count all full, pure R and
pure U words by class through length **10** inclusive on all development
and held-out cases and the held-out control. Require exact agreement,
total degree^l, nonnegative mixed counts, unchanged pure histograms, and
identical first character moments under a relative change. Check old
development short counts against the saved class walk receipts.
Compare the mixed character trace changes exactly for every sector.
The new group character table is constructed and verified by the prior
center algebra method, with the actual PGL class count q+2=19, dimension
sum and twist checks. This is group data, not a spectral label.

## Predefined features, before seeing held-out spectra

For one nontrivial block let m_j=tr(B^(2j)), j=0,...,5. Only walks
through length 10 may be used. Let y_i be its squared eigenvalues, with
m_0 the block dimension and y_i in [0,36]. Define 3x3 Hankel moment
matrices H0[i,j]=m_(i+j), H1[i,j]=m_(i+j+1), i,j=0,1,2.

For a vector v, v^T H0 v=sum_i p(y_i)^2 and v^T H1 v=sum_i y_i p(y_i)^2
with p of degree <=2. Therefore

    L = max_[v^T H0 v>0] v^T H1 v / v^T H0 v <= max_i y_i.

Equivalently, u H0-H1 is positive semidefinite iff u >= L
(including the singular H0 case because its kernel also lies in
ker H1). Verify PSD using all seven nonempty principal minors of
the 3x3 symmetric matrix at the selected exact field embedding.
This avoids any floating eigensolve in the prediction stage.

Let Q=2^20. Compute the smallest integer a in [0,36Q] such that
(a/Q) H0-H1 is PSD, found by integer bisection (a/Q = ceil(Q L)/Q).
The primary **mixed-change score A** is the exact rational

    D = (a_variant-a_baseline)/(20 Q-a_baseline).

The denominator must be positive; otherwise the mixed-change score is
unresolved, reported separately and not fitted on that unit. This is
a change normalized by the baseline lower-estimate margin to the
threshold, not the true spectral margin. It uses only low-order moments
for both graphs. Score B is the absolute a_variant/Q, with same moment
budget. Two comparators: score C = ceil(Q*m_5/m_4)/Q (zero if m_4=0),
and score E=ceil(Q*m_1/m_0)/Q. Compute the needed ceiling by exact
algebraic coefficient signs, not float. All scores are fixed
functions, not a search over features.

For each score independently, fit one threshold t using the
deduplicated development labels. Candidate thresholds are all distinct
development score values and max+1. Predict violation when score >= t.
Maximize balanced accuracy (mean sensitivity and specificity), with ties
resolved by the greatest threshold. Use exact rational arithmetic.
No fitting by group, stratum, dimension or individual character.
Freeze and report every threshold and every held-out prediction,
including the always-safe comparator, before the outcome run.

## A separate, mathematically certified selective rule

This is not a fitted decision. At the physical squared threshold 20,
if 20H0-H1 is not PSD, then there exists a polynomial-weighted average
of y_i exceeding 20; at least one y_i exceeds 20. If m_5<=20^5, then
each nonnegative y_i^5<=m_5<=20^5, so all y_i<=20. Otherwise abstain.
Check that both decisions never occur simultaneously. The labels
'certified fail', 'certified safe' and 'unresolved' are scored
separately from the learned binary predictors; abstention is neither
a correct prediction nor a wrong prediction.

**M1.** On the complete deduplicated held-out sample, the primary
mixed-change predictor has balanced accuracy > 1/2, and strictly
exceeds the mean-square comparator E. Report A/B/C/E separately
(B is the absolute moment-pencil score; A denotes the mixed-change
classification). **M2.** The certified selective rule makes no
incorrect calls under the independent full-sector certificate; report
coverage, failures caught, safe decisions and abstentions. **M3.**
The pure/mixed identities and the full-conjugation control pass
exactly. The full-conjugation control must reproduce every short
class histogram and feature of the baseline. If no held-out positives
or negatives exist, balanced accuracy is undefined and M1 is
unscorable; do not replace the heldout. If predictor scores or
certificate decisions coincide, keep the ties.

## Freeze, then outcomes

First push this registration to the existing research branch. Fit
development thresholds, generate the held-out list and compute short
walks only. Write and push a SHA256 commitment and complete prediction
receipt with thresholds, concrete input matrices, row keys, scores and
binary and selective calls, plus source hashes. Do not construct full
block polynomials, use an eigensolver or evaluate any held-out full
spectrum before that freeze. The known baseline theorem is not a
numeric input to fitting. The held-out full spectrum is then computed
using the previous complete character/sector method through length
40 and its independent full walk/polynomial certificate, with exact
threshold and multiplicity comparisons. Baseline must reproduce LPS;
control must reproduce the baseline in each sector. Reuse certified
block maxima solely for final scoring and diagnostics.

Report complete confusion matrices, sensitivity, specificity,
balanced accuracy and selective coverage, with both raw and
deduplicated sample counts. No posterior threshold changes, new
candidate generation, longer feature walks, or omission of misses.
