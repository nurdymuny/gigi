# Can short walks tell me which sectors will fail?

December 19, 2026 | Research note for review

## 1. What I wanted to predict

The preceding experiments certified the failure of the Ramanujan bound
when I conjugate one inverse pair of generators relative to the other
generators. I can preserve the conjugacy class of each generator and the
trace of every irreducible block, yet change the extreme eigenvalue.
After locating the violations in their irreducible representations, I
wanted to see how much of that information I could recover from a
short walk.

I registered the new experiment at
[`79a35b2cd2d779ee80010fe9f8b935ba34c4fc6d`](https://github.com/nurdymuny/gigi/commit/79a35b2cd2d779ee80010fe9f8b935ba34c4fc6d).
The complete prediction receipt, including numerical score thresholds,
concrete held-out generator sets and every predicted label, was committed
and pushed at
[`7b2e168ad9594765513fcb31af6bb0049486c3f1`](https://github.com/nurdymuny/gigi/commit/7b2e168ad9594765513fcb31af6bb0049486c3f1)
**before** the held-out outcome calculation. Its SHA256 is
407d4e7eafc603d53c3310f04c55a1a8d80065c7d7921d5956038804acef6d45.
The development data, thresholds and selection are retained in the
receipts. No threshold or case selection was changed after that freeze.

The development graph was the already studied LPS graph (p,q)=(5,13).
The completely new test graph was (p,q)=(5,17), a bipartite degree-six
Cayley graph on PGL(2,F_17), with 4,896 vertices. The earlier (13,17)
graph is on PSL(2,F_17), has degree fourteen and was not used for fitting.
In both degree-six graphs the nontrivial bound is 2 sqrt(5). The
construction is that in A. Lubotzky, R. Phillips and P. Sarnak,
*Ramanujan graphs*, Combinatorica 8 (1988), 261-277,
[DOI 10.1007/BF02126799](https://doi.org/10.1007/BF02126799), equation (2.1)
and Theorem 4.1.

## 2. The mixed words

Write the generator set as S=R union U, where R comprises the four
retained generators and U the inverse pair being replaced. For an
irreducible unitary representation rho, the adjacency block is

    B = B_R + B_U, with B_R=sum_[s in R] rho(s), B_U=sum_[s in U] rho(s).

The new U is conjugate to the old U by a common group element. Therefore
B_U is replaced by a similar matrix, while B_R is unchanged. Pure
powers of either part preserve trace. Mixed products do not have to.
For l >= 1, and a conjugacy class K, define

    W_mix(l,K) = W_S(l,K) - W_R(l,K) - W_U(l,K).

The right side counts exactly the words using at least one generator
from each part. At l=0 there is no mixed word; the empty word is counted
in each pure sum, so I handle it separately. All mixed counts are
nonnegative and their total at length l >= 1 is 6^l-4^l-2^l.

The trace identity from the sector study then gives

    tr(B_new^l)-tr(B_old^l)
      = sum_K [W_mix,new(l,K)-W_mix,old(l,K)] chi_rho(K).

The pure class histograms cancel exactly at every length: words composed
exclusively of the new inverse pair are simultaneous conjugates of
words in the old pair. In degree two the same identity becomes

    tr(B_new^2)-tr(B_old^2) = 2 tr(B_R (B_U,new-B_U,old)).

The predictor does not presume that the trace of one generator or a
single mixed product is enough. It uses a short collection of moments
whose changes are all attributable to the mixed words.

**Exact test M0.** Count the full, retained and pair words by class
through length ten, including length zero. I use the native GIGI
BigUint propagation with the existing private class-aggregation
extension. The original walk module remains byte-identical
(SHA256 d3468783468fab600f2e524a6681eea941d2d673e3e3ca5d3672465342a4b824).
The independent implementation uses right rather than left
multiplication and Python integers. All 10,725 short class/length
counts across development and holdout agree, the pure histograms
remain unchanged, and every tested trace difference equals its mixed
character sum. The full-conjugation control preserves the short
histograms, every moment and every feature exactly. The extension is
a private adapter, not a claim of a deployed GIGI verb.

## 3. A bound from six moments

Let y_i=lambda_i^2 where lambda_i are the eigenvalues of one irreducible
Hermitian adjacency block. Let m_j=sum_i y_i^j=tr(B^(2j)), including
m_0=dim(rho). The short walks provide m_0,...,m_5, since the last moment
uses words of length ten. Form the two 3 by 3 matrices

    H0[i,j] = m_(i+j),
    H1[i,j] = m_(i+j+1),   i,j=0,1,2.

For coefficients v=(v_0,v_1,v_2) and p(y)=v_0+v_1*y+v_2*y^2,

    v^T H0 v = sum_i p(y_i)^2,
    v^T H1 v = sum_i y_i p(y_i)^2.

Consequently

    L = max_[v^T H0 v>0] (v^T H1 v)/(v^T H0 v)

is a lower bound on max_i y_i, since every such quotient is a
nonnegative weighted average of the squared eigenvalues. Even if H0
is singular its kernel lies in the kernel of H1, because p then
vanishes on all y_i. Thus u H0-H1 is positive semidefinite if and
only if u >= L. This provides a way to compute an enclosure for L
without computing the full block spectrum.

I use the seven nonempty principal minors to decide positive
semidefiniteness exactly in each real algebraic embedding. They are
polynomials in u. Let Q=2^20 and a=ceil(Q L). Integer bisection of
the exact PSD test gives a fixed quantization of the estimate.

The primary score A measures change from the corresponding original
LPS sector against its lower-estimate margin:

    A = (a_variant-a_baseline)/(20Q-a_baseline).

The denominator is positive in every scored case. This is a margin
computed from the moment lower estimate, not the actual spectral
margin. It is not a theorem that A exceeding a learned cutoff implies
a violation.

I compare it with three fixed alternatives:

- B = a_variant/Q (the absolute moment-pencil estimate);
- C = ceil(Q*m_5/m_4)/Q (high-order moment ratio, zero if m_4=0);
- E = ceil(Q*m_1/m_0)/Q (the ordinary mean squared eigenvalue).

All use exact arithmetic and at most the same short-word budget.
Each receives its own one-dimensional cutoff chosen on development
only: among the observed feature values and max+1, maximize balanced
accuracy and choose the greatest threshold on ties. No selection by
dimension, character name, or stratum. The always-safe prediction is
also retained as a simple baseline.

### A rule that is a certificate rather than a prediction

I score a second rule independently of those fitted thresholds:

- If 20 H0-H1 is not positive semidefinite, a weighted average of
  the squared eigenvalues is greater than 20. At least one squared
  eigenvalue is greater than 20, so this is a certified failure.
- If m_5 <= 20^5, each nonnegative y_i^5 <= m_5 <= 20^5, so all y_i
  are at most 20. This is a certified safe sector.
- Otherwise the rule abstains. It never turns the absence of a witness
  into a safe result.

These are sufficient conditions, not necessary ones. Their proof is
independent of the development or test data. The experiment measures
whether they are informative enough under the length-ten budget.

## 4. Freeze the predictor

To keep equivalent observations from artificially inflating a score
I identify determinant-twist orbits (same squared spectrum) and merge
selected graphs that are simultaneous inner conjugates. The previous
H-14 and H-28 are one development graph for this purpose.

The development set has 49 scored units: seven distinct selected graphs
times seven nontrivial twist orbits, of which five are failing. The
fit is intentionally small and no statistical confidence claim is
attached to it.

| Predictor | Exact learned cutoff | TP | FP | TN | FN | Balanced accuracy |
|---|---|---:|---:|---:|---:|---:|
| A: mixed change | 316896/524761 | 5 | 11 | 33 | 0 | 87.50% |
| B: absolute pencil | 19932195/1048576 | 5 | 0 | 44 | 0 | 100.00% |
| C: moment ratio | 9135299/524288 | 5 | 0 | 44 | 0 | 100.00% |
| E: mean square | 7040439/1048576 | 4 | 8 | 36 | 1 | 80.91% |

These are development scores, not held-out performance.

The held-out graph has 153 distinct conjugate candidate pairs. Excluding
the original pair and two overlaps leaves 150 connected replacements:
60 with overlap of projective fixed points (H), and 90 without (L).
The exact registered ranks give H-0, H-19, H-39, H-59 and L-0, L-29,
L-59, L-89. None of these selected graphs is an inner-conjugate
duplicate of another selected graph. The held-out symmetry decomposition
has nineteen irreducibles and nine nontrivial determinant-twist orbits.
There are therefore 72 independently scored graph/orbit observation
units, although observations on the same group are not statistically
independent. I froze their predicted labels using only the ten-step
inputs, before running the full exact outcome calculation.

## 5. Full outcome certificate

The new LPS baseline and whole-set conjugation control are both
Ramanujan with exactly 4,894 nontrivial eigenvalues inside the bound and
two trivial eigenvalues. Their maxima are about 4.308918669, and the
full-conjugation control agrees in every irreducible sector. This is
the third exact original LPS validation across the arithmetic studies.

Every one of the eight selected replacements has a violation:

| Case | Nontrivial violations | Failing twist orbits |
|---|---:|---|
| H-0 | 36 | principal 7/1 |
| H-19 | 36 | principal 7/1 |
| H-39 | 36 | principal 7/1 |
| H-59 | 70 | principal 7/1, Steinberg/twist |
| L-0 | 36 | principal 2/6 |
| L-29 | 100 | principal 4 (self-twist), cuspidal 6/3, cuspidal 7/2 |
| L-59 | 68 | principal 7/1, cuspidal 6/3 |
| L-89 | 36 | principal 3/5 |

The dimension-18 principal pair contributes 36 modes when one root
in each twisted block violates. The two dimension-16 cuspidal pairs
contribute 32 each. The self-twisted principal-4 representation has
two out-of-bound roots in its single dimension-18 block in L-29,
contributing 36. The Steinberg and its twist contribute 34 in H-59.
This is a new observed sector type compared to the development
examples, where the natural projective-line block never violated.
It illustrates why I did not fit a list of previously vulnerable
character names.

The names are independently matched to the classical PGL(2,q)
character formulas, following Rafael Plaza, *Representation Theory
Methods in Extremal Combinatorics* (2016), section 2.4 and Table 2.1.
The new PGL(2,F_17) table matches all 361 entries exactly in the common
real cyclotomic field of the order-16 split and order-18 nonsplit
tori. This naming check does not enter the predictor. The tabulated
principal and cuspidal subscripts refer to the explicit torus
generators pinned in torus-labels-17.json, local to this group.

After the prediction freeze, the earlier full-spectrum algorithm
independently certifies 10,250 identity return counts, and the sector
algorithm 7,790 class/length counts, across the ten held-out graphs.
Every full factor and multiplicity computed from the norm of the
sector polynomials agrees with the independent full-walk certificate.
The dense symmetric solver is an additional comparison, not the
certificate. No nontrivial root is on the threshold.

## 6. Held-out prediction results

There are 12 violating sector orbits and 60 safe ones among the 72
deduplicated units. The results are:

| Predictor | TP | FP | TN | FN | Sensitivity | Specificity | Balanced accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|
| A: mixed change | 11 | 12 | 48 | 1 | 91.67% | 80.00% | 85.83% |
| B: absolute pencil | 6 | 0 | 60 | 6 | 50.00% | 100.00% | 75.00% |
| C: moment ratio | 9 | 2 | 58 | 3 | 75.00% | 96.67% | 85.83% |
| E: mean square | 6 | 5 | 55 | 6 | 50.00% | 91.67% | 70.83% |
| Always safe | 0 | 0 | 60 | 12 | 0.00% | 100.00% | 50.00% |

**M1 passes:** the primary mixed-change predictor exceeds one half
and exceeds the mean-square comparator by 15 percentage points
of balanced accuracy. It has the highest recall among the frozen
predictors, but only 11 of its 23 positive predictions are true.
The moment ratio has exactly the same balanced accuracy with fewer
false alarms (2 versus 12) and more misses (3 versus 1). I cannot
claim the more elaborate score is categorically better than the
simpler moment ratio. Which is preferable depends on the cost of
a miss compared with the cost of another exact calculation.

For the absolute moment-pencil score the development fit was perfect
but it misses six of twelve failing sectors in the new group.
The zero false alarms are observed in this holdout; the learned
cutoff is **not** itself an exact sufficient condition.

The one missed violation of A is the principal-2/6 pair in L-0.
Its maximum lies in [4.49197938,4.49197939], strictly outside the
bound, and the ratio comparator catches it. No threshold was adjusted
after observing that result.

The selective mathematical rule, kept distinct from the fitted
classification, gives:

| Verdict | Number | Incorrect |
|---|---:|---:|
| Certified failure | 3 | 0 |
| Certified safe | 34 | 0 |
| Abstain | 35 | not scored as correct |

**M2 passes:** 37/72 or 51.39% coverage, no incorrect calls. Three
of the twelve failing sector orbits receive a direct witness, while
nine failing orbits remain unresolved. The three certified failures
are H-59 principal 7/1, L-29 principal 4 and L-89 principal 3/5.

**M3 passes:** the mixed-word identities, class table, pure-word
and whole-conjugation controls close exactly.

For completeness the raw 136 individual-irreducible observations
include 23 positive and 113 negative labels. The A confusion matrix
is (TP,FP,TN,FN)=(21,21,92,2); the C matrix is (17,3,110,6).
The raw selective rule makes 68 correct calls and abstains on
68. Raw labels repeat determinant-twist pairs and hence are not
the primary scoring units. Complete confusion matrices for all
three reporting units are in OUTCOMES.json.

## 7. Validation and what I learned

An additional check uses the explicit seven principal-determinant
formulas at the rational score endpoints, independently of the
pre-expanded minor polynomials used by the predictor. It checks 287
feature computations (including original controls), recomputes all
four exact development thresholds by integer balanced-accuracy
fitness, reproduces every one of the 136 frozen raw predictions,
and checks all 136 outcome keys. Every one of the 37 selective
decisions agrees with the full certificate. Both the frozen
prediction and the outcome files are preserved separately.

What I learned is not that a ten-step trace identifies the spectrum.
It does not. But preserving the mixed word information by
irreducible sector provides a way to triage a changed operator before
certifying its whole spectrum. For this held-out graph, the normalized
change score found most of the failures, while the simpler high-order
ratio made a more economical set of candidate calls. Crucially, the
mathematical certificates can distinguish a call that is proved from
one that is just a prediction.

This is one held-out group at one degree, with eight deterministically
selected changes and only twelve failing sector-orbit observations.
The test shows finite out-of-family transfer from q=13 to q=17,
not a universal guarantee or a statement about the distribution
of failures among all possible generating sets. I would use the
fitted rule to decide where to spend an exact calculation, not
to replace the final certificate. The exact selective rule has a
proof independent of this sample but its coverage at ten steps
may differ substantially elsewhere.

The next question is whether a sequential version can certify more
at a fixed total word-count budget, particularly the nine actual
failures that remained unresolved. That is a separate experiment:
fix a sequence of moment budgets and stop on a valid witness or
a declared limit; compare against a full exact spectrum on new
groups, not by adjusting the present fitted thresholds.

## 8. Reproduction and pins

The three earlier arithmetic experiment folders are available on the
research branch at commit 8194a101. The mixed registration and frozen
prediction are pushed; local outcome files and this note are awaiting
review. The code preserves the sibling directory layout. The full
outcome script verifies the prospective prediction receipt SHA and
its hashed source and feature files before scoring.

From the mixed study folder in PowerShell, first build the previous
full-walk adapter and the new private short-class adapter:

```powershell
Push-Location ../lps-arithmetic-study-20261219/engine
cargo build --offline --release --locked
Pop-Location
Push-Location engine
cargo build --offline --release --locked
Pop-Location
```

The original prospective command was `python -B predict.py`.
It refuses to overwrite an existing PREDICTION.json. For replay of the
already frozen study, preserve the original receipt; the complete
class inputs and features are archived. Run:

```powershell
python -B outcomes.py 7b2e168ad9594765513fcb31af6bb0049486c3f1
python -B torus_labels.py
python -B validate.py
```

The outcome script uses the preceding independent full-walk certificate
implementation and the class-algebra sector certificate with the
PGL/PSL branch generalized by the determinant square class. The
prediction stage only uses lengths 0--10; the later outcome stage uses
the full length-40 sector walks and length-1024 identity walks.
Receipts include the raw class counts, class tables, concrete
generators, complete frozen predictions, full and sector polynomials,
outcomes, validation, and standard torus names. No global L-function
or Riemann hypothesis result is claimed.
