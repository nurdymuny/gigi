# Registration: the height of the pass to β

Bee Rosa Davis · 7 December 2026 · Registered before computing. It follows E0.3
([`poincare-e03-enlarged-potential-2026-12-07.md`](poincare-e03-enlarged-potential-2026-12-07.md)).

## Why

With sectors 20, 24 and 30 free, the sector-0+12 minimum relaxes towards zero energy. Its Chern–Simons value is
$-71/120\equiv49/120 \pmod 1$, which is $\beta$:
- to $3.3\times10^{-6}$ at 540 coordinates, energy $0.156$;
- to $2.1\times10^{-8}$ at 819 coordinates, energy $0.010$.

So the soft multiplet leads downhill into $\beta$, the flat sector the nine-mode picture cannot see. The next
question is the height of the pass between $\beta$ and the vacua the old picture does see.

## What is computed

**Space.** The 2I-invariant fields of sectors 0, 12, 20 and 24 at $t=1$: 540 real coordinates, with the exact
energy and gradient of `e03b_sectors.py`.

**Pair 1 (primary), $\alpha\to\beta^*$.**
- $\alpha$ is the homogeneous flat point $M_\theta=I$. Its energy is $0$ and its CS is $1/120$ by the `e03f_cs.py`
  calibration.
- $\beta^*$ is `y540_end.npy`: energy $0.15556$, CS $\equiv49/120$.

**Pair 2 (secondary), $\theta\to\beta^*$,** with $\theta$ the zero field. It is run only after pair 1 is scored.

**Method.** Climbing-image nudged elastic band (`e03g_neb.py`):
- 11 images, 9 of them movable;
- linear initial path in the coordinates;
- the improved tangent;
- spring constant $1$;
- FIRE optimiser.

The climbing image switches on when the largest NEB force falls below $0.05$. The band is converged when the
largest force falls below $10^{-3}$ with the climbing image on. The cap is 6,000 iterations.

**Then:**
- the full 540×540 Hessian at the climbing image, by the method of `e03c_fullhess.py`;
- the CS value of every image, by `e03f_cs.py`;
- the climbing image mapped into the 819-coordinate space with sector 30. Its energy there is reported; that step
  is a check, not a gate.

## Gates

- **G1, convergence.** The band converges as defined above. If not, I report FAILED with the final force and the
  best profile, and claim no barrier.
- **G2, a pass.** The Hessian at the climbing image has exactly one negative eigenvalue below $-10^{-6}$, beyond
  the six symmetry zero modes. If it has none, the profile maximum is not a saddle. If it has more, it is a
  higher-index saddle. Either way I report it as such, not as the pass.
- **G3, the ends are the right sectors.** The CS of the end images is $1/120$ and $49/120$ mod 1, to $10^{-5}$.

## How it will be read

- The barrier $E_{\rm saddle}-E(\alpha)$ is an **upper bound** on the true lowest pass between these sectors.
  Adding sectors can only open lower routes, and the truncation also leaves $\beta^*$ at $0.156$ instead of $0$.
- It is compared with the homogeneous sphaleron, $1.5$ in builder units ($3/32$ in BVQ units), which is the
  $\theta\leftrightarrow\alpha$ pass of Stage 0. Read against that comparison:
  - a pass to $\beta$ **below 1.5** means the soft multiplet's road to $\beta$ is cheaper than the known
    $\theta$–$\alpha$ tunnel;
  - a pass **above it** means $\beta$ is reachable but costlier.
- No claim is made off the round sphere ($t\neq1$), and none is certified.

## Amendment 1 (8 December 2026, written after pair 1 failed G1 and before any amended run)

**Why.** Pair 1 hit its cap with the largest force at $3.6\times10^{-3}$, against $10^{-3}$
([results](poincare-pass-to-beta-results-2026-12-07.md)). An independent audit then found no error in the evaluator
([audit](poincare-e03-code-audit-2026-12-08.md)). The force oscillated between $0.003$ and $0.012$ while FIRE
reset, and the top image moved by only $2\times10^{-4}$ over the last 3,600 iterations. That points to the optimiser
stalling on a stiff band: the largest curvature is about 1,300 and the softest about 0.01.

