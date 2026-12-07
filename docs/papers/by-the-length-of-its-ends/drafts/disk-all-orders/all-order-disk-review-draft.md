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
