# Registration REG-0: how many instantons leave α in the homogeneous family?

Bee Rosa Davis · 11 December 2026 · **Registered before any eigenvalue below is computed.** It follows
[the instanton note](poincare-instanton-action-minimization-2026-12-11.md) (the nine-coordinate minimiser returned to
the plane) and F2-cert ($\mathrm{SF}(\theta\to\alpha)=1$).

## The question

In Floer theory, $\mathrm{SF}(\theta\to\alpha)$ is the expected dimension of the space of ASD instantons from $\alpha$
to $\theta$ on $\mathbb R\times\Sigma$ (Auckly, §4). F2-cert proved it is 1. If that space is regular, its only
freedom is time translation: **one instanton up to translation.**

In the homogeneous family the ASD equation is the ODE $\dot M=B(M)$ of the instanton note, with
$B_k(M)=\frac{2g_{kk}}{\sqrt t}(M_i\times M_j-M_k)$ and $g_t=\operatorname{diag}(t,1,1)$. Near $\theta$ ($M=0$), every
direction is stable: $DB(0)=-\frac{2}{\sqrt t}\operatorname{diag}(g_{kk})$ (rows). So the homogeneous instantons from
$\alpha$ are exactly the unstable manifold of $\alpha$, as long as it stays in $\theta$'s basin. Its dimension, after
removing gauge, is the number $u$ of eigenvalues of $DB(\mathbb 1)$ with positive real part. The colour rotations
$\delta M_k=\omega\times e_k$ are 3 zero modes along the orbit of flat connections.

## What is computed (exact, SymPy)

1. **The matrix.** $DB(\mathbb 1)$ is a 9×9 matrix in $t$, with its characteristic polynomial factored over
   $\mathbb Q(\sqrt t)$.
2. **The gauge check:** the colour-rotation directions span exactly a 3-dimensional kernel for every $t>0$.
3. **The count:** $u(t)$, the number of eigenvalues with positive real part. It is constant between the zeros of
   the discriminant and constant-term factors, and is evaluated exactly on each interval of $t>0$.
4. **The control:** the eigenvalue $\sqrt{t+8}-\sqrt t$, at which the planar instanton leaves $\alpha$ (Section 5 of
   the paper), must be among the positive ones.

## Prediction and reading

- **Prediction: $u(t)=1$ for every $t>0$.** That is, a single unstable direction, the planar one.
  - Then the homogeneous instanton is unique up to translation (and gauge) for every squashing, consistent with
    $\mathrm{SF}=1$. The nine-coordinate minimiser's return to the plane is explained.
- **If $u(t)>1$ for some $t$:** the homogeneous family contains an $(u-1)$-parameter family of instantons modulo
  translation. With index 1, the linearised operator would then have a nonzero cokernel, so the moduli space is not
  regular there. That would be reported as a genuine finding, not a failure of method.
- **Scope.** Only homogeneous perturbations are covered. Non-homogeneous directions (sectors $j\ge12$) are the next
  stage. Reducibility of $\theta$ is irrelevant here, because $\theta$ is hyperbolic in this family.
