# Sequential sector certification with polynomial witnesses

December 19, 2026 | Prospective, bounded study

The exact irreducible and mixed-product studies, including the latter's
frozen held-out predictions and validation, are archived at
b7dbad701f75fc07220d66751b701504215d1452. The present question is
how much exact spectral work can be avoided by sequential moment
certificates. It is the last planned stage of this finite teaching
study; I will not tune or start another larger graph from its results.

## Fresh held-out graph and fixed selection

Use LPS (p,q)=(5,29), not either previously tested degree-six graph.
The Legendre symbol (5/29)=+1, so the graph is on PSL(2,F_29), with
12,180 vertices, degree six, connected and nonbipartite. The degree
and physical squared Ramanujan threshold T=20 are unchanged. This
square-class branch is a stronger out-of-family test than another
PGL graph. The original LPS definition and theorem are in Lubotzky,
Phillips and Sarnak, Combinatorica 8 (1988), 261-277,
DOI 10.1007/BF02126799, equation (2.1), Theorem 4.1.

Use the original quaternion matrices and canonical group coordinates
from the preceding registrations. Fix the first lexicographic inverse
pair and retain the other four generators. Enumerate its conjugates
by all elements of this PSL group, excluding original pair, identity,
overlap or repeated elements. Before any walk counts divide the
structurally eligible replacements into the same H/L fixed-point
strata; sort and select indices floor(j*(n-1)/2), j=0,1,2, in each
stratum (deduplicate ranks if necessary). Check connectivity of those
selected graphs afterwards. A disconnected selected case is refused
and reported, not replaced. This intentionally avoids screening every
unselected graph. Keep all six selected cases, baseline, and the
whole-set conjugation control given by the first group element changing
the set. Deduplicate scored graphs under simultaneous inner conjugation
by exact canonical keys, retaining lexicographically first case.
PSL has no nontrivial determinant character, so score each nontrivial
irreducible of each retained graph separately.

## Fixed budgets and certificates

Word lengths **4, 6, 10, 14, 20, 28, 40, 60** form the only
allowed decision ladder. At length b use only m_j=tr(B^(2j)) for
j<=floor(b/2). No fitted threshold is changed; the exact squared
threshold is T=20 for every sector. Predictions from the prior
four frozen cutoffs may be reported as a secondary length-ten
comparison but must not decide a certificate. No retraining.

All irreducible characters are derived exactly by the same class-algebra
construction, verification of dimensions and orthogonality. The PSL
case is expected to have 17 irreducibles, maximum degree 30. Refuse
if a block dimension exceeds 30 or a character embedding cannot be
resolved. Construct the full sector polynomials only after the early
decision ledger (length<=40) is frozen and pushed. Use exact BigUint
GIGI class walks through length 40 first, then 60 for the outcome;
verify the first 41 rows bytewise in class values. Independent
Python right multiplication must agree with every GIGI class count
and selected individual target counts, as before. Short prefixes
are used only up to the registered budget; no later moment is used
in an early decision. Both methods see identical data. The adapter
may compute a single prefix per graph; do not equate the sum of
sector stopping budgets with actual graph-propagation wall time.

Write k=floor(b/2), and r=floor((k-1)/2).

**Baseline rule P.** The localizing matrix
K[i,j]=T m_(i+j)-m_(i+j+1), 0<=i,j<=r, is PSD if no squared
eigenvalue exceeds T. If it is not PSD, certify failure. If
m_k<=T^k, certify safe. Otherwise abstain at this budget.
Evaluate PSD by exact symmetric elimination in the algebraic
field, including zero pivots. When a negative direction is found,
the mathematical implication is a strict violation, not a prediction.

**Enhanced rule W.** Use the same fail and raw safe tests. In addition,
try the following polynomial witness from m_0,...,m_(2s), where
s=floor(k/2). Write H[i,j]=m_(i+j), 0<=i,j<=s and
z=(1,T,...,T^s)^T.

