# Which Spin Is Lowest?

## Exact sector certificates from overlapping local density matrices

December 22, 2026. Follow-up to the spin-constrained correlation study.
Registration: `000cd070406ce87666a3f3465ef3d87bb503c14b`.
Frozen implementation: `7b790ea7`. Both were pushed to the same research
branch before drawing or solving the new panel. No cloud or hardware work.

### 1. Question and verdict

Suppose I can estimate the lowest energy of a Hamiltonian without knowing
the total spin of its ground state. Can I certify the spin without solving
every spin sector? The earlier correlation relaxation excluded several
rivals but never left a single sector standing. This time I ask for more
than a mutually consistent table of two-site correlations: every six-site
window must have a physical density matrix. I also test whether requiring
overlapping windows to agree on their entire shared density matrix is
worth more than tying their pair correlations alone.

Both registered mathematical targets passed. On 12 fresh primary
Hamiltonians, the strengthened policies certified a unique ground-state
spin in seven, compared with zero for the previous lower-bound policy.
They excluded 28 lower-spin sectors instead of seven. Full spin-specific
overlap consistency improved the mean lower-bound gap by another 15.4%
but did **not** add another ground-spin certificate or lower-spin exclusion
on this panel. The four larger cases produced no unique spin certificate.
The method is more informative, not faster than the classical ground solve
on these instances, and it establishes no quantum advantage.

### 2. Mathematical model

Use the same convention as the preceding study: n spin-1/2 sites, a real
exchange Hamiltonian H = sum_(i,j) J_ij (sigma_i dot sigma_j), and total spin
S_tot = (1/2) sum_i sigma_i. The exchange operator is O_ij = 2 P_ij - I,
where P_ij swaps the two tensor factors. H commutes with total spin; write
E_S for its lowest eigenvalue at fixed S. The polarized sector has energy
sum J. The one-magnon highest-weight sector is represented by the signed
weighted Laplacian on the orthogonal complement of the constant vector:
H = (sum J) I - 2 L. Both sectors are handled directly, including exact
root brackets in the latter. Neither counts as a lower-spin gain.

The previous global real correlation matrix X has X_ij = <O_ij> for i != j,
X_ii = 3. It is positive semidefinite by the expectation of
sum_a (sum_i c_i sigma_i^a)^2. Expanding S_tot^2 gives
sum_(i,j) X_ij = 4 S(S+1). The previous pair and triple inequalities and
exact local cuts are retained. These necessary conditions alone do not
represent every physical correlation matrix exactly.

For each cyclic window C of six sites, introduce a trace-one PSD matrix
rho_C with tr(rho_C O_ij) = X_ij on pairs inside C. For a lower-energy state
at fixed S, one may average its full density with its complex conjugate
and twirl under common SU(2) rotations. Both preserve the energy and
total-spin support; the resulting reduced matrices are real symmetric and
rotation-invariant. Their existence proves that the relaxation contains
the correlations of a physical sector ground state.

A further necessary condition follows from coupling the window spin j
to the remaining n-6 sites of spin j'. Clebsch--Gordan addition requires
|j-j'| <= S <= j+j', with j' <= (n-6)/2. Consequently we can delete all
window blocks outside

    max(0,S-(n-6)/2) <= j <= S+(n-6)/2,

with the appropriate local spin parity. This restricts support, not just
an average of the local spin-squared operator. In the spin-independent
global relaxation, all blocks remain available.

### 3. Rational representation of the local matrices

There is no need to solve a full 64 by 64 cone for every window. For m
sites, choose the integer noncrossing highest-weight link basis B_p with
p singlet pairs, j=m/2-p and highest-weight multiplicity
binom(m,p)-binom(m,p-1), taking binom(m,-1)=0. With lowering operator S_-,
define W_t = S_-^t B_p/t! for 0 <= t <= m-2p. Each W_t is integral;
the ladder identity is

    W_t^T W_t = binom(m-2p,t) B_p^T B_p.

Let D_p be a real symmetric PSD coefficient matrix, and set

    E_p(D_p) = 1/((m-2p+1) 2^p)
               sum_t W_t D_p W_t^T / binom(m-2p,t).

