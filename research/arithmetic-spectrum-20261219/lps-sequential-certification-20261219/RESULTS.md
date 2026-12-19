# Which walks are enough?

December 19, 2026 | Research note for mathematical review

## 1. The question and the stopping point

In the earlier arithmetic Cayley graph experiments I kept the individual
conjugacy classes of the generators fixed, changed one inverse pair, and
certified which irreducible symmetry sectors lost the Ramanujan bound.
Using words of length ten I could also predict most of the failures on
a held-out group, but a prediction was not always right. The distinction
that matters to me is whether I have found a reason to stop.

In this last planned experiment I ask whether the short arithmetic walks
can certify safety as well as failure, and how much longer I need to
walk when they cannot. The physical bound stays fixed. The result is a
finite study of arithmetic graph spectra, not a result about the
Riemann hypothesis.

The new registration is at
[`36d464474714f03f723ac3d771f1f637ba63c0c4`](https://github.com/nurdymuny/gigi/commit/36d464474714f03f723ac3d771f1f637ba63c0c4).
Before the length-sixty outcome calculation I pushed the exact
prefix decision ledger through length forty at
[`3c142e0b7bef156bf412293929e1505fe86a3b21`](https://github.com/nurdymuny/gigi/commit/3c142e0b7bef156bf412293929e1505fe86a3b21).
Its SHA256 is
1760e5fcf5153d6695379011b527118895906be8baa34fbb097c0ba2778edb0c.
The previous results and receipts are on the same research branch at
[`b7dbad701f75fc07220d66751b701504215d1452`](https://github.com/nurdymuny/gigi/commit/b7dbad701f75fc07220d66751b701504215d1452).

## 2. A fresh graph, same bound

I use the original Lubotzky--Phillips--Sarnak construction with
(p,q)=(5,29). Since 5 is a square modulo 29, this is the nonbipartite
PSL(2,F_29) branch, with 12,180 vertices and degree six. It is a
different group from the development PGL(2,F_13) and the previous
held-out PGL(2,F_17). There is one trivial eigenvalue +6 and the
physical nontrivial bound is still |lambda| <= 2 sqrt(5). In squared
coordinates y=lambda^2 the threshold is the same integer T=20.

The source is A. Lubotzky, R. Phillips and P. Sarnak, *Ramanujan graphs*,
Combinatorica 8 (1988), 261-277,
[DOI 10.1007/BF02126799](https://doi.org/10.1007/BF02126799),
equation (2.1) and Theorem 4.1.

As registered, I remove the first sorted inverse pair and enumerate its
conjugates in this PSL group without screening unselected candidates
for their spectra. Of the structurally allowed replacements, 108 have
projective fixed-point overlap with the retained generators (H), and
324 do not (L). Three fixed lexicographic ranks per stratum give
H-0, H-53, H-107, L-0, L-161 and L-323. All six selected graphs are
connected and nonbipartite. No selected case is an inner-conjugate
duplicate. This is a deterministic bounded sample, not a prevalence
study of the 432 possible changes.

The exact class algebra has seventeen individual irreducible
representations:

| Dimension | Number | Regular dimension |
|---:|---:|---:|
| 1 | 1 | 1 |
| 15 | 2 | 450 |
| 28 | 7 | 5488 |
| 29 | 1 | 841 |
| 30 | 6 | 5400 |
| Total | 17 | 12180 |

There is no determinant-sign pairing in PSL. Thus the six replacement
graphs have 96 distinct scored nontrivial sector observations, not
twist-orbit surrogates. These observations are not statistically
independent simply because their labels differ.

## 3. A finite spectral certificate from a polynomial

Let B be a finite Hermitian block, with squared eigenvalues
y_1,...,y_d >= 0, counting multiplicity. Let

    m_j = sum_i y_i^j = tr(B^(2j)).

I use the counting measure on the multiset of squared eigenvalues.
These are **unnormalized** moments; m_0=d. This detail is essential:
one outlying eigenvalue contributes one term to the trace.

For a real polynomial p, the moments determine

    tr p(B^2)^2 = sum_i p(y_i)^2.

**Polynomial exclusion certificate.** Suppose p(T)=1 and
p(T+x)>1 for all x>0. If

    tr p(B^2)^2 <= 1,

then no y_i exceeds T. For otherwise one term p(y_i)^2 would
already exceed one, contradicting the nonnegativity of all other
terms. A sufficient way to check the strict inequality beyond T is
to expand p(T+x) and show that its nonconstant coefficients are all
nonnegative and at least one is positive. More generally, for a
nonnegative trace S, the number of outliers is at most
max(0,ceil(S)-1), since every outlier contributes strictly more
than one. Only the zero-count case is used for safety in this study.

How do I find such a polynomial when I do not yet know the roots?
Use the available moments. For degree s form

    H[i,j] = m_(i+j),       z = (1,T,...,T^s)^T.

When H is positive definite, the minimizing coefficient vector c
for c^T H c subject to z^T c=1 is

    u = H^(-1) z,       c = u/(z^T u).

This follows by Cauchy--Schwarz in the H inner product, with equality
in the direction H^(-1)z. It yields the smallest sum of squares for
a polynomial of that degree normalized at T. Its value is
1/(z^T H^(-1)z). I must still check the shifted coefficient signs;
the unconstrained minimizer need not be a valid upper-tail witness.
When the sign or trace test fails, I abstain.

The analogous failure test uses the localizing matrix

    K[i,j] = T m_(i+j) - m_(i+j+1).

For v the coefficient vector of a polynomial q,

    v^T K v = sum_i (T-y_i) q(y_i)^2.

If K is not positive semidefinite, at least one of the squared
eigenvalues exceeds T. The converse at a finite budget is not
asserted: a PSD matrix does not certify safety.

Rank loss is another possible exact stopping condition. If a monic
polynomial h is recovered from a singular Hankel Gram matrix, I
check that the preceding leading Gram matrix is positive definite
and that the exactly computed sum of h(y_i)^2 is zero. Thus h
annihilates every squared eigenvalue and its degree is the number
of distinct values. I count its shifted real roots with Descartes'
rule, which is exact for real-rooted polynomials after zero roots
are accounted for. This is an exact support test, not an inference
from numerical rank. The rank-closure branch passed its planted
fixture but was not needed for the selected graph outcomes.

### What is established mathematics here?

The lower localizing test and the Christoffel variational minimizer
are established methods. For the moment-matrix support hierarchy
see Jean B. Lasserre, [Bounding the support of a measure from its
marginal moments](https://arxiv.org/abs/1011.0138), Proposition 3.2.
For the Christoffel variational formula and singular moment
matrices see E. Pauwels, M. Putinar, and J.-B. Lasserre,
[Data analysis from empirical moments and the Christoffel function](https://arxiv.org/abs/1810.08480),
equation (2), Lemma 2, and Lemma 3. Graph-walk moment bounds have
substantial prior art; in particular F. Barreras, M. Hayhoe,
H. Hassani, and V. M. Preciado, [New bounds on the spectral radius
of graphs based on the moment problem](https://arxiv.org/abs/1911.05169),
explicitly develop upper and lower spectral-radius bounds from
graph walks.

I do not claim priority for the moment method, Christoffel function,
or a general spectral-radius theorem. The particular finite result
here is an exact class-conditioned walk implementation, the
irreducible matched arithmetic perturbation study, and a registered
comparison of sequential exclusion and failure certificates on a
fresh LPS group. The one-sided polynomial test is proved directly
above with the required counting normalization and positivity
guard. Further priority claims would require a more exhaustive
literature comparison.

## 4. A worked example that can be taught

First suppose the squared roots are 9,9,16,16, and T=20. Their
second moment is 674, larger than 20^2=400. The raw moment upper
bound cannot certify safety. It does not say the block is unsafe.

The degree-one moment minimizer is

    p(y) = (15 y - 163)/137.

At y=20 its value is exactly one; its slope is positive.
The exact sum

    sum_i p(y_i)^2 = 98/137 < 1

certifies safety with those same moments. In general the method
does not need the roots printed here; they give a planted control
with a known answer. A second control with roots 9,9,16,21 does
not receive a false safe witness. The rank and zero-diagonal
indefinite controls also pass.

Now the actual 28-dimensional irreducible block F02.1 of the
H-0 replacement in PSL(2,F_29) supplies a more substantial example.
From the registered words through length ten, its exact moments
m_0 through m_5 are

    28, 164, 1812, 23618, 330980, 4827214.

The raw fifth-moment test misses: 4,827,214 > 20^5=3,200,000.
Using only m_0 through m_4 to construct the quadratic minimizer,
I obtain

    p(y) = (12057739 - 9364346 y + 710822 y^2)/109099619.

Rather than relying on a plot, shift the polynomial exactly:

    p(20+x) = 1 + (19068534 x + 710822 x^2)/109099619.

Both coefficients are positive. From the saved moments

    tr p(B^2)^2 = 89873412/109099619 < 1.

This is an exact exclusion certificate at the length-ten budget.
The baseline rule certifies that same block at length fourteen.
Its full squared characteristic polynomial, reconstructed separately
after the ledger freeze, confirms all 28 block eigenvalues pass.

For a teaching example I would begin with the four numbers, show
why the power sum alone does not answer the question, then let the
listener inspect this actual rational certificate. The point is
not to make a larger numerical estimate; it is to use the same
set of moments to pose a more discriminating question.

## 5. Fixed sequential budgets and results

The only permitted word lengths were 4, 6, 10, 14, 20, 28, 40, 60.
At each budget the baseline P uses the localizing failure witness
and the raw safe test m_k <= 20^k. Enhanced W retains those tests
and adds the polynomial exclusion and rank-closure tests. Both
methods have the same fallback: at the first ladder budget at
least twice the block dimension, reconstruct the full squared
characteristic polynomial by Newton identities. I do not count
that fallback as a short moment-only witness.

The table counts correct moment-only verdicts out of the 96
nontrivial sectors of the six selected replacements. Unresolved
sectors are abstentions, not wrong classifications. Counts were
compared with the full exact outcome after the ledger froze.

| Word length | Baseline P | Enhanced W |
|---:|---:|---:|
| 4 | 0 | 0 |
| 6 | 0 | 0 |
| 10 | 24 | 56 |
| 14 | 61 | 83 |
| 20 | 84 | 92 |
| 28 | 94 | 96 |
| 40 | 95 | 96 |
| 60 | 95 | 96 |

There are **zero incorrect verdicts** at any stage. With the common
full fallback, P also completes all 96 at length sixty.
The enhanced rule completes **every one of the 96 sectors by
length twenty-eight, without a full polynomial fallback**.
It certifies all twenty failing sectors by the localizing test,
twenty safe sectors by the raw moment test, and the remaining
fifty-six safe sectors by the new polynomial test at their
respective earliest stops. No actual case requires rank closure.

| Stopping statistic | Baseline P | Enhanced W | Full-only baseline |
|---|---:|---:|---:|
| Mean sector word budget | 16.646 | 12.813 | 57.5 |
| Median sector word budget | 14 | 10 | see individual dimensions |
| Sum of sector budgets | 1598 | 1230 | 5520 |
| Sectors resolved strictly before fallback | 95/96 | 96/96 | 0/96 |

Word budgets are a measured stopping criterion, not a wall-time
benchmark. A class-walk propagation supplies moments for all
irreducibles together, so I also report the maximum word budget
required within each graph:

| Graph | P graph maximum | W graph maximum | Full-only maximum |
|---|---:|---:|---:|
| H-0 | 28 | 28 | 60 |
| H-53 | 28 | 28 | 60 |
| H-107 | 28 | 28 | 60 |
| L-0 | 60 | 20 | 60 |
| L-161 | 28 | 14 | 60 |
| L-323 | 28 | 28 | 60 |
| Sum | 200 | 146 | 360 |

In an implementation stopping propagation at the first budget
where every sector is certified, these are the required prefix
lengths on this sample. All six graphs require at most 28 instead
of the uniform full length 60; the sum of graph-level prefixes
is 146 rather than 360. The actual audit collected length 40
before freezing and length 60 independently afterwards, so these
figures are not measured savings in runtime or hardware resources.

The original LPS graph and its whole-conjugation control complete
all sixteen nontrivial sectors with W at length twenty, versus
length sixty with P. They are controls separate from the 96 scored
perturbation observations.

## 6. Full exact truth and validation

| Graph | Nontrivial modes outside | Nontrivial modes inside | On threshold |
|---|---:|---:|---:|
| LPS (5,29) | 0 | 12179 | 0 |
| Whole-set conjugation | 0 | 12179 | 0 |
| H-0 | 104 | 12075 | 0 |
| H-53 | 104 | 12075 | 0 |
| H-107 | 148 | 12031 | 0 |
| L-0 | 56 | 12123 | 0 |
| L-161 | 84 | 12095 | 0 |
| L-323 | 142 | 12037 | 0 |

The full exact truth uses independently accumulated Python
right-multiplication class walks. The native GIGI extension,
preserving the original Rust walk primitive byte for byte,
generates the class counts from left adjacency using BigUint.
The paths agree in every class value and the older point-target
interface agrees for both selected targets. There are 5,576 checked
early class/length values and 8,296 separately checked full values
across eight graphs. The full prefixes reproduce the frozen prefix
values exactly.

For every field and real character embedding I reconstructed both
the signed and squared block polynomials from the full moments,
and verified their exact squaring relation. The norm of every
squared field polynomial agrees with the field trace's power sums.
The rational norm factors, counted with representation
multiplicity, account for every regular mode. Summing the signed
sector traces agrees with the full graph identity return count
times the group size at all 61 lengths. The rational factor counts
of the total squared spectrum, less the trivial factor, reproduce
the embedding-wise counts. I repeat each frozen polynomial or rank
certificate against the independently replayed *original prefix*
and check every early and fallback declaration against the full
sector counts. The proof does not need a dense eigensolver.

All registered obligations Q0--Q3 pass. In particular, W's 92
decisions at length 20 exceed P's 84 as registered. The six
replacement norm-factor multisets are not identical to one another;
no additional equivalence reduction is needed for exact duplicate
full spectra in this sample.

The separate read-only validation script rechecks all 128 nontrivial
sector rows (including controls), all 96 scored rows, all sixteen
coverage entries across the two methods, and the rational H-0 witness
without any algebraic interval operations.

As a secondary unretuned comparison, the previous length-ten
predictors retain their original cutoffs. On this PSL heldout
their confusion matrices (TP,FP,TN,FN) are:

| Old predictor | TP | FP | TN | FN |
|---|---:|---:|---:|---:|
| Mixed change | 11 | 2 | 74 | 9 |
| Absolute pencil | 9 | 0 | 76 | 11 |
| High-order ratio | 9 | 1 | 75 | 11 |
| Mean square | 7 | 2 | 74 | 13 |

There are twenty failing and seventy-six safe sectors. The old
predictors transfer imperfectly; no cutoff was refitted. The new
procedure does not depend on those predictions and does not
mistake a learned score for a spectral certificate.

## 7. What is ready to teach

I would stop the experimental ladder here. There is already a
coherent teaching and methods result:

1. Equal individual generator measurements need not determine an
   arithmetic spectrum (the original nonabelian counterexamples).
2. An exact symmetry decomposition identifies the responsible
   modes and their multiplicities.
3. Short mixed-word measurements give useful but imperfect
   out-of-family predictions.
4. By changing the polynomial against which I test the same
   moments, I can turn many undecided sectors into mathematical
   certificates, with explicit abstention when I lack a witness.

The strengthened method certified every selected sector of a
12,180-vertex held-out arithmetic graph family, at most length
twenty-eight instead of the full scheduled length sixty. That is
specific, reproducible and mathematically interpretable evidence.
I would present it as a finite symmetry-resolved certification
study and teaching example, not a proof of a general speedup or
a contribution establishing the Riemann hypothesis. No further
graph or threshold search is necessary to tell this story. A
methods paper could consolidate these records after a broader
precedence review, without inventing a new theorem name for
classical moment techniques.

## 8. Reproduction

The registration and early ledger are on the research branch.
This note and completed outcome receipts are local for review.
The prior study folders supply the pinned LPS generator code
and unchanged learned cutoffs, not any new test labels.
The adapter's unchanged walk module SHA256 is
d3468783468fab600f2e524a6681eea941d2d673e3e3ca5d3672465342a4b824.

From the sequential study directory, in PowerShell:

```powershell
Push-Location engine
cargo build --offline --release --locked
Pop-Location
```

The prospective command was `python -B sequential.py early`;
it will refuse to overwrite an existing frozen EARLY.json. After
preserving that receipt, the full validation command is

```powershell
python -B outcomes.py 3c142e0b7bef156bf412293929e1505fe86a3b21
python -B validate.py
```

The full runner checks the frozen ledger and selection, character
table, and source hashes before running. The saved evidence
contains the complete selected matrices, synthetic controls,
class tables, raw class/target counts, exact polynomial witness
coefficients, signed and squared characteristic polynomials,
rational norm factors, outcome counts and stopping-budget scores.
No budget extension, threshold change, additional graph selection
or public paper release followed this registration.
