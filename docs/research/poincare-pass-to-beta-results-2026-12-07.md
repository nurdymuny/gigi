# The pass to β: results (pair 1, α → β*)

Bee Rosa Davis · 7 December 2026 · Scored against
[`poincare-pass-to-beta-prereg-2026-12-07.md`](poincare-pass-to-beta-prereg-2026-12-07.md), which was committed
(a674acbd) before the band ran. Receipts: `research/poincare-small-volume-20261206/e03g_neb_alpha_beta.{json,txt}`
and `neb_alpha_beta_path.npy`.

## Verdict

**G1 (convergence): FAILED.**
- The band reached the 6,000-iteration cap.
- Its largest NEB force was $3.6\times10^{-3}$, against the registered $10^{-3}$.
- The climbing image switched on, as registered, once the force fell below $0.05$.

**G2 and G3 were not run.** The registration makes them follow convergence.

**As registered, I claim no barrier.**

## What the run shows (post hoc, not claims)

**The profile at the cap** (builder units, images 0–10):

| image | 0 ($\alpha$) | 1 | 2 | 3 | 4 | **5** | 6 | 7 | 8 | 9 | 10 ($\beta^*$) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| energy | 0 | 47.87 | 174.06 | 313.34 | 416.11 | **453.38** | 415.05 | 311.38 | 173.68 | 50.22 | 0.156 |

- **The top barely moved.** The climbing image went from $453.3814$ (iteration 2,400) to $453.3812$ (iteration
  5,999). The force oscillated between about $0.003$ and $0.012$ while FIRE kept resetting. It did not drift.
  That looks like the optimiser struggling with a stiff band (largest curvature about 1,300), not a pass still
  moving.
- **The profile is symmetric to within 1%** about the middle image. That hints at a symmetry of the truncated
  energy carrying $\alpha$ onto this copy of $\beta$, for example an orientation reversal combined with a gauge
  transformation. It is unexamined.
- **If the top is a real pass,** it is about 300 times the $\theta\leftrightarrow\alpha$ sphaleron ($1.5$).

## How to read it, with care

- **This copy of β is far from α.** In Chern–Simons terms, $\beta^*$ sits at $-71/120$ and $\alpha$ at $1/120$, a
  change of $72/120$ along the path. Other copies of $\beta$ differ by whole units, and the one at $49/120$ is
  $48/120$ from $\alpha$. A path in this truncation can only reach the copy it contains. A much lower pass to
  another copy is not ruled out.
- **The truncation and the straight-line start both bias upward.** The band started on a straight line in the
  coordinates, and only sectors up to 24 are present. As registered, any pass found here is an upper bound.

## What I would do next (not yet registered)

1. **An amendment for pair 1.**
   - Resume from the checkpoint with a larger cap and a stiffness-aware step (FIRE with a preconditioner, or a
     string method with an implicit step).
   - Keep the registered gates unchanged.
   - Then run the registered Hessian and Chern–Simons checks at the top.
2. **Test the symmetry hint directly,** by looking for a map of the truncated energy that sends $\alpha$ to
   $\beta^*$.
3. **Pair 2 ($\theta\to\beta^*$),** as registered, once pair 1 is scored.

Neither 1 nor 2 starts until it is written down first.
