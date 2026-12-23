# Before I build the matrix

Exact spin counting from permutation cycles

December 22, 2026 | Research note for review

## The result

I already knew that an improving upper-energy bound could make
some quantum eigensolver jobs unnecessary. My problem was that
collecting the exact moments to certify them cost more than the
classical ground calculation. Can I obtain useful moments before
constructing the spin matrix at all?

**For the first two orders, yes.** On the fresh ten-spin panel,
the direct character calculation was 23.05 times faster than an
order-matched exact sparse calculation, and 9.36 times faster
than the numerical classical ground solve. For the order-four
prefix, it was 3.25 times faster than the exact sparse comparator,
but slightly slower than the ground solve. The connected-support
calculation at order six was much slower than the optimized
sparse method, so the registered order-six cost gate failed.

The measured static screening cost changes the conclusion: at
ten spins, the entire order-two acquisition/incumbent/screen
was still 1.315 times the numerical ground-solve cost. At twelve
and fourteen spins, this same cheap static screen was faster,
but those were six diagnostic cases and the screen excludes
some sectors; it does not itself find the ground energy.

| Registered gate | Outcome |
|---|---|
| Exactness on all archived and fresh cases | PASS |
| Order-six exact acquisition at least 2x faster than sparse | FAIL |
| Order-two acquisition no slower than classical ground solve (n=10) | PASS |
| Order-four and order-six acquisition no slower than ground (n=10) | FAIL |
| Full acquisition plus static screening no slower than ground (n=10) | FAIL at all three orders |
| At least 80% of full static exclusions recovered through order six | PASS, 15/15 |

The useful result is a cheap, exact low-order front end. It is
not a demonstration of quantum advantage and I would not
continue a general sixth-order cycle expansion at this point.

## Registration and evidence

The preceding evaluation was pushed at 391b4496. This registration
and the frozen implementation were pushed at 66b2f82b and
247fe8c6 respectively, before the new panel. All 66 archived
cases were replayed before drawing another 24 primary (six,
eight and ten spins) and six larger diagnostic cases (twelve
and fourteen spins). No redrawing, change of threshold or
change of timing rules took place. No quantum hardware, cloud
service or paid computation was used.

The model and normalization are the same as the original
feasibility study. All new cycle moments through orders two,
four and six agree with both matched exact magnetization
calculations and the previous order-twelve link-pattern
reference. The independent receipt check passes:

* 2,324 archived and 1,148 fresh spin moment entries through six;
* 12,946 coefficient comparisons of complete weight trace
  polynomials against an independent binomial inversion of
  the exact shifted-matrix sequences (including repetitions);
* 164 fresh order-two spin-sector decisions checked by an
  independent quadratic inequality;
* all timing totals, case membership and registered gates.

The offline Rust controls include both signs of a two-spin
coupling, identity/empty input, disconnected edges, a signed
triangle and wrap interaction, and a connected-tree shortcut.
An explicit global word enumerator checks the small fixtures.
Removing interleaving factors or a coupling sign changes its
planted comparison. An integer characteristic-polynomial/Newton
check additionally verifies the full reference moments and
actual strict exclusions for all 16 fresh six/eight-spin cases.
For larger fresh cases, the independent exact moment reference
and the atom-removal implication supply the exclusion check;
the dense ground benchmark is not used to establish their sign.

## The direct character

Number the n sites and write the isotropic exchange Hamiltonian
in the Pauli normalization

    H = sum_e J_e (2 P_e - I).

Here P_e exchanges the two spin labels on edge e. Let

    M = 3 sum_e |J_e|,   W = sum_e J_e,   C = M+W,
    B = sum_e J_e P_e,   A = M I-H = C I-2B.

The bond spectrum {1,-3} gives A >= 0 in the physical Hilbert
space. The permutation itself commutes with all components of
total spin. For a permutation pi, ask which computational-basis
bit strings it fixes. The bits on each cycle must agree. If the
cycle has length l, that cycle contributes either zero or l
down spins. The generating polynomial is therefore

    F_pi(z) = product of (1+z^l) over cycles of pi.

Its coefficient at z^p is the trace of pi on the fixed-down-spin
weight space with p down spins. Put p=n/2-S. The spin-S multiplicity
space character is exactly

    chi_S(pi) = [z^p] F_pi(z) - [z^(p-1)] F_pi(z).

The coefficient at p=-1 is zero. The subtraction works because
each copy of an irreducible spin T>=S contributes once to the
weight S trace; subtracting the weight S+1 trace removes all
copies with T>S. This is a trace of the multiplicity operator,
not the full (2S+1)-dimensional repeated multiplet, and not a
probability from a single state. No spin matrix is necessary
to compute this character.

