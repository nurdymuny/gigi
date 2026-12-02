# Does Helike reach her edge sooner when she is present? Registration

Bee Rosa Davis · 2 December 2026 · Pre-registration, committed before the computation. Follows
[Helike touches her rival at cubic order](helike-feeds-her-rival-results-2026-12-02.md).

## The question

At cubic order a Helike amplitude splits her rival's doublet, and one half of it falls. The lower edge in *By
Enough* is where that rival meets her. So I ask: if the field already carries some Helike, does the edge move,
and which way?

## Setting

Use the same published operator, $A=H+GG^{\mathsf T}$ at $j=0$, $t=3$, $y=1.5$, built with the hash-checked
builder in `scripts/`. Use the background $M(x)+a\,h$, where $M(x)=(x e_0, y e_1, y e_2)$, $h$ is a unit vector in
the Helike plane, and $a$ is its amplitude in the orthonormal field coordinates. $G$ is rebuilt at the moved
background; nothing is held from $a=0$.

**Why the edge is still well defined.** For $a\neq0$ the circle symmetry is broken. The compensated half-turn
$R$ is not broken, because it fixes $h$ ($(-1)^2=1$). So $A$ still commutes with $R$, and the spectrum splits into
an even sector ($R=+1$) and an odd sector ($R=-1$). Let $\lambda_+(x,a)$ be the lowest even eigenvalue and
$\lambda_-(x,a)$ the lowest odd eigenvalue. At $a=0$ these are Helike and her charge-1 rival, and they match the
closed forms $x^2+\tfrac{10\sqrt3}{3}x-\tfrac{11}{12}$ and the rival's $2\times2$ formula on $[-5,-3]$. The
**edge** $x_*(a)$ is the root of $\Delta(x,a)=\lambda_-(x,a)-\lambda_+(x,a)$ in $[-5,-4]$, found by bracketed
root finding with tolerance $10^{-14}$. Because the two levels are in different sectors of a surviving
symmetry, this stays a true crossing for every $a$.

## Controls (must pass, or I stop)

- **E0.** $x_*(0)$ equals the archived crossing $-4.6115842483\ldots$ (the root of the paper's cubic) to $10^{-10}$, and $\Delta(\cdot,0)$ changes sign once on $[-5,-4]$.
- **E1 (the symmetry survives).** At every $x$ and $a$ used, $\lVert[A,R]\rVert/\lVert A\rVert<10^{-13}$.
- **E2 (only the size of $a$ matters).** A co-rotation by $\pi/4$ maps $h_1$ to $h_2$, and one by $\pi/2$ maps $a$ to $-a$. So $x_*(a)$ for $h_1$, $h_2$, $+a$ and $-a$ must agree to $10^{-10}$ at every amplitude.

## Predictions

- **P1 (Helike does not move at first order).** The first-order change of $A$ along $h$, restricted to the Helike doublet, vanishes below $10^{-12}$ relative. This is the forbidden $\mathcal{HHH}$ block.
- **P2 (the rival's lower half falls at first order).** Restricted to the rival doublet, the same first-order change has eigenvalues $\pm c_A$ with $c_A>0$ and trace below $10^{-12}$ relative. This is the operator $A$ itself, including the change in $G$, not the $H$ of the results note.
- **P3 (the edge moves toward her, linearly in $|a|$).**
  - **The predicted law:** $x_*(a)=x_*(0)+\kappa|a|+O(a^2)$, with $\kappa=c_A/\partial_x\Delta(x_*(0),0)$ and $\partial_x\Delta$ from the closed forms.
  - **The direction:** $\kappa>0$, so Helike's interval shrinks from the left. She reaches her own edge sooner. The kink at $a=0$ (a $|a|$, not an $a^2$) is part of the prediction.
  - **The gate:** let $g(a)=(x_*(a)-x_*(0))/a$ for $a>0$. The Richardson value $2g(a/2)-g(a)$ at $a=10^{-3}$ must agree with $\kappa$ to $10^{-5}$ relative.
- **P4 (finite amplitude, reported without a prediction).** I report $x_*(a)$ for $a\in\{0.01,0.02,0.05,0.1,0.2,0.5\}$. I also report the first-order and quadratic fits, and whether the root stays bracketed in $[-5,-4]$. I make no claim about the shape beyond first order.

**What would count against me.** $\kappa\le0$, a first-order Helike shift, or an edge that is analytic in $a$
(no $|a|$ kink). Any of these would mean the split I found in $H$ does not carry over to the operator that sets
the edge.

**Not claimed in advance.** The static background $M+ah$ is not a solution of any equation of motion. It is the
same kind of background the edge paper uses: a field with a given content, read by its Hessian. Results will go
in a separate note; this registration will not change.
