# Does the upper edge soften when she is present? Registration

Bee Rosa Davis · 2 December 2026 · Pre-registration, committed before the computation. Follows
[She reaches her edge sooner](does-she-reach-her-edge-sooner-results-2026-12-02.md).

## Why the two edges should differ

Her region in *By Enough* is where she is the floor of every sector at once. The two edges are made differently.

- **The lower edge** is in sector 0. There her charge-2 self meets the charge-1 rival. The half-turn gives them
  opposite signs, and it survives a Helike amplitude. So the crossing stays a true crossing, and that is what I
  found: it moves by $\kappa|a|$ and stays sharp.
- **The upper edge** at $t=3$, $y=1.5$ is in sector $j=4$. The archived region data puts it at
  $x_u=-0.3715817251504504$, block $(4,0)$. Her copy there is the twist, charge $l+2=4$. The state that
  undercuts her has charge 0. **Both are even under the half-turn.** Once her amplitude breaks the circle,
  no symmetry I know keeps them apart. A charge-2 amplitude cannot connect charge 4 to charge 0 in one step,
  but it can in two ($2+2$).

So I predict that **the upper edge softens**. At first order nothing happens. At second order the crossing
becomes an avoided crossing, with a gap proportional to $a^2$. Then "she is the floor of sector 4" no longer
switches off at a point; it hands over across a window. The lower edge stays sharp.

## Setting

This is the same published operator $A=H+GG^{\mathsf T}$ (complex Hermitian in sector $j$), the hash-checked
general builder with `spin_rep(4)`, $t=3$, $y=1.5$, and background $M(x)+a\,h$ with $h$ a unit vector in the
Helike plane, as in the lower-edge test. $A$ is quadratic in the background, so
$A(x,a)=A_0+aA_1+a^2A_2$ exactly; $A_1$ and $A_2$ come from exact central differences.

## Controls (must pass, or I stop)

- **U0 (charges in sector 4).**
  - **The construction:** the charge is $Q=\pm L_f\pm L_g\pm K$, where $L_f$ and $L_g$ are the (1,2)-plane rotation generators on the frame and gauge factors and $K$ is the axis-0 weight on $V_4$.
  - **The sign test:** exactly one sign pattern, up to overall sign, commutes with $A_0$ at $x\in\{-1,x_u,0\}$, below $10^{-13}$ relative.
  - **The twist:** with that $Q$, a charge-$4$ eigenvector of $A_0$ has the closed-form twist eigenvalue $(x+(j+2)/\sqrt t)^2+2\sqrt t\,x-y^2$ to $10^{-10}$.
  - **The edge:** the root of [lowest charge-0 eigenvalue $-$ twist] in $[-0.6,-0.2]$ reproduces $x_u$ to $10^{-10}$.
- **U1.** The half-turn $e^{i\pi Q}$ commutes with $A(x,a)$ for $a\ne0$ (below $10^{-13}$). The twist and the rival are both even under it.
- **U2.** For $h_1$, $h_2$, $+a$ and $-a$, the eigenvalues used below agree to $10^{-10}$.

## Predictions

- **P1 (nothing at first order).**
  - **The degenerate set:** let $D$ be the eigenvectors of $A_0$ at $x_u$ within $10^{-9}$ of the twist eigenvalue. I expect $D$ to be {twist, rival}; any extra states are reported and included.
  - **The prediction:** $A_1$ restricted to $D$ vanishes below $10^{-12}$ relative.
- **P2 (a second-order coupling exists).**
  - **The effective matrix:** quasi-degenerate perturbation theory gives $W=P_DA_2P_D+P_DA_1Q_D(\lambda_u-A_0)^{-1}Q_DA_1P_D$, where $Q_D$ is the projector onto everything outside $D$.
  - **The prediction:** its twist–rival entry $w$ is present, $|w|/\lVert A_0\rVert>10^{-8}$.
- **P3 (the effective matrix is right).** The eigenvalues of $A(x_u,a)$ near $\lambda_u$ satisfy $(e_k(a)-\lambda_u)/a^2\to\operatorname{eig}(W)$. The Richardson value from $a=10^{-3}$ and $5\times10^{-4}$ agrees to $10^{-5}$ relative to $\max|\operatorname{eig}W|$.
- **P4 (the edge softens).**
  - **The measurement:** for small $a$, scan $x$ near $x_u$ and take the smallest separation between the two eigenvalues that continue the twist and the rival.
  - **The prediction:** that minimum gap is $2|w|a^2$ at leading order. The Richardson value from $a=10^{-2}$ and $5\times10^{-3}$ agrees with $2|w|$ to $10^{-3}$ relative.
  - **Identifying the pair:** they are the two eigenvalues with the largest weight on span{twist, rival} at $a=0$.
- **P5 (report, no prediction).** At $a\in\{0.01,0.05,0.1,0.2,0.5\}$ I report:
  - the handover window, meaning the $x$ range where the twist's weight in the sector-4 floor eigenvector is between 0.1 and 0.9;
  - the location of the smallest gap.

**What would count against me.** A first-order term (P1 fails), a vanishing coupling (P2 absent, which would
mean some symmetry I have not named protects this crossing too), or a gap that does not scale like $a^2$.

**Not claimed in advance.** As before, $M+ah$ is a field with given content, read by its Hessian, not a solution.
I am testing sector 4 only, the sector that sets this edge at $a=0$. I am not claiming that no other sector takes
over the upper edge at finite $a$; P5 reports what sector 4 does. Results will go in a separate note, and this
registration will not change.