**What changes.**
- **Optimiser.** Global L-BFGS on the stacked NEB forces of the movable images (Sheppard, Terrell and Henkelman,
  J. Chem. Phys. 128, 134106 (2008)):
  - memory 20;
  - initial inverse curvature $0.01$;
  - each image moves at most $0.1$ per step;
  - the memory resets whenever a step is not a descent direction for the NEB force.

  Script: `e03g2_neb_lbfgs.py`.
- **Start.** The final band of the failed run (`neb_alpha_beta_path.npy`), with the climbing image on from the
  first step, as it was at the end of that run.
- **Cap.** 10,000 iterations.

**What does not change.**
- the endpoints, the 11 images, the tangent, the spring and the climbing-image rule;
- the convergence line, $10^{-3}$;
- gates G2 and G3, and how the result is read: as an upper bound, compared with the sphaleron.

**The record.** The FIRE run stays FAILED. Amendment 1 is a new run under these written rules, and its result is
reported beside the failure, not in place of it.

## Amendment 2 (10 December 2026, for pair 2, written before any pair-2 computation)

**Why.** Pair 2 crosses the same stiff landscape as pair 1: curvatures from about 0.01 to about 1,300. The registered
FIRE optimiser stalled there for pair 1 (G1 FAILED); global L-BFGS (Amendment 1) converged and passed every gate. I
amend pair 2's optimiser before it runs, rather than run FIRE knowing it stalls here.

**Pair 2, $\theta\to\beta^*$.**
- **Endpoints, as registered:** $\theta$ is the zero field ($y=0$; energy $0$, CS $0$), and $\beta^*$ is `y540_end.npy`.
- **Start, as registered:** the linear path in the coordinates, 11 images, 9 movable.
- **Optimiser:** Amendment 1's global L-BFGS (memory 20, initial inverse curvature $0.01$, at most $0.1$ per image
  per step, memory reset when a step is not a descent direction for the NEB force).
- **Climbing image, as registered:** it switches on when the largest NEB force first falls below $0.05$.
- **Cap:** 10,000 iterations.
- Scripts: `e03g4_neb_theta_beta.py`, then `e03g5_gates_theta_beta.py`.

**Gates, unchanged except where stated.**
- **G1:** largest NEB force below $10^{-3}$ with the climbing image on.
- **G2:** the full 540×540 Hessian at the climbing image. Set aside the six eigenvalues of smallest magnitude (the
  symmetry zero modes), then require exactly one eigenvalue below $-10^{-6}$. This is the reading pair 1's results
  note disclosed; it is fixed here before the run. The literal count, every eigenvalue below $-10^{-6}$, is reported
  beside it.
- **G3:** the CS of the end images is $0$ and $49/120$ mod 1, to $10^{-5}$.

**Read as registered.**
- The barrier $E_{\rm saddle}-E(\theta)$ is an upper bound on the lowest $\theta$–$\beta$ pass in this truncation.
- It is compared with the homogeneous sphaleron ($1.5$) and with pair 1's $453.381$.
- If G1 fails, I report FAILED with the final force and profile, and claim no barrier.

## Status of pair 2 (θ → β, Amendment 2): stopped before the cap, not scored (10 December 2026)

I stopped the run at iteration 5,700 of the registered 10,000 (5 h 05 min) to free the CPU for the CASMI deadline. It
had not converged: the largest NEB force was 0.125 against the registered 0.001, and over the last ~3,000 iterations it
had moved between 0.12 and 4.7 without a steady decline. The climbing image was on. The highest image sat at energy
453.381, the same as pair 1's α → β saddle to the digits printed. That is an observation about an unconverged band,
not a barrier. **G1–G3 were not scored, and no pass height from θ to β is claimed.** The log is
`research/poincare-small-volume-20261206/e03g4_neb_theta_beta.txt`. A rerun, if any, starts from the registration and
Amendment 2 as written.
