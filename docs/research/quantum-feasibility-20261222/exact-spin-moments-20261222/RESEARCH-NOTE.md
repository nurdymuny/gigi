# How much should an exact moment cost?

Direct spin multiplicity matrices and half-power traces

December 22, 2026 | Research note for review

## Result at a glance

The adaptive spin study established that exact symmetry certification can
remove substantial projected eigensolver work. It did not establish that
obtaining the certificates is economical. I went back to the moment
calculation itself and asked whether I could remove repeated work without
changing a single moment value.

**I can reproduce exactly the required moments much more cheaply than
the original adapter. I cannot yet beat the classical ground-energy
benchmark.** This distinction determines the next step.

The earlier adaptive study, note and evidence were pushed at 228da61e.
The present registration was pushed at 369850e4 and the frozen
implementation at 4dbaa0fc before the new data were drawn. The 36 archived
cases were reproduced first; then 24 new primary and six new scale cases
were evaluated, with no changes to the moment order or panel. The run
used local CPU only and no paid services or hardware. This is not a
quantum-device run or an application to Quantum+X.

## Preregistered decision

| Gate | Result | Verdict |
|---|---:|---|
| Exact moments and independent intertwining | All pass | PASS |
| At least 2x cheaper than original GIGI adapter, ten spins | 98.86x | PASS |
| At least 2x cheaper than optimized exact comparator, ten spins | 1.22x | FAIL |
| Full acquisition no slower than direct numerical classical ground solve, ten spins | 8.08x slower | FAIL |

The exactness is the main mathematical result. The first performance
comparison is substantial, but most of that gain is also available to
the conventional optimized exact half-power comparator. The combined
registered cheaper-moments gate and the separate practical cost hurdle
both fail. No thresholds are relaxed, and the competition question
remains open.

## A smaller representation of the same operator

Take an even number n of spin-1/2 sites. My finite model is

    H = sum_ab J_ab (2 P_ab - I),     M = 3 sum_ab |J_ab|,
    A = M I - H,

where P_ab exchanges spins a,b. This equals the original Pauli
normalization H=sum J_ab(XX+YY+ZZ). The single-bond eigenvalues
are 1 and -3, so A is PSD on the physical spin space.

The old method computed t_m(j)=tr A_m^j for all nonnegative weight
spaces and obtained a spin multiplet's counting moments by subtraction,
mu_S(j)=t_S(j)-t_(S+1)(j). This identity is exact because the system
commutes with total spin. Each copy of spin S contributes one state
to each applicable magnetization. But it asks for multiple nested
matrix calculations.

Instead, I use a highest-weight basis directly. Put p=n/2-S. Pair
2p sites into p noncrossing arcs, with no arc enclosing an unpaired
site. Each pair is an unnormalized singlet, and each unmatched spin
is up. With the zero-based sites, orient every singlet from its
even-numbered endpoint to its odd-numbered endpoint. Every admissible
arc connects opposite parity, since its interior consists entirely
of paired sites.

There are C(n,p)-C(n,p-1) such diagrams: read their right endpoints
as closing steps of a ballot path, pairing each closing step with
the last unmatched opening step. Any remaining openings are
unpaired sites. The usual reflection count of invalid prefixes
subtracts C(n,p-1) from C(n,p). Each diagram is annihilated by
the total raising operator, since singlets are annihilated and
the remaining spins are already up. Its weight is S.

For independence, expand in the ordinary bit basis. Order the
down-spin masks by their integer value. The largest mask in each
diagram is the set of its right endpoints, with coefficient +1 or
-1. Every other term moves at least one down spin from a right
endpoint to its lower-index left endpoint. The largest masks are
distinct, because the stack reconstruction from closing steps is
unique. This supplies a triangular pivot matrix with diagonal ±1.
The dimension equals the spin-S multiplicity, so the link states
are a basis of the highest-weight space, not just a set of trial
states. Its spectrum counts each multiplet exactly once.

### Adjacent and distant exchanges

Let U_i be twice the singlet projector for adjacent sites i,i+1.
Then P_i=I-U_i. On the link basis, U_i has an integer graphical
action:

1. Two unpaired sites give zero.
2. If the sites are already paired, multiply that state by two.
3. Otherwise pair the adjacent sites and pair their old partners,
   or leave the old partner unpaired if one site was originally
   unpaired. The coefficient is +1 in the even-to-odd orientation.

The sign in the third case can be derived directly. Write the
singlet coefficients as epsilon(up,down)=1, epsilon(down,up)=-1,
with zero diagonal. For adjacent even i and odd j in distinct pairs
(i,b),(a,j), contracting the local singlet gives

    sum_xy epsilon(x,y) epsilon(x,b') epsilon(a',y)
      = epsilon(a',b').

