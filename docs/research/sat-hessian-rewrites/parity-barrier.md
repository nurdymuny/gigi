# The continuous peak for the parity construction

This extends [the independent review, Theorem 3](missing-pattern-review-2026-12-24.md#7-challenging-the-premise) using the measurement in [One peak is enough](peak-and-width.md).

Take the simple connected cubic graph of the review, with $N$ vertices, unnormalized Laplacian gap $\lambda_2$, $n=13N/2$ variables and $20N$ clauses. The two link triples at $e=vw$ are $(a_v,a_w,u_e)$ and $(b_v,b_w,u_e)$. The vertex triples are $(a_v,c_v,t_v)$ and $(t_v,b_v,d_v)$. Each triple enforces even parity with four clauses. Distinct triples share at most one variable, so no mixed Hessian entry receives contributions from two different triples.

Use spin $+1$ for bit zero and $-1$ for bit one. Reversing all coordinate signs from the opposite convention preserves the absolute mixed derivatives and the path length. The four forbidden sign patterns have product $-1$. Summing the four squared clause penalties gives

$$
E_\oplus=\frac{(1+x^2)(1+y^2)(1+z^2)-8xyz}{16},
\qquad H_{xy}=\frac{(1+z^2)xy-2z}{4}.
$$

Let $T$ sum the absolute values of the three mixed entries **after** this assembly. Write $h$ and $l$ for the largest and smallest coordinate magnitudes. Relabel so $|z|=h$; then $|xy|\le hl$. Consequently

$$
T\ge |H_{xy}|\ge \frac{2h-(1+h^2)hl}{4}\ge \frac{h(1-l)}2.
$$

If $l\le1/2\le h$, this gives $T\ge1/8$. If all magnitudes exceed $1/2$ and the sign product is negative, the two terms of $H_{xy}$ reinforce one another, giving $T\ge1/4$.

Consider any continuous path joining solutions of opposite phase, starting with $a_v b_v>0$ everywhere. Call a vertex active when $a_v b_v>0$ and both magnitudes exceed $1/2$. Take the first time at which at most $N/2$ vertices are active. This time exists because activity is open and the final count is zero. At least $N/2$ vertices then satisfy the weak magnitude inequalities and positive product: take a sequence of earlier times and pass to a subsequence with the same $N/2$ active vertices. Select a set of $N/2$ such vertices containing all strictly active ones.

Every cut edge contributes at least $1/8$ from its link triples. If any endpoint spin $a$ or $b$ has magnitude exactly $1/2$, its triple already qualifies. Otherwise the selected endpoint has both magnitudes above $1/2$. If the outside endpoint has a smaller magnitude below $1/2$, the matching triple straddles the threshold. In the remaining case the outside phase is negative. A small $u_e$ again gives a straddling triple; for $|u_e|>1/2$ the two sign products are opposite, so one triple has negative product.

The centered indicator of the selected half has squared norm $N/4$ and Laplacian quadratic form equal to the cut size. Thus $nK\ge\lambda_2 N/32$ at this time. Taking the infimum over paths proves

$$
M\ge\lambda_2/208.
$$

Clause degrees are 16 for $a,b$, 4 for $c,d$, 8 for $t$ and 8 for each edge variable. Therefore $S=704N$. The peak-to-integral inequality for absolutely continuous paths yields

$$
D\ge\frac{13n}{16896}(\lambda_2/208)^3.
$$

On an expander family the continuous peak stays positive and the integrated cost grows at least linearly. This is a direct calculation for the constructed family, where the repeated-pair deletion estimate gives zero. It does not establish the same result for random 3-SAT at 4.2. The construction shows why a uniform triple can miss the structure responsible for both barriers.
