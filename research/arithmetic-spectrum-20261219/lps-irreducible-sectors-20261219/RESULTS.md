# Which symmetry sectors lose the Ramanujan bound?

December 19, 2026 | Research note for review

## 1. What I wanted to know

In the preceding arithmetic graph experiment I could keep the conjugacy
class of each individual generator fixed while changing the spectrum of
the Cayley graph. On the original degree-six LPS graph the nontrivial
spectrum was entirely within the Ramanujan bound. Five of eight
registered one-pair replacements violated that bound. A full simultaneous
conjugation, which only relabels the graph, reproduced its spectrum.

The next question was where the new modes came from. I wanted to do what
the symmetry decomposition allowed me to do in the Helike work: separate
the operator into its invariant parts, count on each part, and then make
sure that I have not lost any of the spectrum when I put the parts
together. There is a major difference here: the arithmetic graph has a
finite-dimensional regular representation, so I can exhaust the
irreducible decomposition without an asymptotic tail argument.

The registration was posted before the run in GIGI's
[`research/arithmetic-spectrum` branch](https://github.com/nurdymuny/gigi/tree/research/arithmetic-spectrum/docs/research/arithmetic-spectrum-20261219)
at commit
[`4288f829223c36c1e0e1eb682c1096a201b6713b`](https://github.com/nurdymuny/gigi/commit/4288f829223c36c1e0e1eb682c1096a201b6713b).
I used the same two LPS baselines, full-conjugation control and eight
relative replacements, without reselecting any generators. The source
for LPS remains Lubotzky, Phillips and Sarnak, *Ramanujan graphs*,
Combinatorica 8 (1988), 261-277, [DOI 10.1007/BF02126799](https://doi.org/10.1007/BF02126799),
equation (2.1) and Theorem 4.1. This is a study of particular finite
graphs, not a result about a global L-function.

## 2. The answer

For PGL(2,F_13), there are fifteen irreducible complex representations:

| Dimension | Number of irreducibles | Modes in the regular representation |
|---:|---:|---:|
| 1 | 2 | 2 |
| 12 | 6 | 864 |
| 13 | 2 | 338 |
| 14 | 5 | 980 |
| Total | 15 | 2184 |

The one-dimensional representations are the trivial and determinant
square-class (sign) representations. The degree-13 representations are
the Steinberg representation and its determinant twist. The degree-14
representations are the principal series, the degree-12 representations
are the cuspidal series. These names were matched independently to the
exact character table after the registered decomposition was complete.

For the degree-six graph, the nontrivial Ramanujan requirement is
|lambda| <= 2 sqrt(5), approximately 4.472135955. Every one of the
nontrivial irreducible blocks of the original LPS graph satisfies this
bound. Of the fifteen irreducibles, exactly six have violations in at
least one of the eight replacements:

| Matched pair of irreducibles | Block dimension | Cases where the pair violates | Contribution in each case |
|---|---:|---|---:|
| Principal 1 and 5 | 14 | H-14, H-28, L-0 | 28 |
| Cuspidal 3 and 4 | 12 | H-14, H-28 | 24 |
| Cuspidal 1 and 6 | 12 | L-14, L-28 | 24 |

The numbers label a torus character convention pinned in section 5,
not mesh levels or an ordinal of the overall eigenvalues. Each of these
violating irreducibles has exactly one out-of-bound eigenvalue in its
own block; repetition of that block in the regular representation
produces the dimension factor in the counts.

| Case | Principal 1/5 | Cuspidal 3/4 | Cuspidal 1/6 | All violations |
|---|---:|---:|---:|---:|
| LPS baseline | 0 | 0 | 0 | 0 |
| Whole-set conjugation | 0 | 0 | 0 | 0 |
| H-0 | 0 | 0 | 0 | 0 |
| H-14 | 28 | 24 | 0 | 52 |
| H-28 | 28 | 24 | 0 | 52 |
| H-43 | 0 | 0 | 0 | 0 |
| L-0 | 28 | 0 | 0 | 28 |
| L-14 | 0 | 0 | 24 | 24 |
| L-28 | 0 | 0 | 24 | 24 |
| L-43 | 0 | 0 | 0 | 0 |

No other irreducible contributes a violation, and no nontrivial
eigenvalue is exactly at the threshold. The two H cases with count 52
are conjugate to each other; they are retained here as two registered
cases, not claimed as independent spectral observations.

In particular, a line-action check is not a substitute for the full
spectrum. The 13-dimensional Steinberg block and its sign twist pass
in every graph, while the principal and cuspidal blocks above fail.

## 3. Compare the same sectors, not whichever mode happens to be largest

The following table gives the certified largest magnitude in each of the
three affected twist pairs. Each number is the rounded presentation of an
outward interval of width at most 2e-8; the exact rational endpoints are
in the sector receipts. A bold entry exceeds 2 sqrt(5).

| Case | Principal 1/5 | Cuspidal 3/4 | Cuspidal 1/6 |
|---|---:|---:|---:|
| LPS (5,13) | 3.442472 | 4.246980 | 4.249721 |
| H-0 | 4.414058 | 3.708573 | 4.265016 |
| H-14 | **4.535993** | **4.495782** | 4.200627 |
| H-28 | **4.535993** | **4.495782** | 4.200627 |
| H-43 | 4.445541 | 3.785776 | 4.045150 |
| L-0 | **4.555253** | 3.564394 | 4.021900 |
| L-14 | 4.285120 | 4.013864 | **4.493959** |
| L-28 | 4.245805 | 3.876055 | **4.495672** |
| L-43 | 4.204682 | 4.259386 | 4.107880 |

The original principal pair 1/5 is not the closest sector to the
threshold; both cuspidal pairs are closer. Yet after selected
replacements it is the principal pair that crosses furthest in
magnitude, reaching 4.555252843... in L-0. This is a specific
counterexample to using the original ordering of sector maxima
to decide which sector must violate for the changed generator set.
I make no claim about a continuous perturbation path.

For the other LPS baseline, PSL(2,F_17), the exact character table has
eleven individual irreducibles. Using the exact central-factor labels
defined below, their block maxima are:

| Sector | Dimension | Max magnitude (rounded) | Regular nontrivial modes inside |
|---|---:|---:|---:|
| F01.1, trivial | 1 | 14 | excluded |
| F02.1, line | 17 | 6.000000 | 289 |
| F03.1 | 16 | 7.090170 | 256 |
| F04.1 | 18 | 6.000000 | 324 |
| F05.1 | 18 | 5.414214 | 324 |
| F05.2 | 18 | 6.828427 | 324 |
| F06.1 | 9 | 4.000000 | 81 |
| F06.2 | 9 | 4.000000 | 81 |
| F07.1 | 16 | 6.226682 | 256 |
| F07.2 | 16 | 5.184793 | 256 |
| F07.3 | 16 | 6.106067 | 256 |

Their nontrivial maximum is about 7.090169944, below 2 sqrt(13),
approximately 7.211102551. All 2,447 nontrivial modes are inside the
bound. Sector labels for the two groups are local to their respective
class tables; for example F05.1 is not a correspondence between the
PGL and PSL representations. The registered replacements belong only
to PGL(2,F_13), so I have not asserted an analogous failure result
for alterations of the PSL graph.

## 4. Derive the decomposition from the group itself

### 4.1 Class algebra

Let G be a finite group and K_i its conjugacy classes. In the complex
group algebra, the sums C_i=sum_[g in K_i] g form a basis of the center.
Their products have nonnegative integer structure constants. For fixed
g in K_k, the coefficient of g in C_i C_j is the number of h in K_i
for which h^(-1) g lies in K_j. This coefficient is constant throughout
K_k by conjugation. That gives the center multiplication matrices M_i.

I obtained the classes by explicit conjugation of every representative
by all group elements. All classes of both these groups are self-inverse.
I checked the class partition, mass identities, matrix commutativity,
and adjointness relative to the diagonal matrix of class sizes.

The complex center is isomorphic to one copy of C per irreducible
character, by the decomposition of the complex group algebra. A class
sum acts on an irreducible rho as a scalar by Schur's lemma. Its scalar
is the trace divided by the dimension of rho:

    C_i acts as z_i(rho) = |K_i| chi_rho(g_i) / d_rho.

I used the central element Z=sum_i (i+1) C_i with classes in
lexicographic representative order. These first registered weights
already give a squarefree characteristic polynomial on the center
for both groups. Therefore each distinct root alpha of that polynomial
specifies a unique irreducible; different embeddings of a rational
irreducible factor are distinct characters, not one sector.

The power basis 1,Z,...,Z^(c-1) is invertible. Solving for every C_i as a
polynomial q_i(Z) makes each scalar z_i(rho) exactly q_i(alpha).
I verify these polynomials again as matrices q_i(M_Z)=M_i. The real
character norm gives the dimension:

    d_rho^2 = |G| / sum_i q_i(alpha)^2/|K_i|.

Indeed the squared norm of an irreducible character is one and the
characters are real for these inverse-stable classes. Within every
rational factor field the denominator reduces to a positive rational
constant and the resulting dimension is an integer. The exact sum
of dimension squares is the group order. Column orthogonality, checked
for every pair of conjugacy classes by taking field traces over all
embeddings, gives the class centralizer orders on the diagonal and zero
elsewhere. The resulting character tables and the complete class
multiplication matrices are archived; no previously printed character
table was used to construct them.

### 4.2 Labels for the individual irreducibles

For a monic irreducible factor f of the characteristic polynomial of
Z, I order its real roots in ascending order, using certified rational
isolations. The identifier Fk.j means the j-th root of the k-th monic
factor, ordered by degree and then coefficient list, ascending powers.
The field factor, root ordinal and q_i give explicit exact character
values, not just a numerical identifier.

For the PGL sectors which fail, the central polynomials are as follows:

| Factor | Polynomial (variable t) | Dimension | Individual labels |
|---|---|---:|---|
| F08 | t^2 - 126t + 3462 | 14 | root 1 = principal 5; root 2 = principal 1 |
| F09 | t^3 - 202t^2 + 8475t - 72311 | 12 | roots 1,2,3 = cuspidal 2,6,4 |
| F10 | t^3 + 188t^2 + 9021t + 124951 | 12 | roots 1,2,3 = cuspidal 1,5,3 |

The determinant twist permutes the F08 roots, and maps the F09 roots
1,2,3 to the F10 roots 2,1,3, respectively. The computation of the
character table verifies this mapping in exact algebraic fields. It
does not rely on comparing approximately equal eigenvalues.

## 5. Check the classical torus names independently

After scoring the registration, I matched the derived PGL character
table against the classical split- and nonsplit-torus formulas. Source:
Rafael Plaza, *Representation Theory Methods in Extremal Combinatorics*,
University of Delaware dissertation (2016), section 2.4, Table 2.1,
[printed page 18](https://udspace.udel.edu/server/api/core/bitstreams/a1384905-fca7-4229-aa00-8598a7490809/content#page=28).
The principal series has degree q+1; the cuspidal series has degree
q-1. The split torus has order q-1 and the nonsplit torus has order q+1.
The two degree-one and two degree-q characters are also specified by
the identity, determinant class and projective-line action in that table.

In the pinned F_13 convention, the split generator is represented by
diag(2,1) (normalized matrix (1,0,0,7)), of order 12. Identify
F_(13^2)=F_13[sqrt(2)]; multiplication by a+b sqrt(2) gives matrices
[[a,2b],[b,a]]. Modulo scalar matrices use the projective nonsplit
generator (1,1,7,1), of order 14, selected lexicographically among
the generators of that torus.

Principal k takes the cyclic split character sending that split generator
to exp(2 pi i k/12), considered up to inversion; k=1,...,5.
Cuspidal k uses the nonsplit generator and exp(2 pi i k/14),
up to inversion; k=1,...,6. On split or nonsplit semisimple classes
respectively, the character formula is the sum (principal) or negative
sum (cuspidal) of the character and its inverse, and vanishes on the
other torus type. On the nonidentity unipotent class the principal and
cuspidal values are +1 and -1 respectively. This fixes the names
beyond the dimensions.

I evaluated these formulas in the common degree-12 real cyclotomic
field generated by 2 cos(2 pi/84). I matched the central eigenvalue,
then required exact equality of all character values to the derived
table. A certified root ordering resolves the embedding name.
All **225** PGL character entries agree. Recomputing the sector
polynomials from the classical torus table and the saved class walk
counts independently reproduces all **150 PGL block polynomials**.
This validates the particular names used in the result tables without
assuming them in the original computation. PSL labels remain the
derived exact central-factor and root identifiers.

## 6. Walks with a class label

Let the symmetric generator set be S and put B_rho=sum_[s in S] rho(s).
All finite-group representations can be taken unitary, so inverse
closure makes B_rho self-adjoint. The regular representation decomposes
into d_rho copies of each rho. Thus the d_rho-dimensional block appears
with multiplicity d_rho, and I can count on the block rather than the
full graph.

Expanding a power of B_rho and taking a trace gives the important
formula:

    tr(B_rho^l) = sum_words chi_rho(product of word)
                = sum_i W_i(l) chi_rho(g_i),

where W_i(l) is the number of ordered generator words of length l ending
in conjugacy class K_i. This is a refinement of the former total
closed-walk trace. I no longer discard the class of the word's product.

The GIGI native Rust walk-count primitive uses exact BigUint propagation.
I preserved the original module byte for byte
(SHA256 d3468783468fab600f2e524a6681eea941d2d673e3e3ca5d3672465342a4b824)
and added a private class-aggregation extension to collect the counts
by class after each propagation. The original single-target method is
also called and agrees on identity and a nonidentity target at each
length. This is a private adapter, not a deployed GIGI endpoint.

I counted through length 40, enough for twice the largest block
dimension 18. Every class count agrees with a second, independently
constructed Python integer propagation using right multiplication.
There are 6,601 checked class/length values (ten graphs x 15 classes x
41 lengths, and one graph x 11 classes x 41 lengths). The destination
totals equal |S|^l and the identity counts agree with the previous
full-spectrum replay. The mutation of assigning an adjacent
nonidentity vertex to the identity class changes the length-one
identity-class count while preserving the total; the true class
partition separately rejects that assignment.

## 7. Certify every eigenvalue, then compare with the full count

For each rational field factor, compute the moments

    m_j = tr(B_rho^(2j)), j=0,...,d_rho.

These are the power sums of the squared block eigenvalues. Newton's
identities reconstruct the degree-d_rho monic characteristic polynomial
of B_rho^2 over the corresponding exact algebraic field:

    c_0=1;   k c_k = -sum_[j=1..k] c_(k-j) m_j.

I also verify all higher available moments by this recurrence. Each
coefficient is represented as a reduced rational polynomial of the
central eigenvalue alpha. Its zero status is exact (zero polynomial
modulo the irreducible factor); for nonzero coefficients the selected
real embedding is isolated in rational intervals until its sign is
settled.

Because B_rho is Hermitian, every squared root is real and nonnegative.
Shift by 4(d_graph-1); Descartes' sign variations are exact on a
real-rooted polynomial, after factoring powers of the variable.
Positive roots are violations, negative roots pass, zero roots are
ties. Repeated eigenvalues are counted with their multiplicities.
The same signed coefficient procedure and rational bisection isolate
each block's maximum magnitude.

As a separate full-spectrum check, I compute the norm of the block
polynomial across all embeddings of its exact field. I use the
rational matrix of its companion operator on a field power basis.
The characteristic polynomial of that rational operator is the
product of the block characteristic polynomials over the embeddings.
Factor this integer monic polynomial and multiply its factor
multiplicities by d_rho. Summing these over all field factors recovers
the full regular squared spectrum, including the known trivial
factor. I compare every factor and multiplicity, not just the count.
This reproduces the preceding independently certified full
polynomial spectrum on all eleven graphs. The natural line block
also exactly reproduces the prior projective-line certificate.

### 7.1 Positive and negative violations

On PGL(2,F_13) every registered generator has negative determinant
square class. Let delta be the determinant character. Then

    B_(rho tensor delta) = - B_rho.

Thus the paired blocks have identical squared polynomials and opposite
signed spectra. This identity is verified by the exact field
substitution for every paired block, including the self-twisted
principal representation.

A post-scoring validation reconstructs the *signed* characteristic
polynomial directly from the saved unsquared moments and verifies
that (-1)^d P(x) P(-x) is the saved squared polynomial evaluated at
x^2. Using rational bounds just below and just above 2 sqrt(p),
I certify the positive and negative threshold counts agree at both
endpoints. There are no boundary ambiguities. All 161 individual
block checks pass.

| Pair | Positive out-of-bound member | Negative out-of-bound member |
|---|---|---|
| Principal 1/5 | principal 5 | principal 1 |
| Cuspidal 3/4 | cuspidal 3 | cuspidal 4 |
| Cuspidal 1/6 | cuspidal 6 | cuspidal 1 |

Each active pair contributes equal numbers on the two sides of the
threshold. For the 52-violation case there are 26 on each side, not
52 on one side.

## 8. A new diagnostic to watch

The initial graph study found H-43 and L-0 agree in all identity-return
counts through length seven, yet differ in the Ramanujan verdict.
The sector calculation resolves a difference much sooner. In the
principal 1/5 pair, the block trace of B^2 is 102 for H-43 and 98 for
L-0 (exact integers), even though H-43 stays inside and L-0 crosses.
The largest magnitude of that pair in L-0 is *greater*, even though
its summed squared magnitude is smaller. An aggregate energy measure
can hide a larger extreme eigenvalue. Both graphs retain their exact
single-generator character sums, and their total regular trace at
length two is unchanged; the differences in the sector moments cancel
when summed over the full regular representation.

All eight replacements preserve tr(B_rho) in every irreducible sector,
as they must from the common conjugacy-class inventory. The second
trace often distinguishes the sectors, and in some cases a later
third or fourth trace does. I have kept the complete first-change
table in the receipt. This is a diagnostic comparison of finite
operators, not a registered new stopping rule: a second moment
does not determine the largest eigenvalue.

## 9. Results and scope

All registered predictions pass:

- R1: both original LPS graphs pass in every nontrivial block; all
  161 individual blocks across 11 graphs account for every previous
  mode and multiplicity. The full-conjugation control has identical
  same-labelled block polynomials.
- R2: violations occur only in degree-12 and degree-14 irreducibles,
  in the precise pairs reported above. This was informed by the already
  known dimensions of the full factor multiplicities, but the exact
  characters, embedding labels and assignment to cases are new.
- R3: the first block trace is invariant under each replacement,
  verified in every field. Higher traces can change.

The new sector analysis therefore explains the *location* and
multiplicity of the nonabelian counterexamples. It does not establish
a uniform stability theorem for LPS families, a global arithmetic
spectral identity, or a new result about the Riemann hypothesis.
The eight cases were a matched deterministic pilot and include a
duplicate conjugate graph. The earlier fixed-point-overlap scoring
remains sensitive to that duplicate.

My next mathematical question is which mixed generator products drive
the second and subsequent sector trace differences, and whether a
small, independently justified set of character-weighted walk moments
can certify safe replacements on an *unseen* graph. An exact table of
all irreducibles now makes that test well-defined. I would separately
register such a predictor and its held-out validation rather than
inferring it from the eight observed cases.

## 10. Reproduction and evidence

No new graph selection, eigenspectrum run on additional graphs, merger
to main, or public paper release occurred. The registration is on the
GitHub research branch; these results and code are local for mathematical
review.

The preceding immutable baseline and perturbation receipts must be
available in the sibling folder lps-arithmetic-study-20261219/receipts.
The runner verifies the two result-file hashes and individual graph and
walk-file hashes. From this study's folder in PowerShell:

```powershell
Push-Location engine
cargo build --offline --release --locked
Pop-Location
python -B sector_study.py
python -B torus_check.py
python -B signed_check.py
```

The engine directory preserves the original walk implementation and
the separately inspectable class extension. Python code, exact class
tables (including complete class member lists and multiplication
matrices), the class-walk arrays, exact coefficient fields, block
counts, maximum intervals and cross-check receipts are archived.
The registered sector runner's eleven per-graph certificate times
sum to about 7.4 seconds locally, excluding construction of the
character tables, build and the post-scoring torus and signed checks.
That is a timing observation, not a performance benchmark.