This is a rational, positive map onto the invariant PSD block at spin j:
normalizing the highest weights would merely change coordinates by an
invertible congruence, and invariant operators are identical in normalized
magnetic components within each spin representation. In particular
tr E_p(D_p) = tr(D_p B_p^T B_p)/2^p. The trace metric is positive definite.
For m=6 the four multiplicity cone sizes are 1, 5, 9 and 5, in descending
spin order. The density is the sum of these maps over allowed p. No
irrational basis transformation enters the exact certificate.

### 4. What full overlap adds

For windows C,D, let L=C intersect D. Require

    tr_(C\L)(rho_C) = tr_(D\L)(rho_D).

One-site reduced matrices are I/2, and an invariant two-site matrix is
determined by trace and the expectation of the pair exchange. For larger
intersections, equality of all symmetric highest-weight matrix elements
in each spin block implies equality of the two complete invariant
marginals: the basis spans each highest-weight multiplicity, and lowering
extends the equality to all magnetic components. The implementation ties
each intersection to one reference containing window; transitivity gives
the pairwise equalities. The operators for these constraints are integer
bilinear observables lifted to each participating six-site window.

There is a simple control in which pair-only consistency cannot see the
disagreement. On six sites let Q=(sigma_0 dot sigma_1)(sigma_2 dot sigma_3)
and rho_+/-=(10 I +/- Q)/640. They have trace one and are positive definite
because ||Q|| <= 9. Orthogonality of tensor Pauli strings proves all pair
expectations match, yet the marginal on sites 0,1,2,3 differs. The archived
test found nine differing overlap observables. A separate planted
physical eight-site singlet passed 36 overlap-pair checks and all local
spin support checks. Local consistency is nevertheless only necessary;
there is no claim that these local matrices always admit a common global
extension.
### 5. Exact certificates, not solver verdicts

Let C_X be the symmetric objective matrix, with entries J_ij/2 on both
orientations of an edge, so <C_X,X> = energy. Write the previous inequalities
as <B_l,X> >= beta_l. Use free equality multipliers y_i for diag X, eta
for the total-spin sum, a_C for tr rho_C=1, u_Cij for each pair tie, and h
for each oriented overlap comparison. The inequality multipliers lambda_l
are nonnegative. Define residuals

    K_X = C_X - diag(y) - eta 11^T - sum_l lambda_l B_l
              - sum_Cij u_Cij E_ij,

    K_C = -a_C I + sum_ij u_Cij O_ij
              - sum_out h F_C + sum_in h F_C,

where <E_ij,X>=X_ij and F_C is the appropriate lifted overlap observable.
If K_X is PSD (or PSD on the constant-orthogonal space for a singlet) and
E_p^*(K_C) is PSD in each allowed cluster block, then

    L = 3 sum_i y_i + 4 eta S(S+1)
        + sum_l lambda_l beta_l + sum_C a_C

is a lower bound for E_S. To see this, pair the residuals with the physical
X and all D_p. The pair and overlap multiplier contributions cancel exactly;
the PSD terms and inequality slack contribute nonnegative quantities.
For the singlet, X 1=0 follows from PSD and 1^T X 1=0. Omit eta in the
spin-independent bound. The statement is weak duality, not an assumption
that the convex optimum equals the true ground energy.

CLARABEL supplies candidate dual multipliers. Round them to integer
multiples of 2^-24 with lambda clipped to nonnegative. Reduce y by a common
shift, which adds a positive diagonal correction to K_X. Reduce each a_C
by its own common shift, which adds a positive trace metric to every
allowed local block. Demand exact positive principal minors of the
integer-scaled residuals; the audit separately reconstructs them and
uses rational LDL. The repaired objective, not the floating proposal,
is the bound. All 164 RDM proposals were repaired and independently
verified. Of these one had numerical status `optimal_inaccurate`; it
received no exemption. The largest repair loss was 0.000068784 energy
units. None of these checks depends on the accuracy of the ground eigensolve.

For the upper bound U, reuse the earlier integer highest-weight Krylov
witnesses and exactly replay their rational Rayleigh quotients. The
strict inequality L_S > U excludes S from containing a global ground
state. If all other spins are excluded, the remaining spin is certified,
even if the energy is not known to comparable accuracy. A surviving
spin is not necessarily correct when multiple spins remain.

### 6. Frozen panel and controls