If H is positive definite, solve H u=z exactly. The normalized
polynomial p(y)=sum_i u_i y^i/(z^T u) has p(T)=1 and minimizes
sum_lambda p(lambda^2)^2 among polynomials of this degree satisfying
that normalization. This follows by Cauchy--Schwarz in the H norm
or completing the square. The achieved sum is 1/(z^T u).
Require all nonconstant coefficients of p(T+x) to be nonnegative
at the exact real character embedding and at least one to be
strictly positive. Then p(T+x)>1 for every x>0, so each violating
root contributes more than one to the sum of squares. If the exact
sum is <=1, **certify safe**. If the positivity check fails or the
sum is too large, abstain. The minimizer itself is not assumed to
meet the positivity condition.

If H is singular, find the first rank-loss index j<=s by leading
principal elimination. Solve for a monic degree-j polynomial h
orthogonal to the preceding powers. Explicitly verify
tr(h(B^2)^2)=sum_{a,b} h_a h_b m_(a+b)=0. The preceding Hankel
matrix must be positive definite. Therefore h annihilates all squared
eigenvalues, and the degree is exactly their number of distinct
values. Use exact shifted real-root signs of h to certify failure
or safe. No assumed flatness. Record this as rank-closure, not the
polynomial safe witness. If a linear solve or sign proof fails,
leave the sector unresolved until another registered budget.

Both P and W retain the earliest valid call. As a common fallback,
if a sector has enough moments (b>=2 dim rho), reconstruct the
full squared-block characteristic polynomial by Newton identities
and count threshold roots. Do not credit this fallback as an early
moment-only decision. During the early freeze, fallback may be
recorded deferred; the final scorer uses the first eligible ladder
budget for unresolved sectors. The maximum budget 60 is sufficient
for every registered sector dimension. Compare P and W under
identical fallback and cost accounting.

The required algebraic sign tests use exact reduction modulo a
monic irreducible central factor, rational interval isolation of the
selected real embedding, and refusal for unresolved nonzero signs.
All final truth labels are from the independent complete block
certificate after the early ledger freezes. Construct the signed
and squared polynomials from the independently accumulated full
class traces and check P_signed(x)P_signed(-x) against the squared
polynomial. Verify rational field norms, total regular
multiplicities and the global even trace moments against the identity
return counts, in addition to the class-algebra checks. The group
theoretic decomposition and exact character moments give a complete
certificate without a dense eigensolver. No further long full-graph
walk replay is required for this bounded study.

## Controls and registered scoring

Before evaluating a held-out spectrum, run a planted rational control
of squared roots [9,9,16,16] at b=4. Its raw m_2=674>20^2, but
p(y)=(15y-163)/137 has p(20)=1, strictly positive slope and
sum p(y_i)^2=98/137<1. The enhanced safe rule must pass. Use also
[9,9,16,21], which must not produce a false safe witness; and
[4,4,4,4] as a rank-closure fixture. Test an indefinite symmetric
matrix with a zero diagonal pivot and nonzero off-diagonal entry:
the PSD gate must refuse it.

**Q0** Baseline LPS and common conjugation pass in every nontrivial
sector, and the control reproduces each early feature and decision.
**Q1** No incorrect early or fallback verdicts of either method.
Every unresolved sector is explicitly accounted for.
**Q2** W makes strictly more correct *moment-only* decisions than P
by word length 20; if not, report the failure. Also compare coverage
at every budget, mean and median sector stopping budget, and the
graph-level maximum stopping budget. Report incremental contributions
of polynomial safe witness and rank closure separately. Do not infer
runtime savings from the notional per-sector word budget.
**Q3** All selected cases and every root in each final block are
accounted for in the exact group decomposition, independent signed
polynomial check, norm factors, total multiplicity and summed trace.
Report prior fixed length-ten predictors separately if their
denominators are valid; they are descriptive, not certificates.

Before the full length-60 outcome run push the early ledger SHA256
and a public record of its complete case list, budget decisions and
source hashes. No final labels from length 60 may enter the early
phase. After this one graph family, summarize which results are
proved identities, certified finite checks, observed coverage and
open questions. No further graph selection, budget extension beyond
60, threshold tuning, or assertion about the Riemann hypothesis.
