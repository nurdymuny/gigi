# Can a small spin matrix certify the ground spin?

Spin-constrained lower bounds and a classical one-magnon baseline

December 22, 2026 | Research note for review

## Decision

The integrated moment study saved considerable projected work.
Its lower-spin-only review corrects the accounting: 56.22% of
the restricted matrix proxy was saved, but the low-order-only
arm was unable to do much there. I wanted to test a lower bound
whose size depends on the number of sites, not on the dimension
of the spin eigenspace.

The new spin-constrained correlation relaxation with certified
local cuts excluded nine lower-spin rivals on 16 newly registered
primary cases and seven more on four larger cases, where a
global lower bound alone excluded none of those rivals. It did
not establish a unique ground-state spin in any case. The
registered signal (at least four of 16 unique spins plus at least
one extra lower-spin exclusion) therefore **fails**. This is
partial mathematical evidence, not a solved spin-ordering
problem.

The corrected integrated review and evidence are pushed at
b8d6a0cc. The new protocol and frozen code are 83405b08 and
afd4cb4e respectively, pushed before generating the held-out
panel. All 20 cases were drawn once, with no changes to the
protocol or cuts after inspecting outcomes. No cloud or paid
services, hardware execution or external systems.

## First, solve the sectors that do not warrant a quantum job

In the declared Pauli normalization H=sum J_ab(2P_ab-I),
let W=sum J_ab. In the one-down-spin basis, if down spin is
at i, the exchange with each incident bond moves it to the
neighbor with offdiagonal coefficient 2J. The diagonal is
W-2 sum_incident J. Thus

    H_one = W I - 2 L_J,

for the signed weighted Laplacian. The uniform vector belongs
to the fully polarized multiplet, energy W. For spin
S=n/2-1 the spectrum is exactly that operator on the
orthogonal complement of the uniform vector. Signed L_J
may have additional zero eigenvalues, so removing all
numerical zeros would be wrong.

I used the exact integer characteristic polynomial of L_J,
divided by one factor x, and isolated the largest root in a
rational interval [ell,u]. The one-magnon energy is enclosed
by [W-2u,W-2ell]. The largest observed bracket width was
1.122e-7; the protocol required at most 2 times 2^-24.
Neither one-magnon nor the polarized sector receives a
Krylov trajectory in any policy. Their bounds enter every
arm, including the unfiltered baseline. A planted connected
signed graph with an additional zero mode passes the
polynomial-quotient control.

These are polynomial-sized classical calculations, not new
quantum work. At a fixed number p of down spins the weight
space dimension C(n,p) is polynomial in n; merely removing
two high-spin sectors does not make every remaining one
asymptotically hard.

## The lower bound

For any normalized state in spin S, define the real symmetric
matrix X by

    X_ij = sum_alpha <sigma_i^alpha sigma_j^alpha>.

Its diagonal is 3. For any real w, w^T X w equals the sum of
the squared norms of the three operators sum_i w_i sigma_i^alpha
applied to the state. Consequently X is PSD. The spin relation
is

    1^T X 1 = 4 S(S+1).

Two-spin exchange has spectrum {-3,1}, so -3<=X_ij<=1.
For three spin-1/2 sites their total pair energy with unit
couplings is 2 S_triangle^2-9/2 I, so the three offdiagonal
terms sum to at least -3. For C equal to half the signed
adjacency matrix, the full exchange energy is <C,X>.

These constraints describe a relaxation: every physical
spin-S correlation matrix lies inside it, but not every
matrix in the relaxation corresponds to a physical
spin-S state. In particular an expected S^2 value does
not by itself enforce an intermediate spin. Minimizing
over the larger set is a rigorous lower bound for the
energy minimum in that actual spin sector, not a method
for constructing its physical state.

### Make the local inequalities stronger

For each cyclic window V of four or six sites and each
kappa in {-1,0,1}, set q_ab=2J_ab+kappa on every pair
within V (J_ab=0 for nonedges). This defines a small
exact exchange operator K_V=sum q_ab sigma_a dot sigma_b.
Let ell_V be any certified lower bound of its spectrum.
Then any global physical state must satisfy

    sum_{a<b in V} q_ab X_ab >= ell_V.

All windows and kappa values were fixed before the draw.
The local operators are rotationally invariant and have
even site count, so all multiplets occur in their zero-weight
spaces. I computed a numerical local eigenvalue only to
propose a rational floor; exact integer positive definiteness
of the shifted weight-zero matrix verifies the lower bound.
This is why a numerical Lanczos or SDP result alone is not
the proof. The all-window family also provides the
ordinary equal-split Anderson comparator: split each edge
coupling exactly between the windows containing it, solve
certified local lower bounds, and sum them. This latter
bound is global, not spin resolved.