The seed `2026122207` generated four cases each at n=8,10,12 and two
each at n=14,16. Ring and next-nearest edges have independent weights
drawn uniformly from {-3,-2,-1,1,2,3}; all 16 labeled edge lists are
distinct from six previous panels. The panel SHA-256 is
`5a79e4797a0a3fe3a7fe5666319ef8a6aba3fdc3ab299dda3dba3ab71296c910`.
No redraw, new threshold, or post-outcome change to the policy.

Four policies use the same seeds, direct easy-sector treatment, candidate
ordering, and upper-witness budget at prefixes 2,4,6:

- All: no exclusions or adaptive skip from lower bounds.
- Baseline: prior spin-local correlation and exact local-cut bounds.
- Pair: baseline, a shared global (spin-independent) full-overlap bound,
  and a spin-specific six-site RDM with tied pair correlations and its
  allowed local spin support.
- Overlap: everything in Pair, plus a spin-specific full-overlap RDM.

These are maxima of applicable certified lower bounds. In particular,
the Pair policy already receives the global-overlap bound; the controlled
last comparison measures additional *spin-specific* overlap constraints.
The first RDM improvement changes both the local density representation
and spin support; it does not isolate the separate contribution of support.

### 7. Results

Primary: 12 cases, 48 lower-spin sectors. A lower-spin sector here means
S <= n/2-2; the fixed-two-magnon cases are still polynomial-sized and
should not be confused with asymptotically deep-spin difficulty.

| Policy | Unique spin | Lower-spin exclusions | Total exclusions | Upper within 0.05 | Matrix proxy | Prefix columns |
|---|---:|---:|---:|---:|---:|---:|
| All | 0 | 0 | 0 | 4 | 3456 | 240 |
| Baseline | 0 | 7 | 31 | 4 | 2992 | 210 |
| Pair | 7 | 28 | 52 | 4 | 1544 | 112 |
| Overlap | 7 | 28 | 52 | 4 | 1544 | 112 |

The mean gap from the independently calculated numerical sector floor to
the certified lower bound was 6.601486 (baseline), 1.097358 (pair), and
0.928333 (overlap). Relative to pair, overlap decreased this mean gap by
15.4029%; it strictly sharpened 46 of 48 bounds. Relative to baseline,
overlap sharpened all 48 and added 21 lower-spin exclusions. The extra
exclusions vs pair were zero. The seven unique spin labels agree with the
independent numerical ground-spin calculation, but are established by
the exact strict inequalities, not the numerical match.

| Magnon index n/2-S | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|
| Baseline exclusions | 7 | 0 | 0 | 0 | 0 |
| Pair and overlap exclusions (each) | 11 | 7 | 5 | 3 | 2 |

Seventeen of 28 exclusions lie beyond even two magnons. This is the
signal sought after the cycle-moment study, whose early decisions were
concentrated in the polarized and one-magnon sectors.

| Certified case | Total spin S | Upper energy error (numerical) |
|---|---:|---:|
| rdm-n8-01 | 0 | 0.000607 |
| rdm-n8-02 | 1 | 0.201755 |
| rdm-n8-03 | 1 | 0.012948 |
| rdm-n10-01 | 1 | 0.047132 |
| rdm-n10-02 | 1 | 0.132419 |
| rdm-n10-03 | 2 | 0.136189 |
| rdm-n12-00 | 1 | 0.083234 |

For example `rdm-n12-00` has spin 1 (five magnons) certified by the
full-overlap arm; its smallest certified rival margin exceeds 0.0607.
Its upper energy error relative to the numerical reference is about
0.0832, outside the 0.05 energy tolerance. This distinguishes determining
the correct spin from estimating its energy to a specified tolerance.
The exact margins, not these rounded display numbers, are in
`DIAGNOSIS.json` and the per-case ledgers.

Scale: four cases at n=14,16. None reached a unique ground spin or an upper
within 0.05. Baseline excluded four lower-spin sectors, pair and overlap
ten each. Of those ten, six are at magnon indices greater than two.
Overlap tightened 21 of 26 lower bounds vs pair and all 26 vs baseline.
Matrix proxies were 1872 (all), 1608 (baseline), 1216 (pair), 1192
(overlap). Prefix columns were 130, 113, 87 and 85 respectively. These
are limited diagnostics of the same six-site window width, not an
asymptotic prediction.

Both registered gates pass: seven unique primary labels exceeds the
required three, lower-spin exclusions improved, independent exact checks
found no invalid decisions, and the overlap-specific gap improvement
exceeds its registered 10% alternative criterion.

