# Irreducible symmetry sectors of the LPS generator experiment

December 19, 2026 | Pre-run registration

I want to determine which irreducible sectors cause the exact threshold
violations of the generator perturbations, and compare the same sectors
against the original Lubotzky--Phillips--Sarnak graph. This is a follow-up
to the registered nonabelian arithmetic graph study, not a blind
prediction of the already observed full-spectrum counts.

## Pinned inputs

Use only the two original LPS baselines (p,q)=(5,13), (13,17), the entire
conjugation control, and all eight registered relative replacements on
PGL(2,F_13). Preserve their names, normalized matrices, group convention
and multiplicities. No new generator selection. The preceding
registration SHA256 is
00f5cb6f58a1e3dec2e37ac4ab98d1872068b9faf558d451b4a3c8b3e4ebb319f;
baseline receipt SHA256
7720f0308e868cfbe2fb3a6483dd15e939852821826f2869dd45fe119d53446a;
perturbation receipt SHA256
a0f5c321bd8e2a43ffacd955be2eee05f62ba23c6a8280992f8806fc40b519ab.
The stored graph and walk hashes in those receipts must match the input
files. The existing full nontrivial squared spectra and counts are
independent references, not inputs to sector construction.

Source for the graph definition and baseline theorem:
Lubotzky--Phillips--Sarnak, Ramanujan graphs, Combinatorica 8 (1988),
261-277, DOI 10.1007/BF02126799, sections 2 and 4.

## Exact representation calculation

Let G be the finite projective matrix group constructed in the preceding
study, K_0,...,K_{c-1} its conjugacy classes ordered by lexicographic
representative (identity class explicitly identified, not assumed first).
Let C_i be the sum of elements of K_i in the rational group algebra.
Construct the integral center multiplication matrices M_i by counting,
for every representative g of K_k, the number of h in K_i with h^-1 g
in K_j. This gives the coefficient of g in C_i C_j and hence M_i[k,j].

**S0.** Verify each conjugacy class partition by explicit conjugation,
sizes, identity and inverse class, commutativity of every pair of central
multiplication matrices, weighted adjointness with weights |K_i|,
and all class-product mass identities. Both groups are expected to have
self-inverse classes; refuse rather than assume a real character table
if this check fails. Check class counts and the dimension sum below.

Find a central element Z=sum z_i C_i with completely simple spectrum on
the center. Try weights i+1 first; if the characteristic polynomial is
not squarefree, successively use z_i=b^i for b=2,3,5,7,11,13,17.
Refuse if none separates all characters. Let F be the characteristic
polynomial of multiplication by Z on the center. Verify the power basis
1,Z,...,Z^(c-1) is invertible and solve exactly for polynomials
q_i(t) with C_i=q_i(Z). Independently test q_i(M_Z)=M_i for each i.
The roots alpha of F index individual complex irreducibles (not merely
rational orbits). At such a root, q_i(alpha) = |K_i| chi_alpha(g_i)/d_alpha.

For each irreducible rational factor f of F, compute all q_i mod f.
Using the character norm identity and the real classes, solve in
Q[t]/f for

    d_alpha^2 = |G| / sum_i q_i(alpha)^2/|K_i|.

The denominator must be a positive rational constant in this field;
d_alpha must be a positive integer. Verify sum over factors of
deg(f)*d_alpha^2 = |G|. Extract the exact characters
chi_i = d_alpha q_i/|K_i| in each field. Check all dimensions, identity
values, and the two one-dimensional characters on PGL (trivial and
determinant square class); PSL must have only the trivial one. Compare
all weighted exact character column inner products by field traces
against the class centralizer orders. No assumed table of named
irreducibles enters the computation.

**Sector labels.** The exact central factor (monic coefficients) and the
ascending real root ordinal of alpha distinguish all irreducibles. Isolate
each root in rational intervals with exact arithmetic. Include dimensions,
determinant-twist pairing for PGL and character values on class
representatives. Identify trivial, sign, and the projective-line
nonconstant character directly from their values. Do not infer named
irreducibles from dimension alone.

## GIGI class walk moments

The existing private replay used the unchanged native GIGI
WeightedWalkGraph::counts_through (module SHA256
d3468783468fab600f2e524a6681eea941d2d673e3e3ca5d3672465342a4b824).
For this study, use a private extension of that module which accumulates
the same BigUint propagation by a supplied class partition at each step.
Preserve the original module and pin the extension separately. It is a
local adapter, not a new deployed verb. The old target-based method must
also run on identity and one nonidentity representative, and the
extension's singleton/selected target counts must agree. Compute all
class counts W_i(l) through l=40, enough for twice the largest sector
dimension expected here; refuse if a discovered dimension exceeds 20.

**S1.** Independently accumulate Python integer right-multiplication
walks by class; compare every class/length count, total d_graph^l,
selected-target values and identity with the previous full walk receipt.
Use group multiplication, not adjacency eigenvalues. Test a planted
partition mutation by moving a nonidentity one-step neighbor to the
identity class: the class count at length one must change, while the
total is unchanged. Reject that partition in the class-validation gate.

## Sector spectra and comparisons

For the sector with character chi_alpha, the generator adjacency block
B_alpha=sum_[s in S] rho_alpha(s) is Hermitian by inverse closure. Its
trace moments of the squared operator satisfy

    m_j(alpha) = tr(B_alpha^(2j)) = sum_i W_i(2j) chi_alpha(g_i).

Compute these in Q[t]/f to j=d_alpha, and reconstruct its monic
degree-d_alpha polynomial of squared eigenvalues by exact Newton
identities. The regular representation contains d_alpha copies of
the block, so each root multiplicity is multiplied by d_alpha when
reporting physical graph counts. Include repeated roots; no assumption
of simple block eigenvalues is permitted.

**S2.** For each real root alpha, count root signs of that polynomial at
4(d_graph-1) using exact zero coefficient tests and rational interval
sign enclosure of nonzero coefficients in Q(alpha). Use Descartes for
real-rooted polynomials, including zero roots and multiplicities.
Compute certified magnitude bounds by dyadic bisection for comparison
with the original LPS sector. All sign enclosures must close; any
unresolved result is reported and not silently replaced with floats.

**S3.** Independently reconstruct the rational norm of each field
polynomial by the rational characteristic polynomial of its companion
acting on the field basis. Factor the norm and combine multiplicities
weighted by d_alpha. Every factor and multiplicity must equal the
preceding full squared-spectrum certificate after including the known
trivial factor (x-d_graph^2). Also compare summed sector threshold
counts with the previous exact totals, and compare the line action
factor. Verify determinant-twist pairing on all PGL characters and
that squared block polynomials agree in paired embeddings. The whole
conjugation control must reproduce each same-labelled polynomial.

## Predictions (informed by previously known counts)

R1: all nontrivial sectors pass the bound on both LPS baselines and the
common-conjugation control, and every mode across the eleven graphs
is accounted for by S0--S3.
R2: the relative replacements produce violations only in dimensions
12 and/or 14 on PGL(2,F_13), not the degree-13 or one-dimensional
sectors. This is informed by the full factor multiplicities 24 and 28
already observed; the exact character labels and block locations remain
to be determined.
R3: in each matched PGL sector the trace of the *unsquared* block
is invariant under replacing a pair by its conjugate, because its
character sum is unchanged. Squared/higher moments can differ; record
the first difference in each changed sector through the available
moment data.

Report all eleven graphs, all individual irreducibles, their exact
character labels, local and weighted counts, maxima, and any failed
prediction. No inference about an arithmetic limit, a global L-function,
or the Riemann hypothesis. No newly selected perturbations.
