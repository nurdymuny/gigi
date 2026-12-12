# REG-0 passes: in the homogeneous family, α has exactly one unstable direction for every squashing

Bee Rosa Davis · 11 December 2026 · Scored against
[`poincare-instanton-regularity-R0-prereg-2026-12-11.md`](poincare-instanton-regularity-R0-prereg-2026-12-11.md)
(3b9fc3ad). Code: `reg0_unstable.py` (first run crashed in SymPy before any eigenvalue; fixed by writing $t=s^2$).
Receipt: `reg0_unstable.json`.

## The exact result

With $s=\sqrt t$, the linearisation of the homogeneous ASD flow at $\alpha$ has characteristic polynomial
$$
\det\big(DB(\mathbb 1)-\lambda\big)=\frac{\lambda^3\,(s\lambda+4)^2\,(\lambda^2+2s\lambda-8)\,(s\lambda+2s^2+2)^2}{s^4}.
$$

| Eigenvalue | Multiplicity | Sign for all $t>0$ |
| --- | ---: | --- |
| $\sqrt{t+8}-\sqrt t$ | 1 | **positive**: the only unstable direction, the planar exit rate (control passes) |
| $-\sqrt{t+8}-\sqrt t$ | 1 | negative |
| $-4/\sqrt t$ | 2 | negative |
| $-2\sqrt t-2/\sqrt t$ | 2 | negative |
| $0$ | 3 | the colour rotations (checked exactly to be the kernel) |

- **The count holds for every $t>0$.** No eigenvalue changes sign, so $u(t)=1$ is a closed-form fact, not a sample.
- **The prediction passes:** $u(t)=1$.

## A post-hoc diagnostic (not registered)

A one-dimensional unstable manifold has two half-branches. I integrated both at $t=0.4$, $1$ and $3$ (relative
tolerance $10^{-11}$):
- one flows to $\theta$, to $|M|<10^{-13}$: this is the instanton;
- the other blows up, reaching $|M|=50$ in finite time, so it is not a finite-action solution.

## What it means

- **Within the homogeneous family, the α-to-θ instanton is unique up to time translation and gauge, for every
  squashing.**
  - That is the proved count, together with the diagnostic for which branch is which.
  - It matches the Floer expectation from $\mathrm{SF}(\theta\to\alpha)=1$: a one-dimensional moduli space is
    translation alone.
  - It explains why the nine-coordinate action minimiser returned to the plane.
- **Not yet shown:** regularity against non-homogeneous perturbations (sectors $j\ge12$), and the global statement that
  no instanton leaves the homogeneous family. That is the next stage, REG-1.
