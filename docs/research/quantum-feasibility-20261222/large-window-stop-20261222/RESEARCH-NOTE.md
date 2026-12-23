# Eight Sites, Then Stop

## Final bounded follow-up on spin-resolved certificates

December 22, 2026. Registration `07f0e678`, implementation freeze
`24757d62`, both pushed before the new numerical proposals. Work based on
the four previously unresolved larger graphs at `3d0b4ad7`.

### 1. What counts as a win?

The original Quantum+X feasibility registration asked whether this
screening approach could reduce the work of obtaining a ground energy
relative to conventional methods. Its first frozen panel of 48 parity
blocks retained 46 hypothetical quantum eigensolver jobs, missing the
registered target of 36 or fewer; the exact moment computation also cost
more than small classical diagonalization. Later studies found rigorous
spin-sector exclusions outside the easy polarized and one-magnon sectors,
and the selective-overlap method preserved eight unique spin labels on
12 fresh problems while reducing its own certificate cost. Those are
mathematical and internal algorithmic results, not wins against the
original classical benchmark. The distinction is essential.

The final follow-up asks only whether enlarging the local geometry can
resolve the larger cases that six-site selective overlap left open. It
cannot reverse the previous timing loss by adding nonnegative work to
the existing pipeline. This is a bounded diagnostic to understand the
remaining mathematical limitation before stopping, not a new benchmark
goal or a quantum advantage claim.

### 2. Larger local density matrices

For n=14 or 16, use eight-site cyclic windows starting at every second
site. Each original consecutive six-site window is contained in at least
one new window. Let X be the global Pauli correlations with X_ii=3,
X PSD, and 1^T X 1=4S(S+1). In every eight-site window use a real
SU(2)-invariant trace-one PSD reduced density rho_C matching the X pair
expectations; keep the previous local inequalities and exact cuts.

Addition of angular momenta requires the local spin j8 to satisfy

    |S-j8| <= (n-8)/2.

This follows because the complementary spin cannot exceed (n-8)/2.
Represent the allowed spin blocks using the preceding rational map with
m=8, p=0,...,4, j8=4-p and multiplicities 1,7,20,28,14. With integer
highest-weight vectors B_p and divided lowering W_t=S_-^t B_p/t!, set

    E_p(D) = sum_t W_t D W_t^T / binom(8-2p,t)
             / ((9-2p) 2^p).

Positive coefficient blocks D and their trace metric span the invariant
positive block. The dual repair and exact residual positivity checks are
identical in principle to the six-site method. We apply a sparse integer
observable action to construct the adjoints; no floating change of basis
is necessary.

### 3. Relation to the six-site relaxation

Enforce equality of complete overlapping marginals using the same
structural implication as the previous study: a path between windows in
which every edge's overlap contains L implies equality on L by partial
trace and transitivity. The path selector first uses larger intersections
and keeps original equalities only when they connect components. This
changes no exact overlap constraints. One- and two-site consistency still
follows from rotation invariance and the common trace/pair correlations.

Every feasible eight-site solution projects to a feasible full six-site
solution. For each six-site window choose a containing eight-site window.
If there is more than one choice, their common marginal on the six sites
agrees. Any pair of six-site marginals agree on their shared sites because
their containing eight-site marginals agree on the larger intersection.
The pair observables match the same X. Removing two spins with resultant
spin at most 1 requires |j6-j8|<=1, hence

    |S-j6| <= |S-j8|+|j8-j6| <= (n-8)/2+1 = (n-6)/2.

This establishes the prior six-site local support restriction and gives
weak dominance of the ideal eight-site lower-bound relaxation. It does
not promise a strictly improved bound or exact equality of rounded
numerical proposals. We retain the larger of the old certified lower
bound and the new independently verified one.

### 4. Frozen targets and finite budget

The four problem identities, upper energy witnesses, previous lower
bounds, and targets come directly from the archived verified six-site
selective study. There is no fresh draw or holdout claim. The eleven
target spins are [0,2], [0,2,3], [0,2,3,4], and [1,2] in the four graphs,
respectively. All other spins are either already excluded or support the
incumbent upper witness and cannot be excluded by a valid strict bound at
this U. No upper witness or energy tolerance changes in this follow-up.

Each eight-site proposal is a separate local worker with a 45-second
wall-clock cap. At most eleven workers; no rerun of a failure and no
further widening of windows. A fresh numerical classical sparse ground
and spin readout is executed once per frozen graph after its target
proposals, not used to choose targets or certify a rival. The upper
witnesses and earlier bounds already have independent exact verification
at their pinned source and hash. Each new lower certificate is itself
subject to independent physical tensor reconstruction and exact LDL.

