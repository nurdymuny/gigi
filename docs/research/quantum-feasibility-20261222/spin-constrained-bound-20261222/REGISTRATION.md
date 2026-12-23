# Spin-constrained lower bounds and certified ground-spin ordering

December 22, 2026. Prospective follow-up to b8d6a0ccca5654ae4f93676978ed49e9ffadaa6b.
Goal: test small spin-constrained correlation relaxations for sectors
beyond polarized and one-magnon. No fresh draw or outcomes yet.
Local CPU, existing installed solvers, no hardware, paid services or cloud.
Stop after this registered comparison, preserving failures.

## Panel and direct sectors

One random.Random(2026122206): n=8,10,12,14 four cases each
(16 primary); n=16,18 two cases each (four diagnostic cases).
Same sorted unique ring and next-nearest unordered edges,
independent J from [-3,-2,-1,1,2,3]. No redraw or replacement.
Require distinct labeled edge lists from all five prior panels.
Freeze panel before scoring. Primary gates apply only to 16 cases.

H=sum J_ab (sigma_a dot sigma_b), W=sum J_e, M=3 sum |J|.
Polarized S=n/2 energy is W. One-down-spin H=W I-2 L_J for
the signed weighted Laplacian L_J; remove only the uniform
vector (divide exact integer charpoly by one factor x). Additional
zero modes remain in S=n/2-1. Isolate largest real root in a
rational interval width<=2^-24 and return exact sector lower/upper
endpoints W-2 root_hi and W-2 root_lo. No trajectory or counted
lower-spin saving for either simple sector in any arm. Lower spin
means S<=n/2-2, not a proof of hardness of all those sectors.

## Correlation relaxation

For a spin-S state X_ij=sum_alpha <sigma_i^alpha sigma_j^alpha>.
It is real symmetric PSD because w^T X w=sum_alpha
||sum_i w_i sigma_i^alpha psi||^2 for real w; diag=3,
1^T X 1=4S(S+1). Each offdiag is in [-3,1] by the two-spin
spectrum. For each triple i,j,k its three offdiagonal terms
sum to >=-3 by the three-site Casimir. Minimize <C,X> with
C=J_adjacency/2. This is a necessary-condition relaxation,
not a full description of physical density matrices.

Compare global (PSD/diag/boxes/all triple inequalities),
global-local (add cuts below), spin (global plus spin equality),
spin-local (spin plus cuts). Global bound applies to all sectors.
For S=0, X1=0 follows from PSD and the spin constraint.
In the dual require PSD on 1-perp via exact B=[e_i-e_(n-1)]
columns, with eta=0. For S>0 use full residual PSD and eta.

Local cuts: each cyclic consecutive window of length 4 and 6,
kappa=-1,0,1, all pairs within window q_ab=2 J_ab+kappa
(J=0 for nonedges). Certify local min of K=sum q_ab sigma_a dot
sigma_b by exact half-weight matrix (even local size): propose
rational lower numerator floor(numerical floor * 2^20)-1,
verify integer shifted matrix PD, decrease until certified.
Then sum q_ab X_ab >= ell is valid on every global state.
All cuts included. Independently report Anderson equal-split
lower bounds for widths 4 and 6: divide each J equally over
windows containing e, scale local rational operator to integers,
certify each local floor and sum after rescaling. Global only,
not a spin-specific bound.

## Certified dual

For constraints <B_l,X>>=beta_l with symmetric half-entry
representation of pairs, use explicit dual

    K=C-diag(y)-eta 11^T-sum_l lambda_l B_l, lambda_l>=0,
    L=3 sum_i y_i+4 eta S(S+1)+sum_l lambda_l beta_l.

Global eta=0, singlet compression as above. Any feasible dual
gives an exact lower bound. Solve numerical proposal in CVXPY
CLARABEL tol_gap_abs/tol_feas/tol_gap_rel=1e-8,max_iter=200,
no warm-start; if exception or no finite optimal/optimal_inaccurate
proposal, try SCS eps=1e-6,max_iters=20000, no warm-start.
Then round all dual variables to nearest multiple of 2^-24,
clamp lambda>=0. Exact integer residual R=2*2^24 K.
Reduce every y by delta/2^24, delta integer at least one,
first estimate from minimum residual eigenvalue; independently
certify R+2delta I PD (or B^T(R+2delta I)B PD) by fraction-free
Sylvester/Bareiss. Increase delta if needed, exact Gershgorin
fallback. Keep repaired rational bound, all multipliers,
principal minors, repair loss and status. Independent rational
LDL replay. Refuse failed optimizer/certificate; retain elementary
bond lower bound separately. Combined bounds take maximum
among applicable certified global/Anderson and sector bounds.
No numeric optimum accepted as an exact certificate.