Here a',b' are the spin labels on the partner sites a,b. The
result is the oriented pair (a,b) with positive coefficient.
The opposite ordering of i,j has the same projector; one
unpaired site gives the corresponding up-spin contraction. For
the already linked case the singlet's squared norm is two. This
is the standard exchange/link-pattern algebra used here as an
implementation, not a claimed new representation theorem.

For a distant exchange use the transposition word

    P_ab = P_a P_(a+1) ... P_(b-1) P_(b-2) ... P_a.

It applies without a special boundary convention, including
the longest wrap edges in the ring. These operators assemble an
integer A_S directly. Because the basis is generally nonorthogonal,
the matrix is not generally symmetric. It is similar to the
physical highest-weight restriction, so traces of every power
are invariant under this change of basis.

## Half the walk length

The old signed lift obtains exact nonnegative walk differences
through order 12. Independently of the spin basis, all traces
through that order can be obtained using only six steps in each
direction. For the coordinate vector e_i and any real matrix B,

    tr B^(2r)   = sum_i (e_i^T B^r) (B^r e_i),
    tr B^(2r-1) = sum_i (e_i^T B^(r-1)) (B^r e_i).

Both are just associativity of matrix multiplication followed by
the sum of the diagonal. When B is symmetric, there is no need
to propagate both directions. When B is nonsymmetric, a squared
row norm would be wrong; the row and column must be contracted
against one another. A planted triangular matrix with diagonal 2,3
and off-diagonal 5 detects that mistake (the second trace is 13,
not 38). For a direct integer sparse update, I can carry signed
coordinates without embedding them into a double cover.

The implementation uses the maximum absolute row/column sum B0 to
justify fixed-width operations when B0^6 fits i64; otherwise every
update is checked. Products for trace contraction use i128 with
checked accumulation. If the fixed-width calculation refuses, the
whole block is recomputed with BigInt. This is important in a
nonorthogonal basis: the physical operator norm does not bound the
entry norm of the coordinate matrix. The deliberate overflow
fixture exercises the BigInt route. None of the actual panel
blocks required it.

## Evidence of exactness

The release build and four planted unit tests passed offline:
two-spin positive and negative couplings, nonsymmetric trace,
overflow fallback and nonlocal/wrap exchange. The older signed
walk and refusal fixtures also passed.

The direct link and direct magnetization methods reproduced all
2,184 spin moment entries on the 36 archived inputs, with the
original bytes pinned. The 30 new cases have 2,132 distinct spin
moment entries, each verified between the two exact methods.
All 24 primary cases additionally agree with the original native
GIGI walk-based method on every repetition.

For the independent audit, let L be the matrix whose columns are
the expanded highest-weight link tensors. I build the weight-space
operator independently by applying 2 SWAP-I to each ordinary
tensor bit state. Every column, not a sample, satisfies

    A_weight L = L A_spin.

The verifier checks the triangular pivot and raising identity
and all 13,296 columns on the fresh panel, including the scale
cases. This independently verifies the local reconnection signs,
long transposition words, representation and block matrices.
On all 16 fresh six/eight-site problems the full exact integer
characteristic polynomial is also reconstructed from the
magnetization blocks; its spin quotient yields the moments by
Newton identities. Two archived fixtures receive the same
characteristic-polynomial check. The larger positive results
do not depend on numerical eigensolver values.

## Work and time: three different questions

The sums below are seconds, using the three per-case medians for
each primary size. For the larger cases there was one timed
execution per case. End-to-end includes process launch and parsing
for the Rust prototypes, and native matrix construction, adapter
queries and subtraction for the original. The ground comparator
includes sparse assembly and the fastest validated dense or sparse
numerical solve per case (dense only tested through ten sites).

| Sites | Cases | Original GIGI | Optimized exact mag | Exact spin | Direct ground |
|---|---:|---:|---:|---:|---:|
| 6 | 8 | 0.2908 | 0.05758 | 0.06491 | 0.002532 |
| 8 | 8 | 1.1731 | 0.07789 | 0.08505 | 0.005429 |
| 10 | 8 | 13.3667 | 0.14838 | 0.13521 | 0.016743 |
| 12 | 4 | not run | 0.53729 | 0.30229 | 0.018577 |
| 14 | 2 | not run | 2.87989 | 1.58003 | 0.038251 |

The 10-site original-to-candidate 98.86x reduction is for the
whole measured acquisition. The same conventional signed half-power
method, without changing the magnetization representation at all,
already reduces the original time by about 90x. The gain from
the new representation must be evaluated against that latter
method, not just advertised against the old adapter.

For that comparison, both compiled arms use the identical half-power
kernel and build. Their internal timings and propagation counts
show where the candidate spends its time.