## Exact dual witnesses

Write the linear pair, triangle and local inequalities as
<B_l,X>>=beta_l. For lambda_l>=0, choose real y,eta such that

    K = C - diag(y) - eta 11^T - sum_l lambda_l B_l >= 0.

Multiplying by a physical X>=0 gives the rigorous inequality

    E_S >= 3 sum_i y_i + 4 eta S(S+1) + sum_l lambda_l beta_l.

For global bounds omit eta. For singlets, PSD and
1^T X 1=0 imply X1=0. Hence only positivity of K on
1^perp is required; I use the integer coordinate basis
e_i-e_(n-1) to impose that condition, with eta=0. This
removes a numerical degeneracy of the singlet face and
does not assume that all PSD matrices are singlet states.

The numerical optimizer supplies only proposed multipliers.
Round them to rational dyadic integers with denominator
2^24, clamp lambda nonnegative, and reconstruct every
entry of the residual exactly. Move every y downward by
the same rational delta until the required residual (or
singlet compression) is positive definite by integer
fraction-free leading principal minors. This lowers the
dual objective in the known amount 3n delta. A positive
construction of K, not the optimizer's status or its
floating dual slack, certifies the energy bound.

All 244 numerical dual proposals (176 primary, 68 scale)
were certified after repair. Maximum observed loss from
the diagonal repair was 3.863e-5 on the primary panel
and 4.507e-5 on the scale panel. The remaining errors of
several energy units therefore cannot be attributed to
this small final repair. The relaxation itself has not
captured all quantum constraints.

## Upper bound witnesses

I used two deterministic highest-weight singlet product
seeds per lower-spin sector, the fixed adjacent pairs and
the maximal-weight partial matching. The latter uses the
same exact tie rule as the prior work. The chosen state
is an integer sum of basis configurations, with one down
spin in each singlet and all defects up. Total raising
annihilates it and the total weight is S; thus it belongs
to the spin-S highest-weight space. The Pauli Hamiltonian
commutes with total spin, so H^j v remains there.

Generate integer powers only through six and use exact
inner products to form the Krylov Gram and energy matrices.
For a coefficient polynomial beta, an exact Rayleigh
quotient has the form

    U(beta) = (sum_ij beta_i beta_j g_(i+j+1))
              /(sum_ij beta_i beta_j g_(i+j)),
    g_j = v^T H^j v.

Exact rational Gram-Schmidt determines true rank, with
zero norm stopping a dependent polynomial. The normalized
small projected problem is solved numerically to propose
coefficients, then those coefficients are converted to
dyadic rationals and the above quotient is evaluated
exactly. For any nonzero beta this is a legitimate upper
bound regardless of its quality as a Ritz estimate.
No exact ground-energy information flows into this
construction or the policy; no quantum evolution was
simulated for this particular study. The shared upper
trajectories are classical references; logical policy
accounting counts which prefixes would have been requested,
not an independently measured reduction in hardware or CPU
time across those policies.

Use the minimum available upper bound across sectors,
including the direct one-magnon bracket. Whenever a
certified sector lower bound strictly exceeds the current
upper bound, no global minimizer can lie there. Equality
does not exclude, and U may only decrease. If only one
sector survives, the spin ordering is certified. Refusal
to exclude is not evidence that its sector is the ground.

## Held-out comparison

| Primary policy (16 cases) | Strict lower-spin exclusions | Unique ground-spin certificates | Logical matrix proxy | Ground estimates within 0.05 |
|---|---:|---:|---:|---:|
| All lower-spin upper trajectories | 0 | 0 | 5,184 | 9 |
| Global-local | 0 | 0 | 5,184 | 9 |
| Spin constrained | 4 | 0 | 4,904 | 9 |
| Spin constrained + local inequalities | 9 | 0 | 4,560 | 9 |

The local constraints and spin relaxation improve the
available lower bound on 62 of the 72 primary lower-spin
sectors compared with global-local. Among the 48 sectors
on the independently diagonalized eight-, ten- and
twelve-site problems, the mean gap below the actual
sector floor reduces from 9.9143 (global-local) to 9.4546
(spin) to 8.0297 (spin-local). These are mean energy gaps,
not errors on the estimated ground or proof of a rate.
All nine primary lower-spin exclusions needed improved
upper bounds after the seed calculation. The bound
saves 624 of 5,184 logical matrix units (12.04%) and
42 of 360 requested extra prefix columns without reducing
the count inside tolerance. The maximum upper error,
3.6489, is also shared by all policies.

