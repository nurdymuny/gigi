# When the generators agree, but the spectrum does not

December 19, 2026 | Private research note

## 1. Why I came back to arithmetic graphs

In the arithmetic Cayley graph study I originally approached the spectrum
through the Chinese remainder decomposition. My later work on Helike made
me interested in a different question: can I certify an entire collection
of modes without relying on the computed eigenvalues? And when I change how
the generators interact without changing their individual algebraic
properties, what happens to the spectrum?

I registered the experiment in REGISTRATION.md before evaluating a single
one of its spectra (SHA256
00f5cb6f58a1e3dec2e37ac4ab98d1872068b9faf558d451b4a3c8b3e4ebb319f).
The input is the original Lubotzky--Phillips--Sarnak (LPS) construction,
not an arbitrary set of matrices in a finite group. I required both
registered LPS baselines to pass before running the generator experiment.
The calculations below are finite-graph results, not claims about an
arithmetic limit or the Riemann zeta function.

## 2. Reproducing the known result

Source: A. Lubotzky, R. Phillips and P. Sarnak, *Ramanujan graphs*,
Combinatorica 8 (1988), 261-277,
[DOI 10.1007/BF02126799](https://doi.org/10.1007/BF02126799).
I used [the original paper](https://www.ma.huji.ac.il/~alexlub/PAPERS/ramanujan%20graphs/ramanujanGraphs.pdf#page=1),
especially Definition 1.1, equation (2.1), Proposition 3.3 and Theorem 4.1.

Let p and q be the two distinct primes, both congruent to 1 mod 4. Select
the integral quaternions a=(a0,a1,a2,a3) of norm p with a0 positive odd and
a1,a2,a3 even. For i^2=-1 mod q, the matrix of a is

    [ a0+i*a1   a2+i*a3 ]
    [ -a2+i*a3  a0-i*a1 ].

Take projective classes modulo q, fixing a representative by scaling
the first nonzero entry to one. The determinant before this normalization
is p, so the determinant square class determines whether the generators
belong to PSL(2,F_q) or its other coset in PGL(2,F_q). Conjugate
quaternions give inverse pairs. The Cayley adjacency A sums left
multiplication by each generator, with degree d=p+1.

I constructed the full groups independently of the generator search,
verified the expected group sizes, confirmed that the generators were
distinct nonidentity elements with inverse closure, and checked every row
of the adjacency for the prescribed degree, symmetry and absence of loops.
A group search verifies connectivity and tests bipartiteness; there is no
assumed connectivity in the counting code.

| (p,q) | Group | Vertices | Degree | Trivial modes | Nontrivial inside | Outside | On bound |
|---|---|---:|---:|---:|---:|---:|---:|
| (5,13) | PGL(2,F_13) | 2184 | 6 | 2 | 2182 | 0 | 0 |
| (13,17) | PSL(2,F_17) | 2448 | 14 | 1 | 2447 | 0 | 0 |

The first graph is bipartite and its trivial eigenvalues are +6 and -6.
The second is not bipartite and its only trivial eigenvalue is +14.
The exact count reproduces the known LPS theorem in both branches.
After scoring, I enclosed the nontrivial maximum magnitude using the
same exact polynomial certificate:

| (p,q) | Ramanujan threshold (approximate) | Max nontrivial magnitude (outward interval) |
|---|---:|---|
| (5,13) | 4.472135955 | [4.249720849, 4.249720850] |
| (13,17) | 7.211102551 | [7.090169943, 7.090169944] |

Neither graph is at the boundary. This reproduces a known theorem on two
specific inputs, rather than proving the general theorem anew.

## 3. The exact counting method

### 3.1 Walks and the nonabelian trace

For any Cayley graph of a finite group G, right translations act
transitively and preserve the left-multiplication adjacency. Consequently
the return count W(l) from the identity is the same at every vertex.
If n=|G|, then

    tr(A^l) = n W(l).

The walks count ordered generator words evaluating to the identity. The
argument does not require the group to be abelian or the generators to
commute. The identity is the usual trace/walk formula (also used in
equation (4.1) of LPS's paper).

Write t=1 for the nonbipartite case and t=2 for the connected bipartite
case. The even moments after removing the trivial modes satisfy

    s_j = n W(2j) - t d^(2j) = sum_i (lambda_i^2)^j,

with nontrivial eigenvalues counted with multiplicity. Thus s_0=n-t,
and the roots to be counted lie in the interval [0,d^2].

I used GIGI's native Rust module WeightedWalkGraph::counts_through
with arbitrary-size unsigned integers. The unchanged source is pinned by
SHA256 d3468783468fab600f2e524a6681eea941d2d673e3e3ca5d3672465342a4b824.
This is the local module implementation, compiled into a private adapter;
I do not assert that a released server endpoint was used.

### 3.2 Recovering the distinct squared eigenvalues

Where the earlier experiment reconstructed a characteristic polynomial
of every mode by Newton's identities, I use a smaller polynomial here.
If the distinct squared eigenvalues are y_1,...,y_r with multiplicities
m_1,...,m_r, their power sums satisfy the recurrence associated with

    P(x) = prod_[i=1..r] (x-y_i).

I find a candidate by modular Berlekamp--Massey and Chinese remainder
lifting. The integer coefficient bound is sum |P_i| <= (1+d^2)^r
for the true monic polynomial. Modular reconstruction is only a proposal,
not the certificate; it must satisfy the following tests in exact
integers.

For P(x)=sum_i P_i x^i, evaluate

    sum_[i,j] P_i P_j s_(i+j)
        = sum_lambda P(lambda^2)^2.

If this expression is zero, each term on the right is a nonnegative real
number and hence each is zero. All actual squared eigenvalues are roots
of P. I also require that P be squarefree and that its recurrence hold on
the entire available moment sequence. The two baseline polynomials
have degrees 27 and 48, despite the respective nontrivial dimensions
2182 and 2447. The relative perturbations require degrees 78 or 84.
Their highest moment requirement thus remained well below the
registered maximum.

### 3.3 Recovering multiplicities and counting with a fixed threshold

The rational resolvent trace is

    R(x) = sum_i m_i/(x-y_i).

It has the formal expansion sum_j s_j/x^(j+1) at infinity. Because P
annihilates the squared operator, P R is a polynomial N of degree less
than r; the first r moments determine N exactly by taking the polynomial
part of P times that expansion. Its residue at any simple root y of P
is N(y)/P'(y).

Factor P over the rational numbers into monic irreducibles f. For each f
the code verifies the exact congruence N = m_f P' modulo f, with positive
integer m_f. This certifies that every root of f is a genuine pole and
has the same positive multiplicity. In particular, an extraneous factor
with no eigenvalue cannot pass. All roots are therefore real.
The factor product, recomposed numerator and total multiplicity are
checked exactly. The independently expanded resolvent reproduces all
available moments.

Shift each factor by 4(d-1). Positive, negative and zero roots now
correspond to outside, inside and boundary eigenvalues, respectively.
For a real-rooted polynomial, Descartes' sign variation counts positive
roots exactly after zero roots are set aside: apply the ordinary rule
both to the polynomial and its reflection; the total variation is bounded
above by the remaining degree, while the two root counts sum to that same
degree. Multiplying by m_f counts modes, not just distinct magnitudes.
This handles exact threshold ties without a floating choice of tolerance.

The final validation in postcheck.py independently reconstructs all
factor moments by Newton sums (not a resolvent expansion), recomputes
threshold counts with integer binomial shifts, and performs 44 rational
bisections in the maximum magnitude. The displayed maximum intervals
are outward-rounded to nine places. These magnitude intervals and the
equivalence analysis below are post-scoring diagnostics; they did not
select cases or change the registered scores.

## 4. Change only one pair

In the PGL(2,F_13) graph, fix the four retained generators, and replace
the first lexicographic inverse pair by one of its conjugates. The pair
removed, as normalized row-major matrices, is

    (1,0,0,6), (1,0,0,11).

The retained normalized generators are

    (1,2,11,1), (1,3,3,1), (1,10,10,1), (1,11,2,1).

Here and in the receipts each 4-tuple represents a 2 x 2 matrix row by
row. The conjugator for each candidate is saved in perturbations-pinned.json.
Conjugation preserves not just order and determinant square class, but
the entire individual conjugacy class. Hence the multiset of conjugacy
classes of all six generators stays **exactly** the same. Only their
joint arrangement changes.

There are 91 distinct candidate pairs. Excluding the unchanged pair and
the two that would duplicate retained pairs leaves 88. All 88 generated
connected simple degree-six graphs. The two strata of 44 each are formed
using fixed points on the 14-point projective line:

- H: the replacement and at least one retained generator fix a common point.
- L: no common fixed point.

In each stratum the four selected lexicographic ranks are 0, 14, 28 and
43 (zero-based), exactly as registered. I did not use eigenvalues or
walks to select the eight cases.

Conjugating all six generators simultaneously by a common group element
is a control. That graph is isomorphic to the baseline by conjugation of
its vertices. I checked this action on every adjacency row. All 1,025
walk counts and every factor and multiplicity agree exactly with the
original. Thus mere relabeling does not explain a changed spectrum.

## 5. The registered experiment

All variants have n=2184, d=6, two trivial modes, no nontrivial threshold
ties, and exactly the same conjugacy-class multiset. With threshold
2 sqrt(5), the results are:

| Case | Nontrivial violations | Exact max magnitude (outward interval) |
|---|---:|---|
| H-0 | 0 | [4.414057967, 4.414057968] |
| H-14 | 52 | [4.535992784, 4.535992785] |
| H-28 | 52 | [4.535992784, 4.535992785] |
| H-43 | 0 | [4.445540918, 4.445540919] |
| L-0 | 28 | [4.555252843, 4.555252844] |
| L-14 | 24 | [4.493959207, 4.493959208] |
| L-28 | 24 | [4.495671854, 4.495671855] |
| L-43 | 0 | [4.326422303, 4.326422304] |

**P1 met:** five of the eight selected replacements violate the bound
although their single-generator conjugacy-class measurements agree with
those of the original Ramanujan graph. This supplies an actual nonabelian
example, not an analogy with the earlier abelian marginal control.

**P2 met as registered:** the H median is 26, the L median 24. However
H-14 and H-28 are conjugate by a common inner automorphism and have
identical certified squared spectra. A post-scoring check found these
were the only duplicate squared spectra among the eight samples.
Thus there are seven distinct squared spectra and four distinct
violating squared spectra in the sample. If I count this duplicate only
once, the H median is 0 while the L median remains 24; the direction
reverses. The H group also has fewer raw failing cases (2/4 versus 3/4).
I do not regard P2 as credible evidence that overlapping fixed points
predict a larger number of violations. This is why I separated that
heuristic from the mathematical counterexample.

I make no estimate of the prevalence of failure among the 88 eligible
pairs. The sample was deterministic, small and contained equivalent graphs.

## 6. What the conjugacy-class data cannot determine

Conjugating a generator acts by similarity inside every representation,
so replacing s by h s h^-1 preserves its character value in every
representation. Maintaining the entire conjugacy-class multiset of S
preserves the trace of

    A_rho = sum_[s in S] rho(s)

in each irreducible representation rho. Simultaneously conjugating all
generators preserves the full block by similarity. Independent
conjugation of one pair, however, does not generally preserve products
between the retained and replaced generators. Higher trace moments
contain these mixed products. This is where the spectrum can change.

There is a particularly concrete post-scoring check in the saved walk
counts. The first difference from the baseline occurs at length six
in all eight replacements. But even measuring up through length seven
can miss the Ramanujan verdict:

| Case | W(0),W(2),W(4),W(6) | W(8) | Violations |
|---|---|---:|---:|
| H-43 | 1,6,66,888 | 13682 | 0 |
| L-0 | 1,6,66,888 | 13634 | 28 |
| L-28 | 1,6,66,892 | 13778 | 24 |
| L-43 | 1,6,66,892 | 13786 | 0 |

All odd-length return counts are zero by bipartiteness. Within each
displayed pair the class inventory and every moment through length
seven agree; the threshold decision differs. This is a stricter
finite control than comparing single-generator quantities alone.
I found it by reading the saved receipts after scoring, not by
registering a new prediction. There is no assertion that eight-step
walks generally suffice, or that a larger low-order moment set always
fails.

The actual gain certificate counts, for H-14 and its conjugate, one
above-threshold root in a degree-14 factor with multiplicity 28 and one
in a degree-36 factor with multiplicity 24. These factors explain the
count 52 without mistaking it for 52 different eigenvalue magnitudes.

## 7. A smaller symmetry view is not enough

The natural action on P^1(F_q) provides a separate exact finite operator.
For the left Cayley graph, map each vertex g to g(infinity). Left
multiplication by s sends that point to s(g(infinity)); the map is an
equitable quotient. I explicitly checked each vertex's row totals
against the corresponding projective-line row. The associated symmetric
integer matrix is the adjacency sum of the projective-line permutation
matrices, including multiplicities or loops where appropriate.

Computing the characteristic polynomial of its square gives an
independent exact check on the embedded invariant subspace. Remove the
one constant mode of that quotient (it is connected and nonbipartite);
each remaining squared spectral factor occurs with at least its
calculated multiplicity in the full certificate. The quotient contains
13 nonconstant modes for q=13 and 17 for q=17. Every one of these modes
is inside the Ramanujan bound for every case considered, including
all five violating variants. Thus the natural projective-line view
alone would declare every variant healthy. The full regular
representation catches modes that this test does not see.

This does not identify all the irreducible representation blocks
responsible for the violations; I would reserve that calculation for
the next separately registered stage.

## 8. Verification record

- B0: both LPS branches pass exactly, including all multiplicities and
  the distinct treatment of the trivial eigenvalues.
- G0: all selected graphs pass group, degree, inverse, simplicity,
  parity and connectivity checks.
- G1: 11 graphs counting the two baselines, full conjugation control
  and all eight variants. 1,025 GIGI return counts per graph, a total
  of **11,275**. All agree with independent Python integer counts using
  right multiplication. The inverse map was checked to intertwine the
  left and right adjacency. Sum of walk counts over all destinations was
  independently checked at every length. Removing an incident undirected
  edge changes the two-step return count from 6 to 5, detected exactly.
- G2: all 11 nontrivial squared spectra certified by exact annihilator,
  factors, residues and threshold root counts. All full counts agree
  with a separate dense floating symmetric eigensolver, with no ambiguous
  threshold cases in this run. Every projective-line quotient passes its
  exact factor inclusion check. The post-scoring independent Newton-sums
  checker verifies 513 moments for each of the 11 graphs (5,643 total)
  and repeats every threshold decision. A planted checker fixture with
  roots below, on and above the threshold exercises all three decisions.
- C0: the whole-set conjugation control passes. P1 and P2 met as registered;
  the equivalence-sensitive limitation of P2 is reported above.

The sum of the certificate runner wall times over the eleven graphs was
about 77 seconds, including the separate Python replay and dense
eigensolve per graph, excluding setup, build, selection and
post-scoring audit. This is a local execution-time observation, not a
benchmark claim.

## 9. Reproduction

The evidence is private. No repository branch, public document, website,
or deposited paper has been changed. The registered input, full selected
matrix sets, graph edge lists and walk-count receipts are retained.
Python 3.12.10, python-flint 0.9.0, NumPy 2.4.0, SciPy 1.16.3.
The standalone Rust adapter uses its pinned Cargo.lock.

From the study directory, run in PowerShell:

```powershell
Push-Location engine
cargo build --offline --release --locked
Pop-Location
python -B study.py baseline
python -B study.py perturb
python -B postcheck.py
```

Run the perturbation command only after B0 passes. The scripts check their
expected verdicts and refuse rather than substitute floating values for
an unresolved certificate. The receipts directory includes the raw
1,025-return-count vectors, the normalized graphs, their hashes, exact
polynomials and multiplicities, the baseline gate, complete pinned
selection and perturbation result. postcheck.json contains rational
intervals and the equivalence analysis.

## 10. What I would investigate next

The useful result is not that I found a replacement that behaves badly.
It is that I can hold a whole class of individual arithmetic
measurements constant, then certify that the spectrum changes when the
generators interact differently. Even a natural symmetry quotient and
several exact moments can miss that change.

Before a larger study I would register a complete count of the 88
eligible replacements modulo whole-graph equivalences that can be
established, and separate a held-out LPS graph family for testing any
proposed predictor. The more mathematical next step is to decompose the
regular representation with independently verified characters and
identify which irreducible sectors produce the violations. The natural
projective-line representation is not sufficient. That is the lesson
here, as it was in the later spectral work: a good measurement in one
part of the problem cannot stand in for control of the whole operator.

Neither the new counterexamples nor the counting method makes a claim
about the zeros of a global L-function or establishes a new general result
on the Riemann hypothesis.