| Sites | Mag internal | Spin internal | Mag / spin | Mag multiply-adds | Spin multiply-adds |
|---|---:|---:|---:|---:|---:|
| 6 | 0.001507 | 0.002343 | 0.64x | 183,206 | 57,657 |
| 8 | 0.007495 | 0.010180 | 0.74x | 2,580,424 | 1,033,311 |
| 10 | 0.073020 | 0.059722 | 1.22x | 34,257,600 | 15,426,248 |
| 12 | 0.471389 | 0.261154 | 1.81x | 203,089,856 | 103,640,710 |
| 14 | 2.854888 | 1.555355 | 1.84x | 1,065,220,162 | 624,216,914 |

These counts are sparse propagation multiply-adds, not the entire
instruction or operation count; the dot contractions are recorded
separately. The link basis is exact and has substantially fewer
coordinates, but it need not be orthogonal or equally sparse.
For ten sites the sum of the magnetization dimensions is 638 per
case; the direct spin sum is 252. The ten-site propagation work
falls 55.0%, and its trace portion takes 0.022642 s rather than
0.066014 s, approximately 2.92x faster. The link construction,
however, takes 0.035864 s rather than 0.005704 s. The removed trace
work is partly paid back in representation assembly. For six
and eight sites the total internal spin algorithm is slower.

The eight ten-site direct ground calculations take only 0.016743 s
in total; the spin acquisition is 8.08x slower end-to-end even
before the upper-bound and certificate workflow. Even stripping
process overhead, the internal acquisition is approximately 3.57x
slower. At fourteen sites the two link acquisitions combined take
1.580 s versus 0.03825 s for the numerical sparse ground solves,
41.3x slower. These larger eigsh solves have small numerical
residuals, not independent exact ground-energy certificates.
No speed crossover with classical ground calculation is established.
The two methods also give different information: an exact all-sector
moment ledger is richer than one approximate ground energy, but this
workflow is being proposed specifically to find that energy.

## Where I would make the next change

The next lever should not be merely faster enumeration of large
matrices. There is an exact way to obtain the first moment orders
without enumerating the spin Hilbert space at all.

For a permutation pi of the sites, its trace on the down-spin weight
space with p down spins counts the bit states fixed by that permutation.
A fixed state must be constant along each permutation cycle. Hence

    F_pi(z) = product over cycles c of (1 + z^|c|).

Its weight-space trace is [z^p] F_pi(z). Since permutations commute
with total spin, the trace on the spin-S multiplicity space is

    chi_S(pi) = [z^p] F_pi(z) - [z^(p-1)] F_pi(z),
    p = n/2-S,

with the coefficient at -1 defined to be zero. This obtains the
character exactly from a cycle type, no basis construction.

For example, let C=M+sum J and B=sum J_e P_e, so A=C I-2B.
Let d=chi_S(identity), h=chi_S(one transposition). Write
W=sum_e J_e, Q=sum_e J_e^2; let O and D be the sums of J_e J_f
over unordered distinct pairs of interacting edges that respectively
share one endpoint or are disjoint. Then

    mu_S(0) = d
    mu_S(1) = C d - 2 h W
    mu_S(2) = C^2 d - 4 C h W
              + 4 (d Q + 2 O chi_S(3-cycle)
                         + 2 D chi_S(two disjoint transpositions)).

This follows because a repeated transposition is the identity, two
sharing one endpoint compose to a 3-cycle, and two disjoint ones
compose to two 2-cycles. The moments are unnormalized and retain
all multiplet counts. It is an elementary exact derivation and
a proposed method, not a numerical result of the present run.
For higher orders one can group signed weighted permutation words
by connected support and cycle structure. Naive word enumeration
grows exponentially with order, so such grouping must be compared
against this optimized baseline rather than assumed cheap.

There is evidence for concentrating on those early orders. Counting
the existing adaptive primary ledger descriptively, 38 of the 110
spin exclusions used order two, 30 used order four, and 24 used
order six; only three needed order twelve at their recorded
exclusion. That is not a proof of a cheaper sequential schedule:
earlier U values and improvements can change which order is
needed first. A future registered adaptive method could start with
the direct character formulas, purchase exact higher moments
only when lower-order evidence is inconclusive, and charge any
recomputation or storage to a common resource ledger. Its critical
success criterion is not merely more exclusions, but whether the
complete process closes the classical cost gap with no changed
accuracy or false certificates. No such new run was made here.

## Reproduction and status

The prototype is an isolated Rust crate, not a modification of
GIGI's public query engine. Build/test logs, panel, all 30 timing
receipts, the 36 archive comparison records, exact independent
audits, source, and verification are provided in this folder.
The original Rust walk primitive and archived experiments remain
unchanged. The SHA256 manifest protects the complete review packet.
All gates and timing medians were independently checked from
receipts by verify.py. No further panel or experiments until
author review.
