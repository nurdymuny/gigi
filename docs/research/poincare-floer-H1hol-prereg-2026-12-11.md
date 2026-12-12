# Registration H1-hol: is the descended β field's holonomy the Galois-conjugate representation?

Bee Rosa Davis · 11 December 2026 · **Registered before any code for this check is written or run.** It follows R2′, which
identified the descended field by its spectrum. This identifies it by its holonomy: gauge-invariant, and the most
direct definition of a flat connection's class.

## Method

- **The field.** The descended $\beta$ field of 7 December (`y819_descended`), in F3's fitted basis (`t1_beta_coef.npz`,
  sectors $0,12,20,24,30$), is evaluated at arbitrary points of $SU(2)$.
  - Point convention: the quaternion $q$ ↔ $q_0\mathbb 1-i\,\vec q\cdot\vec\sigma$, as in `e03_potential.rep`.
  - Frame: $X_i\leftrightarrow -i\sigma_i$.
  - Colour: $\mathbb R^3$ with the cross product ↔ $-\tfrac i2\sigma_c$.
  - In this convention $\alpha$ is $A_i^c=2\delta_{ic}$.
- **Holonomy.** For each of the 120 elements $\gamma\in2I$ and a base point $x_0$, transport along the path
  $x(s)=\gamma^s x_0$, $s\in[0,1]$, from $x_0$ to $\gamma x_0$. That is a closed loop on $\Sigma$. Solve
  $\dot U=-A(\dot x)\,U$, $U(0)=\mathbb 1$, by fourth-order Runge–Kutta with 400 steps, re-unitarised at the end. The
  field is invariant under $x\mapsto\gamma x$, so $U(1)$ is the loop's holonomy.
- **The statistic:** $\operatorname{tr}U(1)$, which is invariant under gauge and base-point conjugation.
- **Two base points:** the identity, and one fixed random point (seed 20261211).

## Prediction

For every $\gamma$, $\operatorname{tr}\,\mathrm{hol}(\gamma)=\operatorname{tr}\sigma(\gamma)$, where $\sigma$ is the Galois
automorphism ($\sqrt5\mapsto-\sqrt5$).

- Elements of order 10 and 5 swap trace: $\pm1.618\leftrightarrow\mp0.618$.
- Elements of order 1, 2, 3, 4 and 6 keep their traces.

The fundamental representation, which is $\alpha$'s, gives $\operatorname{tr}\gamma$ instead. On the 48 elements of
orders 5 and 10, the two predictions differ by $\sqrt5\approx2.236$.

## Controls (must pass before β is read)

- **C-inv:** the evaluated field satisfies $A(\gamma q)=A(q)$ for all 120 $\gamma$ at 5 random points, to $10^{-9}$.
  This checks that the point convention matches the basis.
- **C-α:** with $A_i^c=2\delta_{ic}$, $\operatorname{tr}\,\mathrm{hol}(\gamma)=\operatorname{tr}\gamma$ for all 120 elements,
  to $10^{-8}$, at both base points.
- **C-θ:** with $A=0$, the holonomy is $\mathbb 1$.

## Gates

- **G1 (identification):** for every $\gamma$, $|\operatorname{tr}\,\mathrm{hol}_\beta(\gamma)-\operatorname{tr}\sigma(\gamma)|\le0.05$
  at both base points. The descended field is flat only to truncation (energy $\approx0.0076$), so exact equality is not
  expected.
- **G2 (path independence, report):** the trace along a second path, $x(s)=\gamma^s e^{0.3\sin(\pi s)X_2}x_0$, differs
  from G1's by at most $0.05$. That bounds the curvature flux and shows the reading does not depend on the path.
- **H1-hol passes** if the controls, G1 and G2 pass.
- **The deviations are reported in full,** and also against the fundamental prediction.

A pass identifies the descended field's flat class **by its holonomy representation**, a fourth independent invariant
after Chern–Simons, spectral flow and spectrum.
