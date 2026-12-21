# Horizontal response beyond an exact floor

Private research registration. No publication or changes to the GIGI repository.

## Question and antecedents

The two-loop paper of Hermes Belusca-Maito, Amon Ilakovac, Paul Kuhler,
Marija Madjor-Bozinovic and Dominik Stockinger, arXiv:2109.11042v2,
Sections 8.1-8.3, derives symmetry-restoring finite counterterms and independently
checks the Ward relations (8.12)-(8.14). Their earlier one-loop paper with
Ilakovac, Madjor-Bozinovic and Stockinger, arXiv:2004.14398v2, Section 6 and
(6.1), uses the renormalized Slavnov-Taylor condition. This is methodological
inspiration only. Nothing here uses dimensional regularization, chiral fermions,
quantum counterterms or a BRST calculation.

Bee Rosa Davis, By Enough, But Not Too Much v2 (doi:10.5281/zenodo.24472820
is the earlier cited deposit; use the v2 paper and its version-specific record
when writing the results), establishes the exact twist and a three-parameter
floor box. Source `origin/feat/by-enough-v2-ladder` at
`991d3775bc90aaf50a21943ef7bea3c323612454`, paper source in
`docs/papers/by-enough/paper.tex`. The existing living draft What the Gauge
Cannot Reach, `44e7e15a7ff9d610e37136772cf4baf02ea99690`, Section 1,
already gives protected representations, nesting, critical decoupling, the
Schur eigenvalue rate and handoff. Do not rebrand these as new.

New question: with the exact floor already correct, does the penalty also
reproduce the forced response of the horizontally restricted, shifted
quadratic form? This is a static response of the classical finite sector,
not a gauge-theory propagator, a physical trajectory or a claim about dynamics.

## Mathematical criterion

Use an orthogonal splitting of the Hilbert sector into ker G* and range G,
with orthonormal frame matrices P,Q respectively. Let S=P*HP, C=P*HQ,
K=Q*GG*Q>0, B=Q*HQ, H self-adjoint. For a real shift mu set T=S-mu I>0,
D=B+alpha K-mu I. Require the full shifted penalty matrix positive definite;
otherwise refuse the response comparison. For each nonzero horizontal force
f in slice coordinates compare work/compliance f*T^-1 f with
f*P*(H+alpha GG* - mu I)^-1 P f. (The common factor 1/2 in minimized
quadratic energy cancels.)

Elimination gives R_alpha=(T-C D^-1 C*)^-1. Whitening yields
E=T^-1/2 C D^-1 C* T^-1/2, 0<=E<I. The largest relative excess over
all horizontal forces is rho/(1-rho), rho=lambda_max(E). It is attained by
f=T^1/2 v_max and cannot be calibrated from the protected floor value alone.

For delta>0, relative excess <=delta iff, with D>0,
D - ((1+delta)/delta) C*T^-1 C is positive semidefinite. Indeed the
nonzero eigenvalues of E equal those of D^-1/2 C*T^-1 C D^-1/2.
The candidate threshold is the largest generalized eigenvalue of
(((1+delta)/delta) C*T^-1 C - (B-mu I), K), clipped below at zero.
Require D>0 separately; equality at a singular D is not accepted. This
condition remains valid in any full-rank bases of the two orthogonal spaces
if the shifted blocks include their respective Gram matrices. If gauge
range is empty, response is exact for all alpha. If C=0 and D>0, excess is
zero. The criterion itself is standard Schur-complement linear algebra.

## Frozen experiments and gates

Use the two unchanged builders from commit `44e7e15a`, archive hashes recorded
before execution. Compare independent j=0 exact Hessian obtained by differentiating
the polynomial energy and its exact gauge map (adjoint columns) with the archived
binary64 construction. The gauge metric conventions are those of the archived
builder. For the resolved spherical sectors use the archived SU(2) spin matrices.

* 18 in-box backgrounds: t in {4,9}, x in {-3,-2,-3/2}, y in {1/2,3/2,3}.
  For each, j in {0,2,4,8,12}. Shift mu=twist formula(j)-1. The floor theorem
  already applies at alpha=1. Record all 90 cases; no adaptive case selection.
* Weights alpha in {1/4,1,4,16,64,256}; tolerances delta in {1/100,1/20}.
  Record invalid shifted matrices rather than changing mu or alpha. Compute
  direct full inverse action on P by a solve (never forming an inverse by
  explicit inversion), independent whitened response eigenvalue, Schur rho,
  worst-force scalar check, necessary/sufficient tolerance threshold and
  protected-floor subspace response. For alpha>=1, check the floor formula
  and protected pair. Do not count a gauge eigenvalue below mu as a response.
* Controls: rank-zero synthetic; C=0 synthetic; 2x2 S=2,C=1,B=0,K=1,mu=0
  with exact excess 1/(2alpha-1) for alpha>1/2 (invalid otherwise);
  critical round Maurer-Cartan half-background (t=1,x=y=1), and round flat
  zero background (t=1,x=y=0), j=0,2,4. For critical controls use
  mu=min(0,slice floor)-1, not the twist floor assumption.
* Exact certification for all 18 j=0 in-box backgrounds. Construct rational
  full-rank bases P for ker G^T and Q for range G, use exact Gram matrices,
  verify T positive definite by leading principal minors. At each rational
  alpha and delta, D positive definite by leading principal minors, then
  the 3x3 tolerance matrix positive semidefinite by all principal minors.
  A negative principal minor is a non-PSD witness. For each delta bracket
  threshold by bisection from alpha=0 and doubled upper alpha starting at 1
  (max 65536), 22 iterates or exact lower=0 if already accepted. Record
  exact rational endpoint signs and compare numeric threshold with bracket.
  If D ceases positive at a bracket endpoint, label it as inadmissible,
  not a failed relative-error bound. No certified claim for j>0.

G0 construction: rational j=0 H,G versus archived H,G relative Frobenius
error <=1e-12. Hermiticity, orthogonality and reconstruction <=1e-10
relative; gauge rank declared from relative singular-value gap 1e-10 and
report smallest retained and largest excluded singular value. Verify critical
decoupling norm <=1e-10 relative. For synthetic controls exact relative
response matches within 1e-10.

G1 response: whenever positive-definite, direct, Schur and worst-force
excess agree within 1e-8 absolute + 1e-8 relative; projected solve residual
<=1e-9 relative. Eigenvalue formula and protected pair compliance excess
<=1e-9 relative in all alpha>=1 in-box cases. Record any failures.

G2 criterion: numerical pass/fail matches direct tolerance comparison except
within 1e-8 of boundary (declared numerical indifference); exact j=0
signs agree away from same tolerance and bisection brackets include candidate
threshold within 1e-8*(1+abs(alpha_candidate)). Do not downgrade failed gates.

Prediction P1: at least one in-box j=0 background has the twist floor exact
at alpha=1 but fails the uniform 1% response requirement (exact proof by
rational principal minor), while critical and decoupled controls pass all
admissible weights. Prediction P2: the exact threshold yields the same
acceptance as the direct response tolerance. Nulls are retained. Report how
many backgrounds/sectors meet each tolerance and the required weight band,
not an all-background or infinite-sector claim. No further research runs
without a new registration.
