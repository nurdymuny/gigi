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
