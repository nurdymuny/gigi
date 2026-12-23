# Spin-resolved adaptive certification -- prospective registration

December 22, 2026. Follow-up to the finite quantum-feasibility study and the
exploratory spin addendum at 0cabdb02ae88584d8a3e198f629d44e4301bc3de.
No fresh panel has been drawn or evaluated. Verify the old archive first:
previous-verification.json is an independent characteristic-polynomial and
Rayleigh-vector audit, in addition to the addendum's own verifier.

## Question and panel

Can exact total-spin exclusions, refreshed as the trial energy improves,
reduce the Krylov work needed to reach the lowest energy without losing
correct numerical answers? Does the full moment test add anything over a
power sum? This is a synthetic finite isotropic exchange model, not quantum
hardware, a catalyst prediction or a quantum-advantage claim.

One Python random.Random(2026122202), sequentially n=6 (16), n=8 (16),
n=10 (4). The first 32 are primary; report the four larger cases separately,
never substitute them for primary outcomes. Sorted unordered cycle and
next-nearest-neighbor edges, independent weights chosen from
[-3,-2,-1,1,2,3], as in the original panel. Check disjointness from the
original labeled edge lists and within this panel. No redraws, tuning,
threshold changes or replacement. Save the panel before simulating.
Local CPU only; two-day cap from the original feasibility effort, no cloud.
If a gate fails, preserve and diagnose, commit any methodological amendment
before rerunning. Report incomplete cases as such.

## Algebra and controls

H = sum J_ij (XX+YY+ZZ), M=3 sum |J_ij|, A=M I-H >= 0. Restrict to
half magnetization; for even n every integer-spin multiplet has a weight-zero
representative. In weight m>=0, t_m(k)=tr A_m^k; t_(n/2+1)=0.
The counting moments in spin S are mu_S(k)=t_S(k)-t_(S+1)(k).
The number of multiplets is mu_S(0)=C(n,n/2-S)-C(n,n/2-S-1).
The global flip on weight zero is (-1)^(n/2+S), so parity moments are
the corresponding sums. Distinguish number of spin sectors, weight-zero
dimension and full multiplet dimension. No claim of removing that many
quantum jobs without a defined job schedule.

Use the unchanged GIGI signed walk adapter and exact screen in ../screens.py
at k=2,4,6,8,10,12. Acquire all moments upfront; charge all native calls
2 sum dim(A_m) and timing. Verify the executable hash and original benchmark
and Helike receipts; rerun signed triangle, missed mode and strict-equality
controls. Power: m_k<T^k (T=M-U>0). Full: power or positive-definite Hankel
atom-removal polynomial z^T Q^-1 z-1 strictly positive on [T,infinity)
by exact Sturm root count. No singular-Hankel guess; no equality exclusion.
For speed the exact polynomial may be cached per moment sequence, not per
answer. Nested screen: exclude every S>=m if the same test excludes A_m.
The full spin arm uses the union of nested and individual spin tests.

Independent truth AFTER decisions: assemble via 2 SWAP-I rather than the
primary bit-flip formula; compute exact integer characteristic polynomials
P_m of A_m and spin quotients P_S/P_(S+1). Newton identities reproduce all
native and derived moments; strictly positive coefficients of monic
P(T+x) are equivalent to all roots <T because spectrum is real. Use this
test on every recorded exclusion, including nested-derived claims. Independently
assemble parity polynomials from spin quotients. Check all seed spin labels
with C=R^T R, where R raises one bit, and commutation of H with C. Recompute
global numerical floor via dense half-magnetization diagonalization and
independent sparse smallest eigenvalue. No truth flows into policies.

## Spin-adapted and parity seeds

Parity uses the original three trial families and tie order unchanged.
Spin S: k=n/2, choose k-S disjoint singlet pairs, with 2S leftover sites in
the equal-amplitude Dicke state with S set bits. This is spin S at m=0:
each singlet has spin zero and the symmetric residual has spin S.
FIXED uses the first k-S pairs (0,1),(2,3),...; MATCH chooses a partial
pairing maximizing sum J over selected pairs, absent J=0, lexicographic
tie break. Enumerate from all perfect pairings and size-(k-S) subsets
(deduplicate). PROJECTED_CAT applies the unnormalized integer spin projector
product_(j!=S)(C-j(j+1)I) to the smallest bit state minimizing H_bb.
If zero, omit that candidate. Seeds have integer coordinates; select the
smallest exact Rayleigh quotient, tie FIXED, MATCH, PROJECTED_CAT.
The S=k space is one-dimensional and its energy sum J is exact without
evolution, in all spin arms. Record candidate counts, support,
and seed generation time; do not treat this classical preparation as free.

