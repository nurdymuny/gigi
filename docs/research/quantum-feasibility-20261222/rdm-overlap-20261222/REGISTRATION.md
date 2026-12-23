# Spin-resolved overlapping reduced-density-matrix bounds

December 22, 2026. Prospective follow-up to f5cc4a645afa99f17a19e07f42655cdfa423c6b2.
The previous spin-local SDP improved many lower bounds and excluded
16 lower-spin rivals but identified no unique ground spin. This test
adds physical local density matrices, local spin support and full
marginal consistency. Local CPU and previously installed solvers only,
no paid/cloud/hardware work. No fresh draw or outcomes at registration.

## Panel and prior methods

One random.Random(2026122207): n=8,10,12 four each (12 primary);
n=14,16 two each (four scale diagnostics). Same sorted unique ring
and next-nearest edges, independent J from [-3,-2,-1,1,2,3].
Distinct labeled edge lists from all six prior panels; no redraw.
Save panel after public registration/source freeze. Keep the preceding
spin-correlation relaxation, pair and triple inequalities and all
certified local/Anderson cuts, exact easy polarized and one-magnon
brackets, and exact integer highest-weight Krylov upper references
with r=1,2,4,6 unchanged. Use their source unchanged; no quantum claim.
Both easy sectors treated directly in all policies, no counted
lower-spin savings. The target is ground spin, not beating a numerical
ground solve in time.

## RDM relaxation and exact spin support

Global variables X as in prior study: PSD, diag=3, total sum
4S(S+1) for a definite spin S, pair and triple exchange constraints
and all prior local cuts. Let every cyclic window C of six sites
have an independent positive semidefinite, trace-one RDM rho_C.
Its pair expectations tr(rho_C sigma_i dot sigma_j) equal the
corresponding global X_ij. Real symmetric densities suffice:
the Hamiltonian and spin projector are real, so averaging rho
with its complex conjugate is physical and preserves their
expectations. A global SU(2) twirl is likewise physical, preserves
the spin sector and energy, and makes every RDM invariant.
Use this necessary-condition relaxation, not a claim of global
representability of all feasible local densities.

Local spin j can couple to complement spin j' only if
|j-j'|<=S<=j+j'; j'<= (n-6)/2. Drop local j blocks outside
[max(0,S-(n-6)/2), S+(n-6)/2] (with the exact local spin parity).
This is a necessary exact spin-support restriction for definite
global S, not merely a condition on average S^2. Global
ablation retains all local spins and no global spin target.

To avoid full 64-dimensional PSD cones, use rational
SU(2)-invariant density maps. For m local sites and p singlet
pairs, local spin j=m/2-p. B_p is the integer noncrossing
highest-weight link basis from the previous exact-spin method;
unpaired sites all up. Let W_t be (S_minus)^t B_p/t!, t=0..m-2p,
integer (each subset of t lowered spins occurs t! times).
W_t^T W_t=binom(m-2p,t) B_p^T B_p.
For one real symmetric PSD coefficient matrix D_p, define

    E_p(D_p)=1/((m-2p+1) 2^p) sum_t
                W_t D_p W_t^T / binom(m-2p,t).

The factor 2^p scales the link column norms. These maps span
the invariant PSD density blocks under positive congruence;
summing E_p over allowed p gives rho_C. No irrational
orthogonal basis needed. Check highest-weight rank, norms,
ladder identity and trace metric exactly. In the dual evaluate
the adjoints E_p^*(K_C) in rational arithmetic; positivity
there (not necessarily full K_C PSD) is enough on the allowed
invariant RDMs.

For overlap L=C∩D, require full partial traces equal. For each
unique intersection L of at least three sites, choose the first
window containing L as reference and impose equality with all
other containing windows. One-site marginals are I/2 by
invariance, and two-site marginals are determined by trace and
the tied pair expectation. For size >=3 use the symmetric
highest-weight bilinear form entries of every local spin on L:
<b_u|rho_L|b_v> equal for all u<=v. As both marginals commute
with SU(2), equality of these bilinear forms implies equality
of the corresponding highest-weight operators and hence the
entire invariant marginals by lowering. This enforces full
overlap consistency with fewer redundant constraints, not
only energy equality. Construct lifts of these integer
observables and their rational adjoints on each containing
cluster. Verify maps against independent full tensor partial
trace on a small invariant physical state.

## Dual, repair and comparators

Compare:
* baseline: prior global/local/spin/local cuts and exact dual.
* pair: spin-constrained six-site RDMs with trace and pair
  links and local allowed spin support, no full overlap.
* overlap: identical pair arm plus all full overlap constraints.
* global overlap: same RDM constraints no global spin equality
  and all local spin blocks, one solve per case. Include this
  bound in all strengthened policy lower bounds as applicable.

