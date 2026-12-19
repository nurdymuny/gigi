# Arithmetic spectrum revisit: finite-model audit

December 19, 2026. Private pre-run registration. Re-examine the arithmetic Cayley graph project using the separation of symmetry, numerical enumeration, exact certificates, and limit theorems adopted in the later Helike work. No publication or change to the old record.

## Scope

The input is the four finite graphs in Table 1 of the local February 9 manuscript `theory/davis_hilbert_polya.tex`, SHA256 B8EA3F41516DEF9FCF051AE1E52D7AD316AC202B6BFEF29BCE20B51E3A0C6624. The later February 18 Zenodo record (10.5281/zenodo.18675952) has restricted manuscript files. Do not assert that these local bytes are identical to the deposited manuscript.

Graphs are simple undirected Cayley graphs on the units modulo N, using the listed generators and their inverses, deduplicated. Pin (N,S) to (6,[5]), (30,[7,11]), (210,[11,17,19]), (2310,[13,17,19,29]). No fitting or choice of generators after a result. Audit numbers rather than assuming the original results are exact.

## Gates

- G0: verify the group CRT identification, generator validity, absence of loops, inverse closure, graph connectivity, degree and graph size. Treat trivial characters and the bipartite sign character (if any) separately. The degree-one case has no nontrivial eigenvalues; do not treat its bound as infinity.
- G1: enumerate every character via explicit cyclic coordinates modulo the prime factors. Compare exact cyclotomic polynomials for the real adjacency eigenvalues to the squared Ramanujan threshold 4(d-1), using certified interval decisions with exact treatment of ties. Refuse unresolved comparisons.
- G2: independently build the Cayley adjacency by multiplying residue classes. Floating symmetric eigensolver spectrum must agree with sorted character data at absolute tolerance 1e-9. This is a cross-check, not the certificate.
- G3: for each exact nonempty CRT support A and k=1,2,3, compute the even moment M_A(2k) by two methods. (i) Sum powers of the exact character polynomials and verify the result is a rational integer. (ii) Count closed projected walks by integer convolution and inclusion-exclusion, with no access to the characters. The values must agree exactly. The empty support is checked too.
- G4: a planted marginal-control example uses additive C7 x C7 with S1={+(1,1),-(1,1),+(2,2),-(2,2),+(1,0),-(1,0),+(0,1),-(0,1)} and S2 replacing the first four generators by +/-(1,2),+/-(2,1). Check identical marginal histograms, connectedness and degree 8, but the exact character (1,-1) must have a different threshold verdict. This tests whether marginal coverage/QR-style balance alone determines sector behavior. Both graphs are real finite simple undirected Cayley graphs. Do not claim either graph is globally Ramanujan from one character.

## Predictions and reports

- P1: original levels 0 through 2 have no nontrivial violations; level 3 has 24, with maximum nontrivial magnitude near 7.04. The mod-11 quadratic character evaluates -8 and is trivial for the Ramanujan check if the graph is connected bipartite.
- P2: G3 passes exactly: blockwise closed-walk power gives independent, non-tautological upper bounds and exact sector energies. For each A and k report the moment, the maximum attainable magnitude bound, and whether its bound proves the block passes the Ramanujan test once trivial plus/minus-d contributions are removed. Do not promise a sharp bound for every block.
- P3: G4 gives S1 eigenvalue 4+4 cos(2pi/7)>2sqrt(7), S2 eigenvalue 8 cos(2pi/7)<2sqrt(7). Both have identical one-coordinate generator marginals; joint correlations matter.

The run will not address GRH, GUE universality, a global automorphic L-function, a Hilbert-Polya operator, or a limit of these graphs. No claim of a new general Fourier identity; determine its application to this specific finite graph and whether it yields a useful certificate. The proposed larger research program must be reviewed separately before running it.

## Execution note 1

First execution closed G0-G3 for N=6,30,210, then refused at a level-3 character with a near-exact-zero Arb enclosure. Squaring an absolute-value ball around zero through the generic power operation caused an undecidable numerical comparison. Repaired the inequality to compare the original signed enclosure directly with +/-sqrt(4(d-1)), retaining exact polynomial boundary detection. No level-3 score was obtained in the failed execution; no inputs, predictions, gates or mathematical thresholds changed.
