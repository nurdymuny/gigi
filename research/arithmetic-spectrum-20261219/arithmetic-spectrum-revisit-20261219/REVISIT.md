# Reading the arithmetic spectrum a second time

December 19, 2026 | Private research note

## 1. The question I returned to

In February I used a ladder of arithmetic Cayley graphs to examine the
departure from the Ramanujan bound. The later work on Helike and the lattice
Hessian has made me much more careful about separating a finite spectral
observation from a certificate and a certificate from a limit theorem. I want
to ask the same questions here. Which modes are responsible for the departure?
Can I count them without having to trust the eigenvalue calculation? What
information about the generators actually predicts their behavior?

I used the four graphs in Table 1 of the local February 9 manuscript,
`theory/davis_hilbert_polya.tex` (SHA256
`B8EA3F41516DEF9FCF051AE1E52D7AD316AC202B6BFEF29BCE20B51E3A0C6624`).
The later public record, *Spectral Density Depletion in Arithmetic Cayley
Graphs: From the Primorial Ladder to the Davis Law of Ramanujan*,
[10.5281/zenodo.18675952](https://zenodo.org/records/18675952), is dated
February 18 and has restricted manuscript files. I identify the exact local
source I checked rather than assuming it is identical to that deposit.
This note does not alter the deposited work.

## 2. The earlier count survives

Let G be the multiplicative group of units modulo N and S the inverse-closed
set obtained by adjoining the inverses of the listed generators, then
deduplicating. Each graph is simple, connected and bipartite. If d = |S|,
the adjacency eigenvalue associated with a character chi is

    mu_chi = sum_[s in S] chi(s).

It is real because S is inverse-closed. The trivial eigenvalues are both d
and -d, each with multiplicity one. For d >= 2 I compare the remaining
eigenvalues with the Ramanujan threshold 2 sqrt(d-1). The degree-one graph
has no remaining eigenvalues.

| N | Seed generators | Vertices | Degree | Nontrivial inside | Outside | Max nontrivial magnitude |
|---:|---|---:|---:|---:|---:|---:|
| 6 | 5 | 2 | 1 | 0 | 0 | absent |
| 30 | 7, 11 | 8 | 3 | 6 | 0 | 1 |
| 210 | 11, 17, 19 | 48 | 6 | 46 | 0 | 4 |
| 2310 | 13, 17, 19, 29 | 480 | 8 | 454 | 24 | 7.0402940426804... |

There are no nontrivial eigenvalues on the threshold in these four graphs.
For N = 2310 the threshold is 5.291502622129... and the greatest magnitude
has multiplicity four. The original count of 24 is correct. The computation
uses exact cyclotomic representations of the character sums, 160-bit Arb
enclosures for strict inequalities, and exact polynomial tests for ties.
An independent dense symmetric eigensolve of the adjacency agrees within
3.20e-14 in absolute error over all four graphs. The eigensolver is a check,
not the certificate.

The Chinese remainder theorem splits a character into components indexed
by the odd factors of N. Its support A is the set of factors on which its
component is nonprincipal. In the last graph all 24 violations are confined
to the following four exact supports:

| A | Nontrivial dimension | Outside | Inside |
|---|---:|---:|---:|
| 3, 5, 7 | 15 | 2 | 13 |
| 5, 11 | 27 | 4 | 23 |
| 3, 7, 11 | 45 | 4 | 41 |
| 3, 5, 7, 11 | 135 | 14 | 121 |

All other supports have zero violations. The quadratic character modulo 11
does give -8, but this is the bipartite sign eigenvalue, not one of the 24.
Two of the actual violations do not involve 11 at all. This is a more precise
description of the obstruction than locating a prime with a biased
generator pattern.

## 3. What a marginal cannot see

The character-dependent maximum in the local manuscript's corrected bound
(around lines 897-918) includes the character whose magnitude I am trying
to bound. As written, the inequality is true but a maximum ratio of one
does not establish a predictive bound: a maximizing character attains it
by construction. The principal character also requires separate
treatment. If I mean exact support, rather than simply a character on a
product group, I must say so.

Here is a small controlled example showing why the individual prime-factor
histograms cannot replace the joint generator information. Work additively
on C7 x C7. Both sets share the four axis generators
+/-(1,0), +/-(0,1). Add to the first set +/-(1,1), +/-(2,2), and to the
second +/-(1,2), +/-(2,1). Both are connected simple graphs of degree eight
and the two coordinate marginals of their generator multisets agree
exactly.

For the same character chi(a,b) = exp(2 pi i (a-b)/7), put
c = cos(2 pi / 7). The respective eigenvalues are

    mu_1 = 4 + 4c = 6.493959207434934...
    mu_2 = 8c     = 4.987918414869868...

The first exceeds 2 sqrt(7) and the second does not. I changed how the
coordinates were paired while preserving everything a marginal histogram
could see. This is a sector-level counterexample to marginal sufficiency,
not a claim that the entire second graph is Ramanujan.

## 4. Count the walks instead of trusting the eigenvalues

For a subset B of the CRT factors let G_B be the projected unit group.
Project S as a multiset: equal projected generators retain their
multiplicity, and projected identity elements become loops. Write W_B(l)
for the number of ordered words of length l in that multiset whose product
is the identity of G_B. For the empty subset the group has order one and
W_empty(l) = d^l.

**Lemma (exact support moments).** For every nonnegative k,

    sum_[supp(chi) subseteq B] mu_chi^(2k) = |G_B| W_B(2k).

To see this, expand the 2k-th power as a sum over words. The sum of all
characters of G_B evaluated on a word's product is |G_B| if that product is
the identity and zero otherwise. This is ordinary character orthogonality.
Möbius inversion over subsets then gives the exact-support moment

    M_A(2k) = sum_[B subseteq A] (-1)^(|A|-|B|) |G_B| W_B(2k).

The dimension before removing the two trivial characters is
prod_[p in A] (p-2), with the empty product equal to one. Remove d^(2k)
once for each trivial character of that support to obtain the nontrivial
moment s_k. All summands in the latter moment are nonnegative.

For positive k and d >= 2, the maximum nontrivial magnitude in a nonempty
block is at most s_k^(1/(2k)). If m is the nontrivial dimension, the number
strictly outside the threshold is at most

    min(m, max(0, ceil(s_k/[4(d-1)]^k) - 1)).

This is a bound from generator walks alone, not a maximum over the
eigenvalues being bounded. For the last graph, the first three even moments
already clear eight nonempty supports containing 61 nontrivial modes. The
combined upper count is 74, not 24. I wanted a stronger certificate.

## 5. Exact counts from the full block moments

Let a block have m nontrivial eigenvalues, counted with multiplicity. For
j = 1,...,m, compute s_j from the walk identity. These are the power sums of
the squared eigenvalues. Newton's identities determine the polynomial

    P_A(y) = y^m + c_1 y^(m-1) + ... + c_m,
    c_0 = 1,
    k c_k = -sum_[j=1..k] c_(k-j) s_j.

Its roots are exactly the nontrivial squared eigenvalues. The power sums
are integers. They are algebraic-integer power sums of a full
Galois-invariant set, so the resulting coefficients are integers too; I
check the divisions exactly in the calculation.

Set Q_A(x) = P_A(x + 4(d-1)). All its roots are real, because the original
adjacency is self-adjoint. A positive root now corresponds to a violation
and a zero root to a threshold tie. Descartes' rule of signs is exact for
counting the positive roots of a real-rooted polynomial after zero roots
are removed. Indeed, Descartes bounds the positive and negative counts by
the variations of Q_A(x) and Q_A(-x), respectively. Their sum is at most
the degree: any adjacent nonzero coefficient exponents separated by g
contribute at most g to the sum of variations. The actual positive and
negative counts sum to that same degree, proving equality for both.
Multiplicity is included.

This is the analogue of the discipline I used later in the lattice
spectrum: the symmetry split tells me where to look, and an independent
certificate tells me how many modes I am entitled to count. The algebra
used here is established mathematics. The new contribution of this check
is its application and exact replay of these particular four graphs.

## 6. The GIGI replay

I used the native Rust big-integer weighted-walk primitive
`WeightedWalkGraph::counts_through`, in the local GIGI module
`src/graph/walks.rs`. A byte-identical copy of that module is pinned by
SHA256 `D3468783468FAB600F2E524A6681EEA941D2D673E3E3CA5D3672465342A4B824`.
This is a local module replay, not a claim about a shipped endpoint or a
running server.

The private adapter generated **4,618 exact walk counts** across 30
projected graphs. An independent integer modular convolution reproduced
every one. From those counts I recovered the block polynomials and applied
the sign-variation certificate above, without eigenvalue calculation or
character enumeration. All 30 support counts matched the separately
constructed cyclotomic certificate. The total violation counts are
**0, 0, 0, 24**.

As a negative control, I removed one identity-loop multiplicity from the
modulo-5 quotient of N = 30. Its one-step return count changed from 1 to 0.
The exact replay detected the change. Dropping projected multiplicities
is not an innocuous simplification.

This second check was registered after the first audit: it independently
reproduces an already known result, rather than constituting a blind
prediction. The initial audit's one interval-comparison refusal and repair
are disclosed in its registration. The dimension, symmetry and input
checks were the same in both runs.

## 7. What these graphs can and cannot establish

For a connected d-regular graph with d >= 2, the quadratic factors in the
Ihara reciprocal zeta polynomial are

    1 - mu u + (d-1)u^2.

For nontrivial eigenvalues the two roots lie on the critical circle
|u| = 1/sqrt(d-1) exactly when |mu| <= 2 sqrt(d-1). Excluding both trivial
adjacency factors, the nontrivial quadratic roots on that circle number
12/12, 92/92 and 908/956 at the last three levels, respectively. There are
48 off-circle roots at N = 2310. These are roots of reciprocal polynomial
factors (poles of the graph zeta), not zeros of the Riemann zeta function.
Other trivial factors of the Ihara determinant formula are not included
in this count. I would revise the wording and denominators in the local
manuscript's discussion accordingly.

There is also a simple structural constraint on this approach. With d >= 3
fixed, a sequence of connected abelian Cayley graphs of unbounded order
cannot remain Ramanujan. Choose an integer M large enough that
d cos(2 pi/M) > 2 sqrt(d-1). Divide the d-torus of generator phases into
M^d boxes. Once the number of characters exceeds M^d, two distinct
characters share a box. Their quotient is a nonprincipal character whose
phase on every generator is within 2 pi/M of 1 (in angular distance).
Its eigenvalue is at least d cos(2 pi/M). Connectivity excludes +d
exactly, and positivity excludes -d. Thus it violates the bound. This
standard pigeonhole argument explains a fixed-degree obstruction. It is
not an assertion for the variable-degree primorial ladder, nor a new
theorem about the zeta function.

I would be more careful about the proposed arithmetic limit in the
February 9 manuscript:

- The prime seeds in that ladder are required to be units modulo the
  primorial. A fixed prime eventually divides the modulus and is no
  longer eligible. The specified generating sets therefore do not
  exhaust the primes in the sense used by the suggested limit.
- The graph trace formula counts graph cycles, rather than integer primes.
  The finite Ihara zeta is rational. An identification with a global
  Euler product needs a separate theorem, not a comparison of formulas.
- A finite character sum over selected generators does not identify the
  individual Euler factors. A generic nonabelian Cayley graph, even one
  on GL(2), is not automatically an arithmetic Hecke graph. The latter
  group has one-dimensional characters through its determinant as well.
- Jacquet--Langlands relates appropriate automorphic representations over
  number fields, not arbitrary irreducible representations of a finite
  GL(2) graph. Bounds on individual Hecke eigenvalues or local Satake
  parameters do not by themselves locate zeros of the global L-function.
  The Riemann zeta itself is the degree-one L-function of the trivial
  character.
- A GUE-like spacing statistic cannot establish the real parts or the
  identities of individual zeros. A self-adjoint operator is relevant to
  a Hilbert--Polya argument only after a spectral identity with the full
  zero multiset, including multiplicities, is established.

The finite results here are independent of the status of the Riemann
hypothesis. See the [Clay Mathematics Institute update of December 4,
2026](https://www.claymath.org/news/millennium-prize-problems-update/) for
the current status of the announced formally verified proof and ongoing
assessment. Nothing in this note is offered as a proof of, or a step
establishing, the Riemann hypothesis.

## 8. The next question, before making a film

I would next construct a genuinely arithmetic nonabelian benchmark, not an
arbitrary choice of GL(2) generators. The Lubotzky--Phillips--Sarnak
construction is a standard starting point; use the actual quaternion
generators and the correct PSL/PGL (square/nonsquare) branch. The original
[Ramanujan graphs paper](https://math1.math.huji.ac.il/~alexlub/PAPERS/ramanujan%20graphs/ramanujanGraphs.pdf),
pp. 261-264, specifies prime and congruence hypotheses and the treatment
of the trivial eigenvalues. I would first reproduce the known case,
including exact multiplicities, then register a matched generator
perturbation study asking which joint changes destroy the bound. A
successful replay of the known construction is a validation control, not
a new arithmetic theorem.

The gauge work suggests a second useful control. If I multiply an edge
from g to gs by a unit character chi(s), that modification is pure gauge:
chi(s) = conjugate(chi(g)) chi(gs). The adjacency is unitarily conjugate
to the original adjacency by a diagonal unitary matrix. Its spectrum must
not change. A nontrivial loop holonomy is a different experiment. I would
not introduce it until the control passes or attach an L-function
interpretation without an actual operator identity.

The teaching story is already stronger than the old numerical ladder:
show the two indistinguishable marginal histograms, let the listener
predict the same answer, reveal the opposite threshold decisions, then
use the exact walk count to explain why I can trust all 24 violations.
I would not yet make a film presenting the February chain to the Riemann
zeta as an established result.

## Reproduction, provenance and status

Private folder: this note, `registration.md`, `audit.py`, `results.json`,
`registration-walks.md`, `gigi-walk-replay/`,
`walk_certificate.py`, `walk_certificate.json`.

Python audit versions: python-flint 0.9.0, SymPy 1.14.0, NumPy 2.4.0.
Rust adapter: pinned Cargo.lock and the unchanged copied module. From the
folder in PowerShell:

```powershell
python -B audit.py
Push-Location gigi-walk-replay
cargo run --offline --release | Set-Content -Encoding utf8 walk-counts.csv
Pop-Location
python -B walk_certificate.py
```

The certificate is in the integer walk counts, block coefficient
identities, sign variations and character comparison, not the formatted
decimal maximum used in the table. The receipt has 4618 independently
verified count values, all 30 blocks, exact agreement and the mutation
control. Both registrations and both result files are preserved. No
shared repository edits, deposition, new spectrum at larger N, or claims
about an adelic limit were made.
