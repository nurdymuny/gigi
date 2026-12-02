# Every sector at the top edge: registration

Bee Rosa Davis · 2 December 2026 · Pre-registration, committed before the computation. Follows
[The upper edge softens](the-upper-edge-softens-results-2026-12-02.md).

## The question

I tested only sector 4, the sector that sets the top edge with no Helike present. Her region is where she is
the floor of **every** sector. So the question is: with Helike present at amplitude $a$, does some other sector
reach its own edge first and take the top edge over?

Today's results turn into a rule I can state for each sector before computing anything with $a\ne0$. A Helike
amplitude has charge 2, so each step moves charge by 2.

## Setting

This is the published operator $A=H+GG^{\mathsf T}$, the hash-checked general builder, sectors $j=0,\dots,12$
(as in *By Enough*), $t=3$, $y=1.5$, background $M(x)+a\,h$. In sector $j$, $l=j/2$; the twist pair has charge
$\pm(l+2)$ and the closed-form eigenvalue $(x+(j+2)/\sqrt t)^2+2\sqrt t\,x-y^2$. The charge operator is
fitted as in the upper-edge test; charges are multiples of $\tfrac12$.

**Each sector's own edge at $a=0$.** Let $\phi_j(x)$ be the lowest eigenvalue among all states not of charge
$\pm(l+2)$, minus the twist. Start at $x=-2$, which is inside her region, and scan upward to $x=1.5$ on a 0.01 grid.
The first sign change, refined by bracketed root finding, is $x_j$. The block that undercuts there is the
**competitor**, with charge $\pm q_c$ (charges come in $\pm$ pairs). Sectors with no sign change are reported and
drop out.

**Each sector's edge at $a\ne0$.** Let $P_j$ be the projector onto the twist pair, fixed from $a=0$. The edge $x_j(a)$
is where the twist-pair weight of the sector's floor eigenvector crosses $\tfrac12$. It is found by bracketed
root finding within $\pm0.3$ of $x_j$. The **top edge** is $\min_j x_j(a)$.

## The rule (fixed now, applied to each sector's $a=0$ data)

- **R1 (sharp or soft).**
  - **The step counts:** with $T=l+2$, the two candidates are $n_-=\big|\,|q_c|-T\big|$ and $n_+=|q_c|+T$. They are the charge differences between a twist state and a competitor state.
  - **The coupling:** a difference couples at order $d/2$ if it is an even integer $d$, and never otherwise.
  - **Even $j$ (integer charges):** $n_-$ and $n_+$ have the same parity. If both are odd, the edge stays **sharp**. If both are even, it **softens** at order $k=n_-/2$.
  - **Odd $j$ (half-integer charges):** exactly one of $n_\pm$ is even, because they differ by $2|q_c|$, which is odd. So the edge always **softens**, at order $k$ = that even value over 2. The members of a half-integer pair have opposite half-turn parity, and one of them always matches a twist state.
- **R2 (how fast the edge moves).**
  - **First order, with an $|a|$ kink:** the competitor pair is $\pm1$, which one charge-2 step splits.
  - **Second order otherwise.** This includes half-integer competitor pairs, which no number of charge-2 steps can split.

## Controls (must pass, or I stop)

- **S0.** In every sector:
  - exactly one charge sign pattern commutes with $A$ (below $10^{-13}$ relative);
  - both twist charges $\pm(l+2)$ carry the closed-form twist eigenvalue to $10^{-10}$;
  - the half-turn $e^{i\pi Q}$ commutes with $A(x,a)$ for $a\ne0$ (below $10^{-13}$).
- **S1.** The smallest $x_j$ is in sector 4 and equals $-0.3715817251504504$ to $10^{-10}$. This reproduces the archived top edge.

## Gates

- **G1 (sharp or soft, by R1).**
  - **The measurement:** the width of the window where the floor's twist-pair weight runs from 0.9 to 0.1, found by root finding to $10^{-15}$.
  - **Sharp sectors:** width below $10^{-9}$ at $a=0.1$ and $a=0.2$.
  - **Soft sectors:** width above $10^{-9}$, and $\log_2[\text{width}(0.2)/\text{width}(0.1)]$ within $0.3$ of $k$.
  - **Why $k$:** the coupling takes $k$ charge-2 steps, so the gap goes as $a^{k}$, and the window is gap over an order-one slope. In sector 4, $k=2$ and the gap went as $a^2$.
  - **Too small to see:** a soft sector whose window at $a=0.2$ is below $10^{-9}$ is reported as **unresolved (too high an order to see)**, not scored. High $k$ makes the window tiny.
- **G2 (how fast, by R2).**
  - **The ratio:** with $g(a)=(x_j(a)-x_j)/a$, take $r=g(5\times10^{-4})/g(10^{-3})$.
  - **First-order sectors:** $|r-1|<0.01$ and $|g|>10^{-3}$.
  - **Second-order sectors:** $|r-0.5|<0.02$.
  - **Too small to call:** if $|x_j(10^{-3})-x_j|<10^{-12}$, the sector is reported as unresolved rather than scored.
- **G3 (who holds the top edge).** I report the sector and value of $\min_j x_j(a)$ for $a\in\{0.01,0.05,0.1,0.2,0.5\}$. **My guess, not derived:** sector 4 keeps the top edge up to $a=0.5$. A first-order sector whose $x_j$ sits within about $0.65|a|$ of $-0.37158$ could overturn it.

**What would count against me.** A sector where R1's parity and the observed sharpness disagree, or where the
order of the shift disagrees with R2. Either would mean there is a selection rule or a symmetry I have not
accounted for. If another sector takes over the top edge, that is not against the rule; it answers the question.

**Not claimed in advance.** The background $M+ah$ is a field read by its Hessian, as before. Sectors above 12
are not tested. Results will go in a separate note, and this registration will not change.
