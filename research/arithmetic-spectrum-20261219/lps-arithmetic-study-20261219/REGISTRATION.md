# Nonabelian arithmetic graphs: LPS replay and generator perturbations

Private registration, December 19, 2026. No spectrum or walk-count outcomes
for these cases have been inspected before this registration. This follows
the arithmetic-spectrum revisit, not a new claim about global L-functions.

## Pinned construction and baseline gate

Source: A. Lubotzky, R. Phillips and P. Sarnak, Ramanujan graphs,
Combinatorica 8 (1988), 261-277, DOI 10.1007/BF02126799,
[original paper](https://www.ma.huji.ac.il/~alexlub/PAPERS/ramanujan%20graphs/ramanujanGraphs.pdf#page=1),
Definition 1.1, equation (2.1), Proposition 3.3 and Theorem 4.1.
Two distinct primes p,q congruent to 1 mod 4. Use p=5, q=13
(nonsquare, PGL2, order 2184, degree 6), and p=13, q=17
(square, PSL2, order 2448, degree 14). Both have q>p and q>2 sqrt(p).

Enumerate every integral quadruple a of norm p with a0 positive odd and the
three other coordinates even. Use the smaller nonnegative square root i of
-1 modulo q. Map a to [[a0+i*a1,a2+i*a3],[-a2+i*a3,a0-i*a1]] modulo q.
Use projective matrix representatives normalized by their first nonzero
entry (row-major), with lexicographic vertex order and sorted generator set.
Construct edges by left multiplication, exactly the convention of section
2; right multiplication is an independent equivalent walk-count control.
Explicitly verify p+1 distinct nonidentity generators, determinant square
class, inverse closure, expected group size, simplicity, connectedness,
degree, bipartition and transitivity of the group action. Remove both
trivial eigenvalues +/-d for a connected bipartite graph, only +d otherwise.

**B0** Both exact counts must show no nontrivial magnitude exceeding
2 sqrt(p), with equality tracked separately. The bipartite and nonbipartite
branches must have their registered connectivity and parity. Stop before
perturbation calculations if either fails. The known theorem is an
external control, not assumed inside the certificate.

## Matched perturbations (only after B0)

Use the p=5,q=13 group and its six generators. Partition the six generators
into three inverse pairs, each internally sorted and then lexicographically
sort the pairs. Remove the first pair {s,s^-1}. Keep the other four
generators fixed. Candidate pairs are all distinct {h s h^-1, h s^-1 h^-1}
for h in the entire group. Exclude the original pair, overlap with retained
generators, self-inverse pair, identity, and candidates whose resulting
graph is disconnected. Record all exclusions, and one conjugator witness
per remaining pair. The new generator set has the exact individual
conjugacy-class multiset, determinant square-class multiset, degree and
vertex group of the baseline. This is a much stronger matching condition
than just matching the number of choices.

Use the action on the projective line P^1(F_13), with points 0..12 and
infinity represented by 13. Partition eligible replacement pairs into:
  H: fixes at least one point also fixed by a retained generator;
  L: fixes no such point.
This is a geometric selector independent of any spectrum (it measures
alignment of fixed points of generator permutations). In each stratum sort
pairs lexicographically and select at indices floor(j*(n-1)/3) for
j=0,1,2,3, deduplicating only when n<4. Report every selected case; no
resampling based on eigenvalues. A stratum with fewer than four candidates
is reported at its actual size. This is a deliberately small matched pilot,
not a sample supporting prevalence or significance claims.

**P1** At least one altered connected graph crosses the Ramanujan threshold.
**P2** If both strata have at least one case, H has a larger median number
of nontrivial violations than L. Ties fail this directional prediction.
This tests one heuristic; a null or wrong-direction result remains useful.
**C0** Conjugate the *entire* baseline generator set by the lexicographically
first h producing a different set. It must agree exactly in all full walk
counts, squared spectral factors and multiplicities. This is an isomorphic
control, not an additional perturbation. Check conjugation as a graph
isomorphism via the matrix maps.

## Independent exact certificates

Use the unchanged local native GIGI BigUint walk kernel,
src/graph/walks.rs SHA256
D3468783468FAB600F2E524A6681EEA941D2D673E3E3CA5D3672465342A4B824.
Compile a standalone private Rust adapter from a byte-identical copy plus
the previously used dependency lock. No running engine/server or released
endpoint is assumed.

**G0** Validate the graph inputs as above; retain hashes of graph edge files
and concrete generators. **G1** For each graph, count closed walks from
the identity through length 1024, inclusive, using GIGI. Independently
compute the same counts by Python right multiplication and integer
addition; require all values equal. Verify total count d^l for every l.
Mutation: remove a single undirected edge incident to the identity in an
adapter control; its length-two return count must fall by one.

**G2** From vertex-transitivity, tr(A^(2j)) = n W(2j). Subtract the known
trivial contribution t*d^(2j), t=1 or 2. These are the power sums s_j of
the nontrivial squared eigenvalues with multiplicity. Reconstruct the
monic polynomial P of distinct squared eigenvalues by modular
Berlekamp-Massey plus deterministic CRT lifts. A recurrence is a candidate,
not a proof: require integer coefficients, degree r<=256, exact recurrence
for every available shift, and exact sum over nontrivial eigenvalues of
P(lambda^2)^2 = sum_{i,j} P_i P_j s_{i+j} = 0. Since the operator is real
symmetric, every summand is nonnegative. This proves annihilation. Require
P squarefree and recover multiplicities by the rational function

    N(x)/P(x) = sum_lambda 1/(x-lambda^2)

where N is the polynomial part of P times the formal Laurent expansion
sum_j s_j / x^(j+1). For every monic irreducible factor f of P, verify
N = m_f P' modulo f for a positive integer m_f. Verify product of factors,
sum m_f deg(f) equals nontrivial dimension, and exact recomposition of
the first available moments from the recurrence (including s_0). In
particular each root multiplicity is positive, ruling out extraneous
factors. For each real-rooted factor count roots above/below/on
4(d-1) by Descartes sign variations after shifting, as justified in the
preceding revisit; include m_f. Independently check all weighted counts
against a dense floating symmetric eigenvalue computation, with a 1e-8
ambiguous band around the threshold (do not treat band members as a strict
verdict). Report the floating maximum magnitude as a diagnostic, not a
certificate. Additional independent check: the exact characteristic
polynomial of the nonconstant projective-line representation (P^1) must
appear in the squared full spectrum with at least its multiplicity.
Construct this smaller operator using the exact fractional linear action,
check the intertwining/restriction geometrically and count its violations.
This identifies a particular invariant subspace, not a full irreducible
representation analysis of the regular spectrum.

No degree above 256 or unresolved modular lift, failed gate, or
unverified counts may be silently replaced by floating results. If
necessary record an explicit amendment and keep the original scoring.
No sampling of spectra before B0, no posterior changes to perturbation
selection, and no assertion of new LPS theorem, asymptotic behavior,
automorphic correspondence, or Riemann hypothesis consequence.
