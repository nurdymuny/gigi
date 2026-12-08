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

## Amendment 1 result (8 December 2026)

Amendment 1 swapped the optimiser for global L-BFGS on the NEB forces and restarted from the failed band. It was
registered (eb2e3b02) before it ran. Receipts: `e03g2_neb_alpha_beta.{json,txt}`, `neb2_alpha_beta_path.npy`,
`neb2_saddle.npy`, `e03g3_gates.{py,json,txt}`.

**G1, convergence: PASS.** After 5,212 iterations the largest NEB force is $9.0\times10^{-4}$, below
$10^{-3}$. The climbing image has gradient norm $2.9\times10^{-4}$.

**G2, a pass: PASS, as registered.**
- The full 540×540 Hessian at the climbing image has symmetrisation error $4.4\times10^{-7}$.
- Its spectrum is one negative eigenvalue, $-41.76$; six at numerical zero, from $-1.08\times10^{-6}$ to
  $7.05\times10^{-6}$ (the six symmetry modes); then a gap to $8.5\times10^{-4}$.
- Beyond the six zero modes there is exactly one negative eigenvalue.
- **Disclosure.** As first written, the gate script counted every eigenvalue below $-10^{-6}$ and printed 2. One of
  the six symmetry zero modes sits at $-1.08\times10^{-6}$. The registration's wording ("beyond the six symmetry
  zero modes") is what is scored here. The script now sets the six aside explicitly, and both counts are recorded in
  `e03g3_gates.json`.

**G3, the ends: PASS.** $120\cdot\mathrm{CS}$ is $1.0000$ at $\alpha$ and $-71.0004\equiv49 \pmod{120}$ at
$\beta^*$. Along the band it falls monotonically (1.0, −1.0, −6.5, −14.8, −24.9, −35.7, −46.7, −56.6, −64.4, −69.4,
−71.0).

**The result.** In the 540-coordinate truncation, at $t=1$, there is a saddle of index one between $\alpha$ and
this copy of $\beta$, at energy
$$
E_{\rm pass}=453.381\ \text{(builder units)}\approx28.3\ \text{(BVQ units)},
$$
about 300 times the homogeneous sphaleron ($1.5$). The profile is
0 → 47.7 → 173.8 → 313.2 → 416.1 → **453.4** → 414.9 → 310.7 → 172.6 → 49.3 → 0.16.

**How to read it, as registered.**
- This is an **upper bound** on the lowest pass between these sectors. Adding sectors can only open lower roads.
- This copy of $\beta$ is $72/120$ of a Chern–Simons unit from $\alpha$. The copy at $49/120$, which is $48/120$ away,
  is not in this truncation, so a lower pass to it is not ruled out.
- Read against the comparison: the soft multiplet does lead downhill into $\beta$, but over this route the climb
  from $\alpha$ is far costlier than the known $\theta$–$\alpha$ tunnel.
- The profile's near-symmetry (to within about 1%) is still an unexamined hint of a symmetry carrying $\alpha$ onto
  $\beta^*$.

**Next, not yet registered.**
- Pair 2 ($\theta\to\beta^*$), as registered.
- A route to the $49/120$ copy of $\beta$, which needs a large gauge transformation the truncation cannot express.
- The symmetry hint.