### Two orders in closed form

For a simple weighted graph, define Q=sum J_e^2. Let O sum
J_e J_f over unordered distinct pairs of edges sharing an
endpoint, and let D be the same sum for disjoint edge pairs.
If w_v sums the weights incident to a vertex v, these are

    O = (sum_v w_v^2 - 2 Q)/2,
    D = (W^2-Q)/2 - O.

Writing d=chi_S(identity), h=chi_S(one transposition),
g=chi_S(3-cycle), and f=chi_S(two disjoint transpositions),
the first moments of B are d, Wh, and dQ+2Og+2Df.
A repeated transposition is the identity, a pair sharing one
endpoint is a 3-cycle, and a disjoint pair is two 2-cycles.
Each distinct unordered pair occurs in both orders.

Using A=C I-2B gives

    mu_S(0) = d,
    mu_S(1) = C d - 2 W h,
    mu_S(2) = C^2 d - 4 C W h + 4 (d Q + 2 O g + 2 D f).

The sums W,Q,O,D can be accumulated in one edge scan. Only four
cycle types occur here; their spin characters are coefficients
of products of one small fixed cycle polynomial and a power of
1+z. The computation is exact for signed couplings; none of it
uses an approximate spectral density. This is the cheap part of
the implemented cycle method.

### Higher orders by connected support

For larger k, the direct character of B^k is a sum over all
ordered edge words, weighted by the product of their couplings.
Instead of considering every global word, partition its multiset
of used edges into connected components, on disjoint vertex
supports. The permutations of separate components commute,
so I can compute the local cycle trace polynomials first and
count their interleavings exactly.

For connected vertex support V and total word length r let
L_(V,r)(z) sum local permutation cycle polynomials over all
connected edge multisets on exactly V and all distinct words
giving each multiset. Include the product of the repeated
edge weights in each contribution. An unordered multiset
must not be counted just once: every distinct word counts.
One shortcut: if every edge of a tree is used exactly once,
every ordering yields one full cycle on V. Indeed each new
edge in a forest joins distinct earlier components, and its
transposition merges their cycles. It contributes
r! times (1+z^|V|) times the product of weights. Otherwise
the prototype enumerates the local distinct words and caches
their polynomial by locally relabeled edge multiplicities.

Let T(X,k)(z) be the weight trace polynomial of B_X^k on a
subset X with only internal edges, and choose its smallest
vertex v. The empty-word value is (1+z)^|X|. For k>0,

    T(X,k) = (1+z) T(X-v,k)
      + sum_{V contains v, V subset X, 1<=r<=k}
          binom(k,r) L_(V,r)(z) T(X-V,k-r).

Every word either leaves v untouched (the first term) or has
one unique connected component containing it. In the second
term, the two disjoint word subsequences interleave in
binom(k,r) positions and their cycle polynomials multiply.
All weights multiply too, so this is a partition of the
exact sum, including signs. Memoize by (X,k), obtain the
spin characters by the adjacent coefficient difference
and transform B to A using the binomial theorem.

This derivation avoids *global* word enumeration and
spin-space enumeration, but it is not a claim that arbitrary
orders are inexpensive. The six-order local connected shapes
can already have a very large number of orderings. The checked
i128 implementation refuses coefficient overflow, rather than
wrapping. No such failure occurred on the registered cases.

## Timed outcomes

All values below are sums in seconds of per-case end-to-end
median timings (three repetitions, eight fresh cases per primary
size). The larger sizes use one timing per case. The Rust cycle
worker persisted for all requests, with actual request/response
and parse time charged; one-time startup was 0.1374 s and is not
in the warm numbers. The SciPy reference also ran in a persistent
Python process. The calculated order-matched exact sparse reference
includes matrix construction and just the necessary powers, not
a full order-twelve calculation. The numerical ground benchmark
includes half-filling sparse construction and the faster validated
dense/sparse ground solve when both are available.

| Sites (cases) | Cycle 2 | Sparse 2 | Cycle 4 | Sparse 4 | Cycle 6 | Sparse 6 | Ground solve |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6 (8) | .001891 | .021302 | .012194 | .029732 | 6.091505 | .036241 | .004219 |
| 8 (8) | .001872 | .027189 | .014621 | .034265 | 3.799877 | .047120 | .005793 |
| 10 (8) | .002045 | .047145 | .020527 | .066713 | 4.289789 | .117705 | .019150 |
| 12 (4) | .001089 | .066187 | .019916 | .111992 | 2.299722 | .335796 | .031201 |
| 14 (2) | .000893 | .076155 | .007310 | .159271 | 1.080582 | .605135 | .033747 |