| Scale policy (4 cases) | Lower-spin exclusions | Certified spins | Matrix proxy | Accurate / 4 |
|---|---:|---:|---:|---:|
| All | 0 | 0 | 2,160 | 0 |
| Global-local | 0 | 0 | 2,160 | 0 |
| Spin | 3 | 0 | 1,984 | 0 |
| Spin-local | 7 | 0 | 1,688 | 0 |

The scale results are diagnostic. The bound remains
valid when the energy estimate is inaccurate, but it
does not supply what the upper calculation lacks.
The strongest bound was strictly better than global-local
on 24 of 30 scale lower-spin sectors.

There is another important qualification: the nine primary
lower-spin exclusions comprise seven two-magnon, one
three-magnon and one four-magnon (singlet at n=8) sector.
The scale exclusions comprise four two-magnon, two
three-magnon and one four-magnon sector. A fixed low
magnon count still has polynomial-sized weight spaces.
Solving one-magnon directly improves the study's baseline,
but this result does not yet establish decisive pruning
in exponentially growing spin sectors.

One concrete singlet result, spin-bound-n8-01, is a
nontrivial exception to high-spin-only pruning. The
spin-local lower bound for S=0 is approximately -32.3449,
and an improved upper bound from another spin excludes
it strictly in round four (see exact fractions in the
receipt). Spin 1 and spin 2 remain; I cannot use that
single successful singlet exclusion to claim that the
ground spin is proved.

## Cost and the limiting issue

Primary totals in seconds (single local timed pass):
certified one-magnon brackets 0.306, local cuts and
Anderson 0.958, all four lower-bound relaxations 2.784
(optimizer 2.242 and exact repairs 0.227), complete
upper-reference library 0.674. The separately timed
direct numerical sparse ground estimates total 0.168.
The four scale cases cost 0.181 for the one-magnon
brackets, 0.348 for local cuts, 4.614 for lower
relaxations, 1.792 for upper references and 1.447 for
direct numerical ground solves. Exact certification
and numerical estimation are different outputs, and
these timing observations are not a speed claim.

A read-only retrospective ceiling helps diagnose the
failure. If I substitute the recorded numerical ground
floor (plus a small 1e-7 margin) as an oracle U, the
spin-local bound still excludes only nine lower-spin
sectors on the primary panel and eight on the scale
panel. It uniquely identifies zero ground spins in
both. These are descriptive comparisons of old bounds
against recorded numerical references, not new
certifications or a changed policy (diagnosis.py). Improving the upper
bound alone would not fix the observed failure.

The next meaningful mathematical question would be
whether a stronger physical constraint, not simply more
Krylov columns, improves the unresolved lower bounds.
For example, shared local reduced-density-matrix PSD and
overlap consistency can retain constraints beyond pair
correlations, and exact dual feasibility is still
replayable. For intermediate spin a constraint on the
variance of S^2, rather than its expectation alone,
would be a different, higher-moment condition. Neither
is implemented or claimed here. Stop on this panel;
do not invest in a further scale-up on the current
feasibility result alone.

## Review packet

The registered source, 20 case ledgers, local eigenvalue
certificates, explicit rational dual residual witnesses,
one-magnon polynomials and root brackets, upper Krylov
moments and exact coefficients, numerical references,
full policy histories, controls, verification and hash
manifest accompany this note. Independent verification passed:
1,952 local spectral certificates, 244 dual certificates,
408 exact upper witnesses, 143 strict exclusion records across
all policies, 44 exact spin characteristic polynomials on the
small cases, and 224 isolated one-magnon roots counted with
multiplicity on the held-out panel. It independently rebuilt
maximum-weight seed matchings using a weighted matching
algorithm with dummy sites and exact integer lexicographic
tie bits, and applied the exchange permutation rather than
the original bit-update formula to check every upper moment.
All certificates and policy decisions reproduced.

Run python -B verify.py on a scratch copy for the independent
certificate replay; diagnosis.py only compares the existing
numbers. The frozen solver run uses already installed CVXPY
with CLARABEL or the registered SCS fallback, and SciPy/SymPy,
with single-thread BLAS. The manifest verifies the saved
review packet without new scientific computation. This is an isolated
mathematical feasibility study, not a new GIGI production
endpoint or submitted competition result.