## Prefixes and policies

Same simulator as the original: dt=pi/M, 5 symmetric product substeps per
dt, actual (non-Toeplitz) projected overlap/energy matrices, relative Gram
cutoff 1e-10. Prefix sizes 1,2,4,6,8,10. Numerically verify state norm,
magnetization, parity/spin purity, direct energy and residual.
Turn the binary64 real and imaginary entries of each reconstructed Ritz
vector into exact dyadic integers with a common power-of-two denominator.
Use exact parity or integer spin projection on those entries, then exact
Rayleigh quotient. It is an upper bound regardless of numerical Ritz
quality. If projection is zero, refuse this update. Record the raw vector
in hex, rank, residual, quotient and validation. It is not a hardware
certificate; a hardware analogue must bound measurement/reconstruction
errors. Upper bounds monotonically decrease by min; use no lower bounds
from a probe's weighted moments.

Arms (run adaptive policies from lazy cached prefixes, then the unfiltered
comparators; the simulator may share identical columns across arms, but
each arm charged its own logical work):

* parity-all: both seeds through r=10. parity-adaptive: initial U=min
  parity trial energies, leader is min trial (ties +). Screen rival initially
  and after each leader prefix. Always finish leader at r=10; if not
  excluded, also finish rival. Never exclude leader in this policy.
* spin-all: all nontrivial sectors, r=10, same seed/prefix rules.
* spin-static: full combined spin/nested screen at initial U only, then
  complete all survivors through r=10.
* spin-power: as spin-adaptive below, but power-only screen.
* spin-adaptive: full combined screen at initial U, then rounds
  r=2,4,6,8,10 in ascending initial trial energy, ties increasing S.
  After each prefix update exact U and screen each still-active sector,
  before another prefix may start. Skip any excluded sector thereafter.
  The exact polarized trial is included in U; screen may exclude it,
  but no evolution for it. All policies retain best U already witnessed
  even if its sector was previously evaluated. At r=10 stop.
* At every requested prefix, retain the minimum certified quotient over
  all available prefixes; previous r costs are not discarded. Arms can
  use only initial data, their own received prefix results and exact
  moments, not columns acquired by other arms.

The unfiltered baselines do no screening; shared exact moment collection is
charged only to arms using it, separate from truth and verification.
Count nontrivial jobs started, sum final prefix r, evolved columns sum(r-1),
projected complex-matrix real-element proxy sum(2r^2), and total local bond
exponentials 2*5*edge_count*sum(r-1), assuming reuse of the prefix matrices.
Report logical work, native walk calls, exact screening time and classical
solver time separately. Also count seed support and classical time, and
explicitly acknowledge the cost of rational projection and exact quotient.
These are not shot, circuit preparation or wall-clock hardware estimates.

## Frozen evaluation

Each estimate is its best exact Rayleigh upper bound; compare against
independent numerical ground truth at absolute tolerance 0.05 in Pauli
J units, with no certified exclusion of a global minimizer or equality.
Primary pass requires >=25% parity jobs saved versus parity-all, >=25%
spin matrix-element proxy saved versus spin-all, zero incorrect exclusions
and no case moving from correct to incorrect in either matched comparison.
Report each gate separately even if the conjunction fails, plus full vs
power, static vs adaptive, unresolved sectors, spin-vs-parity absolute
costs (different seeds), rank, maximum error and accuracy. The larger
four are diagnostic only. No inference of general performance or speed.

Archive complete panel, code, per-case receipts and exact vectors, independent
validation and controls, hashes and a research note. Public registration
first; results for author review. No new experiment after this panel without
approval. The next decision is whether the accounting merits any larger
investigation, not an automatic scale-up.