At ten sites, closed order-two arithmetic internally took
0.0001422 s summed over the eight cases (warm request total
0.0020453 s). This is a useful exact acquisition result against
both conventional comparators. At fourteen sites, even the
order-four acquisition was 21.79 times faster than the matched
exact sparse calculation and about 4.62 times faster than the
numerical ground solve, in two diagnostic cases only.

Order six is a negative result, not a failed arithmetic check.
For cycle-n10-00 the order-four connected method enumerated
1,017 local words; at order six it enumerated 1,328,585 despite
an existing connected support cache and tree shortcut. The
register's cost rule fails badly: 4.2898 s versus 0.1177 s for
the matched sparse computation, or 36.45 times slower.
It is the local-word expansion, not a lack of exactness in the
cycle formula, that has become expensive. Generalizing this
part to order twelve would not solve the present cost problem.

## Are the cheap moments useful?

Use the minimum exact trial energy among a fully symmetric
state, alternating spin product and nearest-neighbor singlet
product (the spin-symmetric energy sum J can be attained at
weight zero). These are deliberately inexpensive static bounds,
not optimistic Ritz estimates. For each fresh case, use the
same fixed incumbent for all four maximum orders, and only
exclude a spin sector when the original exact power or full
atom-removal test strictly excludes it.

| Panel | All spin sectors | Through 2 | Through 4 | Through 6 | Through 12 |
|---|---:|---:|---:|---:|---:|
| Primary (24 cases) | 120 | 14 | 15 | 15 | 15 |
| Larger (6 cases) | 44 | 5 | 6 | 7 | 7 |

The 80% static utility gate passes: orders through six recover
15/15 primary exclusions, and order two alone recovers 14/15.
But 15 of 120 sectors is modest absolute coverage. It should
not be confused with the 110 exclusions of the different
adaptive study, whose incumbents improve using real-time
Krylov statevectors.

I also replayed the 130 final spin-exclusion records from the
36 archived adaptive cases using their OWN exact upper bounds.
Of these, 43 are available with just order two, 77 through
order four and 102 through order six. This confirms that
the inexpensive prefix could supply some of the earlier
certificate work, but is retrospective and not a replay of
the actual schedule. Access to later U values is not free;
screening earlier could change which sectors need further
measurements. These counts are not new quantum job savings.

| Sites | Cycle 2 + incumbent + screen / ground time | Cycle 4 + incumbent + screen / ground time |
|---|---:|---:|
| 6 | 3.626 | 9.166 |
| 8 | 2.930 | 8.065 |
| 10 | 1.315 | 3.409 |
| 12 | 0.548 | 1.574 |
| 14 | 0.251 | 0.669 |

The larger case ratios show a favorable crossover for
static screening through order two, and order four in the
two fourteen-site cases. This still does not complete a
ground-energy computation. These ratios do not include
preparation and evolution in surviving sectors, hardware
precision overhead or the cost of extending a prefix.
All are measured CPU observations, not asymptotic bounds.

## The next useful simplification

The order-two acquisition is already cheap. Its exact
screen itself does not need a generalized matrix inverse
or a Sturm sequence.

For moments d=mu(0), a=mu(1), b=mu(2), the order-two
Hankel determinant is Delta=d b-a^2. If Delta>0, the full
atom-removal polynomial is

    f(y) = (d y^2 - 2 a y + b)/Delta - 1.

Its minimum occurs at y=a/d, with value 1/d-1<0
because a positive-definite two-by-two counting Hankel
requires at least two distinct atoms, hence d>=2. Thus for
T=M-U>0 the strict full atom-removal test at order two is
equivalent to the two exact inequalities

    d T > a,
    d T^2 - 2 a T + b > Delta.

Singular Delta refuses atom removal; the power predicate
b<T^2 remains independent and strict. This is just the
existing test specialized to a quadratic, not a weaker
heuristic. The independent receipt verifier checks this
equivalence against all 164 fresh order-two decisions,
but I have not timed a new screening implementation. It
is the most direct next reduction in screening overhead.

The practical design I would consider is a closed low-order
front end, re-evaluating the same cheap moments as the
incumbent improves; request the connected order-four prefix
only when worthwhile, and obtain higher orders from the
already optimized exact sparse/link-pattern method only
when justified. Such a hybrid would require a separately
registered decision and cost test against the best direct
classical ground solver. The present evidence does not
justify an all-cycle high-order implementation or a
competition claim. No further experiment was run.

## Reproduction

The pinned source, offline build/test record, order-matched
timing receipts for all 30 cases, archive check, verification
and hash manifest are in this folder. The new kernel is an
isolated prototype, not a deployed change to the GIGI engine.
The earlier records and implementations remain untouched.