Let a_C multiply trace-one local RDM, u_Cij multiply
X_ij-tr(O_ij rho_C)=0, and h multiply each overlap equality
tr(F rho_L^C)-tr(F rho_L^D)=0. Subtract equality multipliers
and nonnegative inequality multipliers from the objective.
Global residual K_X is previous C-diag(y)-eta 11^T-sum lambda B
minus u times pair-entry matrices. Local residual K_C starts
at -a_C I, adds u O_ij and subtracts/adds lifted overlap
functionals according to orientation. Dual objective

    L=3 sum y+4 eta S(S+1)+sum lambda beta+sum_C a_C.

Require K_X PSD (singlet compression on 1-perp as before),
and E_p^*(K_C) PSD for every allowed block of every cluster.
This proves L<=E_S by pairing PSD operators with PSD
variables. Numerical explicit dual proposal with CLARABEL
tol_gap_abs/tol_gap_rel/tol_feas=1e-8,max_iter=150,
no warm-start; fallback SCS eps=1e-6,max_iters=15000
on exception or nonfinite/nonoptimal proposal. Record all
statuses. No numeric primal or dual accepted as certificate.

Round free multipliers to nearest multiple of 2^-24 and
clamp inequality multipliers nonnegative. Residual global
scale 2*2^24; local block scale den_p*2^24 with integer
embedding numerator den_p E_p. Repair global residual by
reducing y uniformly; repair each local block by reducing
its common trace multiplier a_C, which adds a positive
definite trace metric on all its allowed blocks. Estimate
shifts numerically then prove exact PD by integer
fraction-free Sylvester; double if needed. Record exact
rational dual value, shifts, all multipliers, leading
minors and loss. Independent exact reconstruction and
rational LDL verify all residuals, including all overlap
signs. Refuse a failed numerical proposal or repair and
retain previously certified bounds, explicitly report.
Strong combined bound is max of all applicable certs, so
rounding cannot weaken a previous certified number.

## Upper bounds, evaluation and truth

Use preceding upper.py unchanged to compute all lower-spin
integer Krylov references and use exact.py for easy sectors,
cuts and independent rational local floors. For each policy use
same initial U from seeds and easy sector upper brackets, same
ascending trial-energy order (tie smaller S), rounds 2/4/6.
Eliminate only when a certified lower bound strictly exceeds U,
retain minimum exact upper amongst requested prefixes. Record
low-spin and easy exclusions separately, survivors, unique spin
when only one remains, exact bound gaps, and logical work (shared
upper references give a counterfactual scheduled prefix ledger,
not isolated per-arm hardware or speed measurements).
Policies: preceding baseline spin-local; strengthened pair spin
(max of baseline, global overlap, pair); strengthened full
overlap (max of pair policy and spin-overlap); and unfiltered.
For the overlap-specific ablation count strictly tighter
certificates and additional low-spin exclusions vs pair-only.
Easy sector brackets used in all policies and not counted.

Independently recompute exact one-magnon root brackets, local
inequalities, upper Gram and rational energy witnesses using
previous independent validators. Fresh n<=10 verify lower
bounds vs exact spin characteristic-polynomial quotient and
strict exclusion arithmetic; n<=12 independent dense orthogonal
spin floor reference. For all cases reuse previous sparse
ground reference with residual/ground-spin checks, no truth
feedback. For larger cases valid dual plus exact upper prove
exclusion independently of numerical floor. Verify every
rounded dual's residual, local support and overlap lifting
exactly; reconstruct local maps via explicit tensor partial
trace, not only cached coefficient matrices; verify that
deliberately invalid PSD residual and missing overlap
constraints are detectable on planted fixtures. No false
certificate or hidden failed solve. Time formation, solver,
repair, local cuts, upper references and classical ground
calculation; one timed pass, one BLAS thread. No comparison
claim of equal information vs ground solve alone.

Signal: zero invalid bounds/exclusions, full overlap certifies
>=3 of 12 primary ground spins and adds at least one
lower-spin exclusion vs previous baseline. Separately require
at least one extra strict lower-spin exclusion OR at least
10% reduction in mean verified lower-bound gap vs pair-only
on the independent n<=12 sector floors to establish an
overlap-specific gain. Report all gates separately, accuracy
at 0.05, easy vs lower spin, magnon counts and scale. If
unique spin signal fails, diagnose using the archived numerical
floor as an oracle (only post-hoc, not a proof). No automatic
scale-up or rerun. Archive complete dual multipliers, exact
residual receipts, upper moments, reference data, constraints,
timing ledgers and hashes. Registration and source pushed
before new simulation.
