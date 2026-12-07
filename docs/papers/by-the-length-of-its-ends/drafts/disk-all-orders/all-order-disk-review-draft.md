# The disk expansion at all orders

Bee Rosa Davis · 7 December 2026 · Technical draft

This is a follow-up to [*By the Length of Its Ends*, v1.0](https://doi.org/10.5281/zenodo.24950842).
It gives one formula for all algebraic orders, then separates the bound on truncating that series
from the question of certifying the first eigenvalue at a particular finite radius.

## One coefficient rule

Fix a dimension $n\ge2$, set $\alpha=(n-1)/2$, and take a Dirichlet geodesic ball of radius $R$
in real hyperbolic space of curvature $-1$. The first eigenfunction is radial. Define
$k_R^2=\lambda_1(R)-\alpha^2$ and set

$$
\begin{aligned}
 \ell_\alpha &= \psi(1)-\psi(\alpha), & W&=R+\ell_\alpha,\qquad t=W^{-1},\\
 \delta_\alpha(k)&=\operatorname{Im}\bigl(\log\Gamma(1+ik)-\log\Gamma(\alpha+ik)\bigr),
 &g_\alpha(k)&=\ell_\alpha k-\delta_\alpha(k).
\end{aligned}
$$

The phase is chosen continuously with $\delta_\alpha(0)=0$. For complex arguments, use the odd
analytic extension $(L(z)-L(-z))/(2i)$, where
$L(z)=\log\Gamma(1+iz)-\log\Gamma(\alpha+iz)$ with logarithms real at zero.

**Draft theorem.** Let $q(t)$ be the analytic solution near $t=0$ of
$q=t(\pi+g_\alpha(q))$ with $q(0)=0$. For sufficiently large $R$ in the fixed dimension,

$$
 \lambda_1(R)=\alpha^2+q(W^{-1})^2+O_\alpha(e^{-R}/W^2),
 \qquad
 [t^N]q(t)^2=\frac{2}{N}[u^{N-2}](\pi+g_\alpha(u))^N,\quad N\ge2.
$$

The Taylor series converges to $q^2$ near $t=0$. It supplies every **algebraic asymptotic**
coefficient for the physical eigenvalue. It need not sum to that eigenvalue at finite $R$.

**Proof.** The published first-root result gives $k_R\sim\pi/R$ and
$k_R R+\delta_\alpha(k_R)=\pi+O_\alpha(e^{-R})$. In the shifted coordinate this is
$k_R-t(\pi+g_\alpha(k_R))=O_\alpha(t e^{-R})$. Since $g_\alpha=O(u^3)$, the
analytic implicit-function theorem gives $q=\pi t+O(t^4)$. The derivative of
$u-t(\pi+g_\alpha(u))$ is $1+O_\alpha(t^3)$ between $q$ and $k_R$, so
$k_R-q=O_\alpha(t e^{-R})$. Squaring costs one more factor of $t$. Lagrange--Bürmann
with observable $q^2$ yields the coefficient rule. No root data enter the proof.

## What the arctangent stack does and does not identify

In Euler's product for $\Gamma(x+ik)/\Gamma(x)$ each factor contributes
$-\arctan(k/(j+x))$ to the phase, with a linear normalization independent of $x$.
Taking the ratio at $x=1$ and $x=\alpha$ cancels that normalization and leaves
the paired sum:

$$
 \delta_\alpha(k)=\sum_{j=0}^{\infty}
 \left[\arctan\frac{k}{j+\alpha}-\arctan\frac{k}{j+1}\right].
$$

For real $k$ the phase is the continuous one, and the paired terms are $O(j^{-2})$
locally uniformly in $k$. This is a **signed sum of phases**, not a claim that the disk
is physically built from a series of strings. In the disk the cubic phase is
$-2\zeta(3)k^3$ because the cubic coefficients of those positive and negative
arctangents differ by the paired reciprocal-cube sum. More generally, for odd $m\ge3$,

$$
 [k^m]\delta_\alpha(k)=
 \frac{(-1)^{(m-1)/2}}{m}\bigl(\zeta(m,\alpha)-\zeta(m,1)\bigr).
$$

For the disk $\alpha=1/2$, the difference is $(2^m-2)\zeta(m)$.
For odd dimensions $\alpha=p$ is an integer and the stack telescopes to
$-\sum_{j=1}^{p-1}\arctan(k/j)$. In dimension three the radial potential vanishes,
so $\lambda_1=1+\pi^2/R^2$ exactly. In dimension five the phase is
$-\arctan k$ and the end length is $-1$. The opposite-signed Robin phase does not
identify the entire finite-radius eigenproblem with a Robin string. In even dimensions
the phase is the disk stack plus a finite signed correction from shifting $\alpha$.

A phase monomial of odd degree $m$ first enters the eigenvalue at $W^{-(m+2)}$.
All even inverse powers beyond the leading $W^{-2}$ therefore use earlier phase
coefficients only. An odd inverse power can contain both the new coefficient and
feedback from earlier ones, as at $W^{-11}$. At $W^{-12}$, write
$a=2\zeta(3),\ b=-6\zeta(5),\ c=18\zeta(7)$ for the first coefficients of
$g_{1/2}$. Only the partitions $3+7$ and $5+5$ contribute. The formula gives

$$
 C_{12}=(22ac+11b^2)\pi^{10}
       =\bigl(792\zeta(3)\zeta(7)+396\zeta(5)^2\bigr)\pi^{10}.
$$

On the [same three saved roots](disk-w12-saved-root-check.csv), the change in the
published scale $S=W^5(\lambda_1-1/4-\pi^2/W^2)$ is $C_{12}/W^7$.
The residual (saved minus predicted) changes as follows:

| $R$ | Through $W^{-11}$ | Through $W^{-12}$ | Reduction in absolute residual |
| ---: | ---: | ---: | ---: |
| 40 | $+5.98488\times10^{-4}$ | $-2.55230\times10^{-5}$ | 23.45 |
| 80 | $+5.40118\times10^{-6}$ | $-8.57477\times10^{-8}$ | 62.99 |
| 160 | $+4.52204\times10^{-8}$ | $-2.91190\times10^{-10}$ | 155.29 |

The [check script](check-all-order-disk.py) verifies the symbolic coefficient rule
through order 12, compares the signed arctangent phase with the Gamma phase in
dimensions 2, 4 and 7, and applies the new coefficient to hash-pinned saved values.
It does not solve for any roots.

## One explicit bound, for the phase series only

For the disk, on $|u|=2/5$, the absolute sum of the series for $g$ is at most
$(5/12)(2|u|)^3/(1-4|u|^2)=16/27$. Here $\zeta(m)<5/4$ and $m\ge3$.
Thus on $|u|=2/5$ and $|t|\le1/10$,
$|t(\pi+g(u))|\le(\pi+16/27)/10<2/5$. Rouché's theorem gives exactly one
root, counted with multiplicity, inside the circle. It is simple, so the local
analytic phase root extends across this $t$ disk. Cauchy's coefficient estimate
then gives, for real $W>10$,

$$
 \left|q(W^{-1})^2-\sum_{j=2}^N [t^j]q(t)^2\,W^{-j}\right|
 \le \frac4{25}\frac{(10/W)^{N+1}}{1-10/W}.
$$

This is conservative and bounds **only the phase-series truncation**. A certified
error bar for the actual disk eigenvalue at each radius still needs explicit control
of the finite-wall radial tail and verification that the candidate is the first root
at that radius. The three saved roots check the expansion numerically; they do not
replace those gates.

## Two more coefficients, the exact phase root, and a sharper radius

The coefficient rule gives closed forms at every order. Through $W^{-14}$, for the disk:

| $N$ | $C_N$ (coefficient of $W^{-N}$ in $\lambda_1-1/4$) |
| ---: | --- |
| 2 | π^2 |
| 3 | 0 |
| 4 | 0 |
| 5 | 4·π^4·ζ(3) |
| 6 | 0 |
| 7 | -12·π^6·ζ(5) |
| 8 | 28·π^6·ζ(3)^2 |
| 9 | 36·π^8·ζ(7) |
| 10 | -216·π^8·ζ(3)·ζ(5) |
| 11 | 240·π^8·ζ(3)^3 - 340·π^10·ζ(9)/3 |
| 12 | 792·π^10·ζ(3)·ζ(7) + 396·π^10·ζ(5)^2 |
| 13 | 372·π^12·ζ(11) - 3168·π^10·ζ(3)^2·ζ(5) |
| 14 | 2288·π^10·ζ(3)^4 - 8840·π^12·ζ(3)·ζ(9)/3 - 2808·π^12·ζ(5)·ζ(7) |

The table is generated by [coefficients-and-convergence.py](coefficients-and-convergence.py).
The script checks the closed-form phase coefficients against direct Taylor coefficients of the
$\log\Gamma$ phase through $m=13$. It reproduces $C_5$ through $C_{12}$ above exactly.
$C_{13}$ and $C_{14}$ are new.
- $C_{13}$ is odd, so it carries one new phase coefficient, $\zeta(11)$, together with feedback.
- $C_{14}$ is pure feedback, with four distinct products.

**A sharper explicit radius.** For the disk, on $|u|=0.44$,
$$
|g(u)|\le\sum_{m\ \mathrm{odd}\ \ge3}\frac{(2^m-2)\zeta(m)}{m}\,0.44^m
\le\zeta(3)\bigl(\operatorname{artanh}(0.88)-0.88\bigr)<0.5960,
$$
using $\zeta(m)\le\zeta(3)$. So $|\pi+g|<3.7376$, and $|t(\pi+g(u))|<0.44$ whenever
$|t|<1/8.5$. By the same Rouché and Cauchy argument as above, the phase root is unique and
analytic for real $W>8.5$, which is $R>7.11$, and
$$
\left|q(W^{-1})^2-\sum_{j=2}^N[t^j]q(t)^2\,W^{-j}\right|
\le 0.1936\,\frac{(8.5/W)^{N+1}}{1-8.5/W}.
$$
This improves the $W>10$ bound's geometric ratio from $10/W$ to $8.5/W$. It is still a bound
on the phase-series truncation only, with the same gates as above for the physical eigenvalue.

**Against the exact phase root.** With the full $\log\Gamma$ phase and no truncation, I solve
$Wq+\delta(q)-(2\log2)q=\pi$ in 60-digit arithmetic. Then I compare $q^2$ with the partial sums.

| Through $N$ | $W=30$: exact minus sum | Bound | $W=100$: exact minus sum | Bound |
| ---: | ---: | ---: | ---: | ---: |
| 12 | $-1.61\times10^{-11}$ | $2.05\times10^{-8}$ | $-1.54\times10^{-18}$ | $2.56\times10^{-15}$ |
| 14 | $1.83\times10^{-12}$ | $1.65\times10^{-9}$ | $2.36\times10^{-20}$ | $1.85\times10^{-17}$ |
| 16 | $-1.30\times10^{-13}$ | $1.32\times10^{-10}$ | $-1.67\times10^{-22}$ | $1.34\times10^{-19}$ |

Every partial sum from $N=2$ to $16$ lies inside the bound, and the script fails if one does not
([exact-root-partial-sums.csv](exact-root-partial-sums.csv)). The bound is conservative by two to
three orders of magnitude, as a Cauchy estimate on the full radius should be. This checks the
algebra and the bound against the exact phase equation. It does not test the finite-wall tail.

## The finite wall, closed: a certified disk eigenvalue from the series

The bounds above control the phase series. For the disk, the gap between the series and the actual
eigenvalue can also be written exactly and bounded explicitly. That closes the finite-wall gate in $n=2$.

**Exact root condition.** The radial eigenfunction is the conical function $P_{-1/2+ik}(\cosh r)$.
Its two-term large-argument connection formula gives, for the first Dirichlet root $k_1$,
$$
k_1R+\delta(k_1)+\varepsilon(k_1,R)=\pi,\qquad
\varepsilon(k,R)=k\log\bigl(1+e^{-2R}\bigr)+\arg{}_2F_1\!\Bigl(\tfrac14-\tfrac{ik}{2},\tfrac34-\tfrac{ik}{2};1-ik;\operatorname{sech}^2R\Bigr).
$$
The phase starts at $0$ when $k=0$, so the first crossing of $\pi$ is the first zero. I check this
condition against zeros of the conical function found directly by sign change. At $R=2,4,8,15$ the
two agree to $10^{-46}$. Without $\varepsilon$ they differ by $10^{-3}$ at $R=2$.

**The wall term is $O(e^{-2R})$, not $O(e^{-R})$.** Both parts of $\varepsilon$ carry $e^{-2R}$, since
$\operatorname{sech}^2R\le4e^{-2R}$. With $x=\operatorname{sech}^2R$, $|a|=\sqrt{1/16+k^2/4}$ and
$|b|=\sqrt{9/16+k^2/4}$, every hypergeometric coefficient is at most $|ab|$ in modulus. Hence
$$
|\varepsilon|\le E:=k_{\rm up}e^{-2R}+\frac{\pi}{2}\,|ab|\,\frac{x}{1-x}.
$$
At $R=8$ the measured $\varepsilon(k_1)$ is $-0.077\,e^{-2R}$.

**From the wall to the eigenvalue.** Let $q$ be the phase root and $P\ge\sup|g'|$ on $[0,k_{\rm up}]$.
Here $k_{\rm up}=(\pi+0.5960+E)/W$, and $P=2\zeta(3)(2k_{\rm up})^2/(1-(2k_{\rm up})^2)$. Then
$|k_1-q|\le\eta:=E/(W-P)$, and
$$
\Bigl|\lambda_1(R)-\tfrac14-\sum_{j=2}^{N}C_jW^{-j}\Bigr|
\le 0.1936\,\frac{(8.5/W)^{N+1}}{1-8.5/W}+\eta\,(2q_{\rm up}+\eta),
\qquad q_{\rm up}=\frac{\pi+0.5960}{W}.
$$
This holds for every $R$ with $W>8.5$, i.e. $R>7.11$. Every step is an inequality, and
[certify-disk-eigenvalue.py](certify-disk-eigenvalue.py) evaluates it in interval arithmetic.

**Certified values.** The table uses 80 terms of the series and no eigenvalue solver.

| $R$ | $\lambda_1$ from the series | Certified half-width | Wall part | Truncation part | Check |
| ---: | --- | ---: | ---: | ---: | --- |
| 8 | 0.36741667341342 | $6.6\times10^{-4}$ | $2.2\times10^{-7}$ | $6.6\times10^{-4}$ | conical zero, off by $6.7\times10^{-10}$ |
| 10 | 0.32827076167634594 | $2.9\times10^{-10}$ | $3.7\times10^{-9}$ (in $E$) | $4.0\times10^{-11}$ | conical zero, off by $6.8\times10^{-12}$ |
| 15 | 0.287125274228165810 | $4.2\times10^{-15}$ | $1.4\times10^{-13}$ (in $E$) | $3.3\times10^{-24}$ | conical zero, off by $1.0\times10^{-16}$ |
| 20 | 0.271678838709000107 | $1.0\times10^{-19}$ | $6.1\times10^{-18}$ (in $E$) | $1.1\times10^{-33}$ | conical zero, off by $2.1\times10^{-21}$ |
| 40 | 0.255765983124598095922912 | $1.0\times10^{-37}$ | $2.3\times10^{-35}$ (in $E$) | $5.1\times10^{-57}$ | saved root, inside its 21-place rounding |
| 80 | 0.251490168174759798211805 | $<10^{-55}$ | $4.0\times10^{-70}$ | $7.3\times10^{-81}$ | saved root, inside its 21-place rounding |
| 160 | 0.250378940779592473657695 | $<10^{-55}$ | $1.3\times10^{-139}$ | $5.7\times10^{-105}$ | saved root, inside its 21-place rounding |

The "wall part" column is $E$, the bound on the phase error. The eigenvalue error it causes is
$\eta(2q_{\rm up}+\eta)$, smaller by about a factor $W^2/7$. The script stops if any check falls
outside its enclosure.

What this gives: in the disk, for $R>7.11$, the first Dirichlet eigenvalue now has a formula with a
rigorous error bar and no root-finding. Below $R\approx10$ the truncation term dominates, and above it
the wall term does. The next section extends this to every dimension and proves the first-branch step,
which the disk-only script assumed.

## Every dimension: the exact wall term and certified eigenvalues for $n=2,\dots,10$

**Exact root condition in $\mathbb H^n$.** The radial eigenfunction is
$\phi_k(r)={}_2F_1\bigl(\tfrac{\alpha+ik}2,\tfrac{\alpha-ik}2;\alpha+\tfrac12;-\sinh^2r\bigr)$, with
$\lambda=\alpha^2+k^2$. The two-term connection formula for ${}_2F_1$ at large negative argument
(DLMF 15.8.2), together with Legendre duplication, gives
$\phi_k(R)=2|A(k)|(\sinh R)^{-\alpha}|F|\cos(\Theta(k)-\pi/2)$, where
$$
\Theta(k)=kR+\delta_\alpha(k)+\varepsilon_\alpha(k,R),\qquad
\varepsilon_\alpha=k\log\bigl(1-e^{-2R}\bigr)+\arg{}_2F_1\!\Bigl(\tfrac{\alpha-ik}2,\tfrac{1-\alpha-ik}2;1-ik;-\operatorname{csch}^2R\Bigr).
$$
So the Dirichlet roots are $\Theta(k)\in\pi\mathbb Z$. The derivation follows below. The phase $\delta_\alpha$ is the same one as above. This
is one formula for all $n$, and for $n=2$ it is an equivalent form of the disk condition.

In $\mathbb H^3$ the hypergeometric factor is $((1+\coth R)/2)^{ik}$ by a quadratic transformation. Its
phase cancels the logarithm exactly, so $\varepsilon_1\equiv0$ and $\lambda_1=1+\pi^2/R^2$ follows again.

**Derivation of the connection formula.** I use four steps, each checked numerically to $10^{-80}$ by
[check-connection-formula.py](check-connection-formula.py).

1. *Radial equation to hypergeometric form.* A radial eigenfunction satisfies
   $\phi''+2\alpha\coth r\,\phi'+(\alpha^2+k^2)\phi=0$. In $z=-\sinh^2r$ this becomes the hypergeometric
   equation $z(1-z)\phi_{zz}+(c-(a+b+1)z)\phi_z-ab\,\phi=0$, with
   $a=\tfrac{\alpha+ik}2$, $b=\tfrac{\alpha-ik}2$ and $c=\alpha+\tfrac12$. The derivation uses
   $(dz/dr)^2=-4z(1-z)$, $d^2z/dr^2=-2(1-2z)$ and $c-(a+b+1)z=\alpha+\tfrac12-(\alpha+1)z$. The solution
   regular at the centre, with $\phi(0)=1$, is $\phi_k(r)={}_2F_1(a,b;c;-\sinh^2r)$.
2. *Connection at large argument.* The argument $-\sinh^2R$ is large and negative, and $a-b=ik\notin\mathbb Z$
   for $k>0$. So DLMF 15.8.2 writes $\phi_k(R)$ as two terms in powers of $(-z)^{-a}$ and $(-z)^{-b}$, each
   times a hypergeometric function of $1/z=-\operatorname{csch}^2R$. For real $k$, $a$ and $b$ are complex
   conjugates and $c$ is real, so the two terms are conjugate:
   $$
   \phi_k(R)=T+\overline T,\qquad
   T=\frac{\Gamma(c)\Gamma(ik)}{\Gamma(a)\Gamma(c-b)}\,(\sinh R)^{-\alpha+ik}\,
   {}_2F_1\!\Bigl(\tfrac{\alpha-ik}2,\tfrac{1-\alpha-ik}2;1-ik;-\operatorname{csch}^2R\Bigr),
   $$
   using $a-b=ik$, $b-c+1=\tfrac{1-\alpha-ik}2$ and $b-a+1=1-ik$.
3. *The phase.* The two Gamma factors below the line are $\Gamma(\tfrac{\alpha+ik}2)$ and
   $\Gamma(\tfrac{\alpha+ik}2+\tfrac12)$. Legendre duplication gives
   $\Gamma(a)\Gamma(c-b)=2^{1-\alpha-ik}\sqrt\pi\,\Gamma(\alpha+ik)$. With $\Gamma(ik)=\Gamma(1+ik)/(ik)$,
   $$
   \arg T=k\log2-\tfrac\pi2+\delta_\alpha(k)+k\log\sinh R+\arg F,
   $$
   and $k\log(2\sinh R)=kR+k\log(1-e^{-2R})$. So $\arg T=\Theta(k)-\pi/2$ and
   $$
   \phi_k(R)=2|T|\sin\Theta(k).
   $$
   For $R\ge3$, $|F-1|<1$, so $|T|>0$ and $\arg F$ takes its principal value. Then the zeros of
   $\phi_k(R)$ for $k>0$ are exactly $\Theta(k)\in\pi\mathbb Z$. The branch of $\Theta$ is the continuous one
   with $\Theta(0)=0$: $\delta_\alpha(0)=0$, and $F$ is real at $k=0$.
4. *$\mathbb H^3$.* For $\alpha=1$ the hypergeometric factor is ${}_2F_1(s,s+\tfrac12;2s+1;w)$ with $s=-ik/2$.
   The quadratic identity ${}_2F_1(s,s+\tfrac12;2s+1;w)=\bigl(2/(1+\sqrt{1-w})\bigr)^{2s}$ gives
   $((1+\coth R)/2)^{ik}=(1-e^{-2R})^{-ik}$. Its phase cancels $k\log(1-e^{-2R})$ exactly.

Nothing here is specific to even or odd $n$. The disk ($\alpha=\tfrac12$) is the same calculation. Its
earlier Legendre-function form is equivalent, by a Pfaff transformation of the small hypergeometric factor.

**Checks.** For $n=2,\dots,10$ and $R=3,6,10$, the root of $\Theta=\pi$ agrees with the first zero of
$\phi_k(R)$ to $10^{-45}$. I find that zero by sign change, at 110 digits, because the argument $-\sinh^2R$
costs about $R/2.3$ digits to cancellation. At $n=5$ both also agree with Kristály's equation
$\tan kR=k\tanh R$.

**Proof chain, in every dimension.**
- *Phase.* For $n\ge3$ the coefficients obey $|\zeta(m,\alpha)-\zeta(m,1)|\le\zeta(3)$. The phase series
  converges to radius $1$, not $1/2$, and on $|u|=0.88$, $|g|\le\zeta(3)(\operatorname{artanh}0.88-0.88)$.
  Rouché and Cauchy then hold for $W>4.25$, with truncation $\le0.7744\,(4.25/W)^{N+1}/(1-4.25/W)$.
- *Wall.* For $|\kappa|\le0.9$ the hypergeometric series is bounded termwise, which bounds $|\log F|\le L$.
  For real $k$, $\arg F(k)$ equals $h(k)=(\log F(k)-\log F(-k))/(2i)$, which is analytic, odd and
  vanishes at $0$. Schwarz's lemma gives $|\arg F(k)|\le Lk/0.9$, so $|\varepsilon(k)|\le kE_1$ with
  $E_1=O(e^{-2R})$.
- *First branch.* A sine test function on $[r_0,R]$ for $-u''+\alpha(\alpha-1)u/\sinh^2r$ bounds $k_1$ above.
  On $(0,k_1]$, $\Theta>0$ and $\Theta(k_1)<2\pi$. So the first eigenvalue is the root of $\Theta=\pi$, proven
  rather than assumed.
- *Eigenvalue.* $|k_1-q|\le\eta=k_{\rm up}E_1/(W-\sup|g'|)$, as in the disk.

**Results.** [certify-all-dimensions.py](certify-all-dimensions.py) uses 80 terms, interval arithmetic and
no solver. Every enclosure contains the directly computed first zero
([certified-all-dimensions.csv](certified-all-dimensions.csv)).

| $n$ | Certified from $R=$ | Half-width at $R=10$ | at $R=20$ | at $R=40$ |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 7.5 | $1.1\times10^{-9}$ | $2.4\times10^{-19}$ | $1.4\times10^{-37}$ |
| 3 | 4.5 | $9.9\times10^{-10}$ | $2.5\times10^{-19}$ | $1.3\times10^{-37}$ |
| 4 | 6.0 | $2.3\times10^{-9}$ | $5.3\times10^{-19}$ | $2.7\times10^{-37}$ |
| 5 | 6.5 | $4.3\times10^{-9}$ | $9.1\times10^{-19}$ | $4.5\times10^{-37}$ |
| 6 | 6.75 | $7.0\times10^{-9}$ | $1.4\times10^{-18}$ | $6.7\times10^{-37}$ |
| 8 | 7.25 | $1.5\times10^{-8}$ | $2.7\times10^{-18}$ | $1.3\times10^{-36}$ |
| 10 | 7.5 | $2.6\times10^{-8}$ | $4.5\times10^{-18}$ | $2.0\times10^{-36}$ |

Above $R\approx7$ the wall part dominates. It grows slowly with $n$ through the hypergeometric parameters.
The disk bound is a little looser here than in the disk-only table ($1.1\times10^{-9}$ against
$2.9\times10^{-10}$ at $R=10$). That is the price of the Schwarz step, which is what proves the first branch.

**What the coefficients are made of.** The coefficient of $u^m$ in $g_\alpha$ is
$(-1)^{(m+1)/2}(\zeta(m,\alpha)-\zeta(m,1))/m$. Three regimes follow.
- **Disk.** Pure zeta values: $(2^m-2)\zeta(m)$.
- **Odd $n$ ($\alpha$ integer).** The difference is a finite harmonic-type sum, so every $C_N$ is a rational
  multiple of a power of $\pi$. This is the arctangent telescoping in series form.
- **Even $n\ge4$** ($\alpha=p+\tfrac12$). The difference is
  $(2^m-2)\zeta(m)-2^m\sum_{j<p}(2j+1)^{-m}$, so each coefficient mixes zeta values with rationals.

A consequence I didn't expect: in $\mathbb H^4$ the first correction is $4\pi^4(\zeta(3)-4/3)/W^5$. Since
$\zeta(3)<4/3$, it has the opposite sign to the disk's $4\zeta(3)\pi^4/W^5$.

Closed forms through $W^{-11}$:

**n = 4.**

| $N$ | $C_N$ |
| ---: | --- |
| 2 | π^2 |
| 3 | 0 |
| 4 | 0 |
| 5 | 4·π^4·(ζ(3) - 4/3) |
| 6 | 0 |
| 7 | 4·π^6·(16/5 - 3·ζ(5)) |
| 8 | 28·π^6·(ζ(3)^2 - 8·ζ(3)/3 + 16/9) |
| 9 | 4·π^8·(9·ζ(7) - 64/7) |
| 10 | 24·π^8·(-9·ζ(3)·ζ(5) + 48·ζ(3)/5 + 12·ζ(5) - 64/5) |
| 11 | 4·π^8·(60·ζ(3)^3 - 240·ζ(3)^2 + 320·ζ(3) - 85·π^2·ζ(9)/3 - 1280/9 + 256·π^2/9) |

**n = 6.**

| $N$ | $C_N$ |
| ---: | --- |
| 2 | π^2 |
| 3 | 0 |
| 4 | 0 |
| 5 | 4·π^4·(ζ(3) - 112/81) |
| 6 | 0 |
| 7 | 4·π^6·(3904/1215 - 3·ζ(5)) |
| 8 | 28·π^6·(ζ(3)^2 - 224·ζ(3)/81 + 12544/6561) |
| 9 | 4·π^8·(9·ζ(7) - 140032/15309) |
| 10 | 8·π^8·(-27·ζ(3)·ζ(5) + 3904·ζ(3)/135 + 112·ζ(5)/3 - 437248/10935) |
| 11 | 4·π^8·(60·ζ(3)^3 - 2240·ζ(3)^2/9 + 250880·ζ(3)/729 - 85·π^2·ζ(9)/3 - 28098560/177147 + 5039104·π^2/177147) |

These come from the same coefficient rule with exact Hurwitz values. $C_{11}$ again shows the odd-order
pattern: one new constant ($\zeta(9)$) plus feedback.

**Limits.** The certificates cover $n\le10$ and the listed radii. The script runs for any $n$, and the
threshold radius rises slowly with $n$. The derivation above uses only DLMF 15.8.2, Legendre duplication and
one quadratic transformation. I have not formalized it in Lean.

## Prior art

I searched for higher-order terms before claiming anything.
- **Leading term.** The lower bound $\lambda_1\ge\alpha^2$ is McKean (1970). The term
  $\alpha^2+\pi^2/R^2+O(R^{-3})$ is due to Savo (*Ann. Global Anal. Geom.* 35, 2009, Thm 5.6) and
  Artamoshin (*Math. Proc. Camb. Phil. Soc.* 160, 2016).
- **The shift.** The $R^{-3}$ term, which is exactly the shift $W=R+\psi(1)-\psi(\alpha)$, including
  $2\log2$ in the disk, is Kristály, *New features of the first eigenvalue on negatively curved
  spaces*, Adv. Calc. Var. (2020), arXiv:1810.06487, Thm 1.1. Park (arXiv:2606.10416) reads the same
  constant as a zero-energy scattering length.
- **Exact $\mathbb H^3$.** The formula $\lambda_1=1+\pi^2/R^2$ is classical (Savo Thm 5.6(ii);
  Borisov–Freitas, *Comm. Anal. Geom.* 25, 2017). The odd-dimensional transcendental equations are in
  Kristály §3.
- **Zeros of conical functions.** I found no published large-$R$ expansion of the first zero of
  $P_{-1/2+i\tau}(\cosh R)$ in $\tau$. That includes DLMF §14.20, Dunster (1991, 2024) and
  Gil–Segura–Temme. Hobson §237 remains unread.

I found nothing beyond $R^{-3}$. The new parts here are:
- the all-order series and its coefficient rule;
- the zeta-value coefficients from $4\zeta(3)\pi^4/W^5$ on, and the parity structure;
- the explicit radius and truncation bounds;
- the certified finite-radius eigenvalue.

## The first useful Helike test

The $1/4$ comparison is not a spectral identity. The substitution
$k=i(l+1/2)$ gives $1/4+k^2=-l(l+1)$, with a sign change, and the scalar
round two-sphere is not the Berger three-sphere or its Yang--Mills Hessian.
Likewise, the appearance of zeta values in two calculations does not identify
their spectral operators or regularizations.

The reduced *Six Shapes* Hamiltonian is a confining Schrödinger operator on
homogeneous configuration variables. There is no given pair of yielding walls,
nor an independently varied room length in the existing coupling tables.
Before testing $\pi^2/W^2$, identify a specific one-dimensional channel and its
kinetic normalization; demonstrate a near-flat interval with two resolvable
end regions; and extract their signed threshold responses without looking at the
target gap. Then vary the interval width without also retuning the ends, and test
the predicted level against a held-out comparison. If those prerequisites fail,
do not infer an end length by fitting the existing gaps. No such model or test
is claimed here.

The phase interpretation belongs alongside scattering length and the known
Harish-Chandra coefficient. The cubic phase is related to effective-range
data, not automatically the conventionally normalized effective range.
Any proposed extension to other spaces needs its own radial reduction,
threshold normalization, finite-wall tail, and first-branch argument.

## Sources

- [*By the Length of Its Ends*, v1.0](https://doi.org/10.5281/zenodo.24950842), Section 3
  and Appendix A.
- S. Park, [*Effective Angular Asymptotics and the Sharp D⁻³ Horoconvex Gap Scale*](https://arxiv.org/html/2606.10416v1),
  Lemma 3.2 and Appendix A.
- NIST DLMF, [Gamma product](https://dlmf.nist.gov/5.8.E2) and
  [Lagrange inversion](https://dlmf.nist.gov/1.10.vii).