The marginal test was registered as mathematical success only if at
least two of the four previously unresolved ground spins are certified
with at least one extra strict exclusion, and no incorrect certificate.
The business/performance comparison uses the full preceding pipeline
plus these additional worker times, not just the new solver kernel. The
registered stop rule applies regardless of the mathematical outcome.

### 5. Results: mathematical gate failed

All 11 target lower bounds tightened, and five additional sectors were
strictly excluded. Only one unique spin was certified, rather than the
required two of four, so the registered mathematical gate did not pass.

| Graph | Previously live spins | After eight-site certificates | Exact ground spin certified? |
|---|---|---|---|
| sel-n14-00 | 0,1,2 | 1 | Yes: 1 |
| sel-n14-01 | 0,1,2,3 | 1,2 | No |
| sel-n16-00 | 0,1,2,3,4 | 0,1,2,3 | No |
| sel-n16-01 | 0,1,2 | 0,1,2 | No |

For the first graph the certified lower bounds for spins 0 and 2 exceed
the incumbent upper by approximately 2.36113 and 1.29269 respectively.
Spin 1 supplies the physical upper witness, so the strict inequalities
establish the ground spin without knowing the exact global ground energy.
The direct numerical reference independently agrees with spin 1.

At the unchanged U, the four upper energy errors relative to the direct
numerical ground reference are about 0.161769, 0.561325, 2.302667, and
1.228247. **Zero of four** meet the existing 0.05 energy tolerance.
The direct numerical reference identified spins 1,1,2,0 respectively.
The certified label on the first graph is useful, but the ground energy
problem itself has not been solved by the reviewed certificate pipeline.

The compression reduces the number of complete-overlap scalar equations
per target at n=14 from 672 to 532, and at n=16 from 768 to 608. All of
these are still eight-site density constraints, not scalar energy
approximations. Seven of the eleven numerical dual proposals had status
`optimal_inaccurate` and four `optimal`. No numerical status was accepted
in place of exact feasibility; every repaired certificate independently
passed. The maximum rational repair loss was approximately 9.108e-5.
No worker timed out or failed, and no proposal was repeated.

### 6. Results: classical performance gate failed

| Work on the same four graphs | Observed seconds |
|---|---:|
| Previous six-site selective pipeline, including shared prior/direct/upper work | 34.492 |
| Eleven bounded eight-site workers, including startup | 74.080 |
| Combined certificate pipeline | 108.572 |
| Archived sparse direct ground assembly + solve | 0.335 |
| Fresh sparse direct ground calculation including spin readout | 0.282 |

The combined certificate pipeline consumed about 385 times the observed
fresh direct classical wall time. These are local single-pass timings,
not a scaling law, and an exact exclusion certificate is different
from a numerical ground estimate. However the stronger method also
failed the existing energy accuracy target on every instance. The data
provide no basis to present it as a better ground-energy algorithm or
as a viable Quantum+X advantage demonstration.

### 7. Exact validation and decision

Independent `verify.py` replay passed on all four graphs. It verified
the pinned previous input receipts and hashes, 11 of 11 new rational
duals, all 412 residual PSD blocks, five strict new exclusions, 30
omitted-overlap implication paths across the two window layouts, and 20
local map checks. The planted exact singlet and deletion controls passed.
The numerical classical rerun agreed with the archived ground values and
spin labels; it was not the basis of the strict decisions.

Result hash:
`36f758543ed915d8b5c0ee63d7cc7b7df3be49dd83ce2978db77ec10e5dfa0e2`.
All exact evidence is in `inputs.json`, `controls.json`, per-target
`-attempt.json` and `-dual.json`, per-case summaries, `results.json`,
`verification.json`, and `SHA256SUMS`. The previous source and receipts
are retained unchanged. To independently check the saved evidence in a
scratch copy with the prior study present, use `python manifest.py` then
`python verify.py` (remove only the scratch copy's output verification
receipt first, since the verifier refuses to overwrite). The registered
`python run.py` creates new proposals and must not be run over the only
copy of the archived records. No cloud or device expenditure.

**Decision: stop this feasibility line.** The mathematical gate and the
classical performance gate both failed. Preserve the exact witnesses and
structural overlap theorem as finite certificate-method results, not as
competition victory. A credible future research direction would require
a fundamentally cheaper algorithm or materially different problem class
and a matched strong classical comparator. No more window escalation,
parameter sweeps or long spectral runs are recommended on the strength of
these observations. No new experiments follow automatically.
