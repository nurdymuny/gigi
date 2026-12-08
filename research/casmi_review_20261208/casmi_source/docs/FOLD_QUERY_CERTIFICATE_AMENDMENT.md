# Query-preserving folds: amendment before the first real-data fold fit

The user's clarification points to
https://www.davisgeometric.com/notebook/good-will-hunting-graph-fold .
That example is an equitable quotient with AP=PB and a compatible requested
measurement, not a correlation-based rotation. The existing shared/contrast
module is therefore a reversible coordinate preparation, not by itself a
dimension-reducing quotient. Its tests and role remain useful, but its status
must not be presented as an exact equivalence certificate for noisy correlations.

## The computation determines the quotient

For the CASMI correction model, s_i = beta*b_i + x_i^T a. Within each query,
rows with exactly identical (b_i,x_i) give the same score for every beta and a.
They may share one computational representative. Require exact numerical input
equality; no correlation threshold, rounding or approximate-neighbour rule
certifies this reduction. Keep each member's candidate identity and inverse
mapping. Different rows remain distinct even if very close.

For a representative g with m_g original candidates, the listwise denominator
is sum_g m_g exp(s_g), or logsumexp(s_g+log(m_g)). The positive candidate's
numerator remains exp(s_positive), not m_positive exp(s_positive). Dropping
multiplicity or counting an entire answer-containing group as a correct
candidate changes the question and is forbidden. Lift scores back to all
original candidate IDs before the original deterministic tie-break and MRR.

Training column RMS also uses multiplicity so it remains the same statistic as
before grouping. Calibration and correction gradients use the weighted quotient.
The quotient's certificate records exact row/offset equality, group sizes and
the inverse lift. This certifies the declared linear score family, listwise
loss and lifted ranking, not arbitrary identity-dependent models.

Apply this exact quotient during refitting to both raw and folded methods under
the same rules. It can reduce repeated computation, not improve accuracy by
changing the loss. Cases with no equal rows simply keep the original rows.
Reconstruction of the prepared shared/contrast coordinates remains separately
checked; useful contrasts cannot disappear just because correlation is high.

The live subset proposals retain the exact augmented-QR adapter. The original
fold CV, budget, penalty, acceptance and sealed-holdout rules are unchanged.
Freeze this amendment with implementation hashes before the first fold score.

## New gates

- Grouped loss and gradient equal their ungrouped counterparts, including an
  answer that shares its representative with an incorrect candidate.
- Removing multiplicity causes an assertion failure.
- Replacing exact equality with rounded equality merges a near-but-distinct
  contrast and must fail the equality/certificate gate.
- Removing the inverse lift changes candidate identities/rank positions and
  must fail a ranking gate; a group-level answer is never substituted.
- The four-node notebook graph preserves 1-to-3 walk counts through its
  equitable quotient; requesting arrivals specifically at node 1 is refused.
  This is a structural certificate fixture, not evidence of chemical accuracy.

Any speed claim needs a separate measured comparison including construction and
certificate costs. This experiment reports actual row reductions and preserves
scores; it makes no speedup claim solely from fewer representatives.