## Upper witnesses and policy

All lower-spin sectors use two deterministic highest-weight
singlet seeds: first p=n/2-S adjacent pairs, and lexicographically
first maximum-weight p-partial matching with absent J=0,
same subset DP as preceding integrated study. Remaining sites
all up. Exact product energy -3 sum paired J plus sum J between
defects. Select minimum, ties FIXED. Verify integer tensor
raising annihilates seed and direct expectation matches formula.
All powers H^j preserve spin. Build integer sparse weight-p
matrix and exact H^j v up through j=6, with int64 row-norm guard.
Dot contractions arbitrary precision. Exact Hankel Gram/energy
entries, exact rational Gram-Schmidt removes true rank
deficiency; solve normalized small projected matrix numerically,
convert combination coefficients to exact dyadic rationals before
forming the polynomial in H. The exact small Gram/energy
quotient is a spin-specific upper bound. Keep min of visited
prefix bounds at r=1,2,4,6. This is classical variational
upper construction, not a QPU claim.

All trajectory references once per case, score frozen logical
policies receiving only requested prefixes: all, global-local,
spin, spin-local. All begin at min polarized, one-magnon upper
endpoint and seed uppers. Rounds r=2,4,6 ascending initial
seed energy then S. Eliminate strictly only if certified L_S>U.
Polarized and one-magnon brackets in all arms, no trajectory.
One surviving spin proves ground spin; ties/unresolved are not
wrong answers. Report exact lower-spin exclusion count, unique
spin certificates, accuracy at 0.05, logical requested prefix
work and measured full reference generation separately (not
invented arm or hardware timings). No changes after outcomes.

## Validation and truth

Ground reference: vectorized sparse half-weight assembly,
eigsh(SA,k=min(8,dim-2), deterministic v0, tol=1e-10).
Residuals <1e-6. Group ground values within 1e-8, determine
ground spin set from (R V)^T(R V) (R total raising), classify
eigenvalues S(S+1) within 1e-6. If group incomplete or ambiguous,
report numerical ground spin unresolved. Dense ground and
sector-floor check on n<=12 via orthogonal eigenbasis of
C_spin=R^T R. Exact charpoly/Newton using independent swap
assembly and adjacent magnetization quotient at n<=10,
verify each lower bound <= exact spin floor via shifted
real-rooted polynomial signs. For larger cases mathematical
dual PSD and upper proofs establish exclusion, not numeric
truth alone. Independently replay all integer residuals, upper
small Gram/energy quotient computations and one-magnon root
bracket (test extra zero modes on signed graph).

Controls: two-spin singlet/triplet spectra and correlation
matrix feasibility; singlet X1=0; one-magnon direct signed
operator and extra zero mode; invalid mutated dual PSD check;
exact local cut and strict tie refusal. Previously registered
signed-lift controls rerun when available. No hidden solver
failure or post hoc local cut choice.

## Decision and costs

Absolute exactness gate: all produced certificates valid,
zero wrong exclusions/ground-spin certificates. Primary signal:
spin-local certifies unique ground spin in >=4 of 16 primary
cases and excludes at least one lower-spin rival not excluded
by corresponding global-local bound (not polarized or one-magnon).
Report spin-only, local and Anderson gaps, exact bound
improvements, useful lower-spin exclusions, how many require
improved incumbent, and unresolved cases. Separate optimizer,
exact repair, local cuts, one-magnon and upper generation times;
compare with direct numerical ground time including assembly
but do not assert mathematical certificates give the same
output as one approximate ground solve. No speed/quantum
claim. One measured pass per case, one BLAS thread. Stop after
this comparison, no automatic expansion. Archive full code,
certificates, timings, upper witnesses, independent verification,
panel and hashes. Push registration and implementation first.