### 8. Work and practical limits

All arithmetic ran on the local CPU, one BLAS thread. On the primary
panel, the combined new RDM setup, proposals and exact repairs consumed
45.49 s in the study runner (4.0 s setup, 40.49 s solve, 0.84 s repair,
with additional overhead). The independently timed numerical ground solves
totaled 0.033 s. The role-specific sums of setup, solver and repair are
8.305 s for the shared global RDM, 4.142 s for pair, and 32.879 s for the
spin-specific overlap arm; the latter is much more expensive than pair.
On the four scale cases new RDM work totaled 72.47 s, vs 0.292 s for the
numerical ground solves. Timings are single observations; inputs/outputs
are not the same as a ground solve. In particular the proxy 1544 vs 3456
means fewer requested upper-witness matrix entries under the logical
schedule, not a decrease in elapsed end-to-end compute. The study computed
shared upper witnesses in full to compare schedules on the same evidence.
The exact RDM certificates alone do not justify a time crossover.

A retrospective diagnostic substitutes the numerical global ground floor
for U, with the lower bounds unchanged. On primary cases, it would yield
zero, eight and nine unique sector labels for baseline, pair and overlap;
lower-spin exclusion counts would be seven, 30 and 31, respectively. At
scale, none would identify a unique spin even under this oracle. This is
a descriptive upper-witness diagnostic, not a certificate, prospective
result, or actual replacement for U. It suggests the next obstacle is a
combination of overly permissive sector relaxations and upper-witness
quality, not simply a lack of more Krylov steps.

The comparison warrants keeping the much cheaper pair policy and asking
whether selective overlap constraints can recapture most of the gap
reduction near an unresolved sector boundary. One natural mathematical
direction is to use the slack of overlap constraints to prioritize larger
windows or particular intersections, and retain the same exact dual
feasibility requirement. Another is to test more informative upper-witness
subspaces against the oracle diagnostic. These are proposals only. No
new experiments are implied, and this note claims neither an original
general SDP technique nor a quantum algorithm. The demonstrated result
concerns this finite spin Hamiltonian family, the particular held-out
panel, and independently checked spin-sector certificates.

### 9. Evidence and reproduction

`panel.json`, `results.json` and the 16 case JSONs contain the registered
panel, all exact multipliers and leading minors, upper witnesses, lower
cuts, reference spectra, policies and timing. `controls.json` records the
planted overlap discrimination and exact physical state controls, while
`DIAGNOSIS.json` contains the post-hoc diagnostic and individual strict
margin fractions. `SHA256SUMS` pins the complete study packet. The preceding
study remains at the pinned source commit; its exact, lower, upper and
reference modules are imported rather than edited.

The independent verifier (`verify.py`, `audit_maps.py`, `audit_rdm.py`)
reconstructed maps by explicit tensor lifts and independent lowering;
checked the exact local cuts, old duals, RDM block residuals, positive
minors and support restrictions; independently replayed upper witnesses,
one-magnon root brackets, the n<=10 spin-sector characteristic polynomials,
and each strict decision. Numerical orthogonal sector reference floors
through n=12 are used for the reported mean gaps. They are not claimed
as exact eigenvalues. Result of the replay (`verification.json`):

| Check | Count |
|---|---:|
| Cases | 16 |
| Exact prior local cuts | 1440 |
| Prior duals | 180 |
| RDM duals | 164 |
| Exact residual PSD blocks | 7356 |
| Upper witnesses | 296 |
| Exact spin-sector spectra checked | 44 |
| One-magnon root checks | 164 |
| Strict exclusions across policies | 183 |
| Map checks | 12 |

All passed. The result hash is
`e249e2a3b1968d515d0d75a6e3584ebeea14579c580f257915c12aa97f3ce716`.

From this directory, with the preceding study present and Python's NumPy,
SciPy, SymPy and CVXPY/CLARABEL available, the following commands replay the
saved evidence without new solver proposals (the verifier and diagnostic
write their JSON receipts, so use a scratch checkout):

    python manifest.py
    python verify.py
    python diagnosis.py

The prospective run itself is `python run.py`; it regenerates the frozen
panel and runs the numerical proposals. Do not run it over the sole copy of
the original evidence. The local solver was CVXPY 1.9.3 with CLARABEL.
