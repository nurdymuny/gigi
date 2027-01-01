# Why the comparison changes at 5/2

1 January 2027 | [Prediction](sector-comparison-middle-registration-2027-01-01.md)
| [Exact check](../../scripts/sector_middle.py)
| [Receipt](../../research/sector-comparison-20270101/middle.txt)

At $5/2$ every finite block passes, but there is no positive margin I can
give them all. The closer I get to using up the entire allowance, the
closer my motion has to come to the middle coordinate.

This settles P2 and P3 of [the first test](sector-comparison-registration-2027-01-01.md).
On $9/4\le t\le9/2$ one common centre works **exactly when** $t\ge5/2$.
I mean one matrix between every side cost and every available centre,
in the coordinates of [The Global Floor at the Berger Field](https://doi.org/10.5281/zenodo.25819639).
What changes is how much I need to remember when I check the floor.
The spectral floor itself does not change branches at $5/2$.

## The exact margin

I use the gauge-fixed operator, shifted by the sector-zero twist value.
I keep the candidate blocks and those without a centre as in the paper.
For the remaining blocks put $p,r\ge0$ integers, $p+r>0$, and write

$$
 Tx=(x_1-x_2,x_3-x_2),\quad P=\operatorname{diag}(1,0,1),\quad
 b=16/t,\quad R=4pr+2(p+r)+(p-r)^2/t .
$$

Let $C_{pr}$ be the total cost of minimizing over the sides in (4)-(6).
Before paying it, the centre has matrix

$$
 K(R)=4tT^*T+4\operatorname{diag}(t,1,t)+(R-b)I .
$$

The smallest $R$ is $R_0=2+1/t$, attained at $(1,0)$ and $(0,1)$.
Thus $K(R_0)$ is the largest matrix I can put below all the centres.
My answer, with the norm taken on the three centre coordinates, is

$$
 \boxed{\displaystyle
 \inf_{p,r}\lambda_{\min}\big(K(R_0)-C_{pr}\big)=6-15/t .}
$$

This measures the margin of the Schur comparison, not the spectrum of
the original operator. I will show that for every finite block

$$
 N_{pr}:=K(b-4)-C_{pr}\ \succ\ \tfrac43(t-1)P. \tag{1}
$$

The common remainder is $N_{pr}+(6-15/t)I$. So (1) gives the lower
bound. For sharpness take $p=r=n$ and $e=(0,1,0)$. In (6) of the paper,
$u=n(n+1)$, the square $(p-r)^2$ vanishes and $B_1$ stays bounded at
fixed $t$. Hence $M/u\to4I$ on each side. The two costs together tend
to $4tT^*T$, and $e^*N_{nn}e\to0$. No finite block attains the infimum.
By (1) any sequence of unit vectors approaching it has
$|x_1|^2+|x_3|^2\to0$. That is why testing the middle coordinate found
the right boundary.

## How much can one side take?

Let $F$ have all four entries one, $D=2I-F$, and

$$
 Q=2tI+\tfrac23(t-1)D .
$$

A present side has cost $8tu\,T_s^*M^{-1}T_s$, where $T_s$ is $T$ or
$T$ with its two rows interchanged. The swap preserves $Q$. I claim
$8tu M^{-1}\prec Q$. Since $Q$ is positive definite, it is enough
to check $M-8tuQ^{-1}\succ0$.

For the positive side $u=p(r+1)$, and the other side exchanges $p,r$.
After the positive outer pivot in (6), the side matrix is

$$
 M=(4u+(p-r)^2/t-b)I+\operatorname{diag}(4,4t)+B_1 F .
$$

For $p=1$ there is no outer layer and $B_1=4t$. For $p\ge2$ put
$v=(p-1)(r+2)$. The outer pivot satisfies

$$
 K_2-3v=pr+r+6+(p-r)^2/t-16/t>0.
$$

Indeed the right side is at least $9-16/t$ if $r\ge1$, and at least
$6-12/t$ if $r=0$. Thus $B_1=4t-8tv/K_2>4t/3$. Write $B_1\ge ct$
and $u\ge m$. I can take $(c,m)=(4,1)$ for $p=1$ and $(4/3,2)$
for $p\ge2$, or $(4/3,1)$ without making the distinction.

In the normalized sum and difference basis, $Q$ has entries $2t$ and
$2(5t-2)/3$ on the diagonal and zero off it. The $4u$ cancels in the
sum direction. In the difference direction it leaves $8u(t-1)/(5t-2)$,
which increases with $u$. Dropping $(p-r)^2/t$ now gives the lower matrix

$$
 L(c,m)=\begin{pmatrix}
 g+2ct & 2(1-t)\\
 2(1-t)&g+8m(t-1)/(5t-2)
 \end{pmatrix},\qquad g=2+2t-16/t .
$$

Here is the whole sign check. Put $z=t-l$. Each list starts with the
constant term and runs in increasing powers of $z$.

| $l$ | $(c,m)$ | $tL_{11}$ | $t^2(5t-2)\det L$ |
| --- | --- | --- | --- |
| 9/4 | (4,1) | 313/8, 47, 10 | 5761/64, 70089/16, 16013/2, 4834, 1108, 80 |
| 9/4 | (4/3,2) | 97/8, 23, 14/3 | 6319/64, 26963/16, 21905/6, 6802/3, 1412/3, 80/3 |
| 5/2 | (4/3,1) | 109/6, 76/3, 14/3 | 481/2, 7873/3, 4436, 7208/3, 1400/3, 80/3 |

All coefficients are positive, as are the factors I cleared. The first
two rows prove the side bound on the full interval. The third row says
that from $5/2$ on, even the weaker pair of bounds works for every side.
It lets me forget whether the outer layer is present.

## Putting the two sides back

For $Tx\ne0$, charging twice for a side, even if only one is present, gives

$$
 x^*C_{pr}x < 2(Tx)^*Q(Tx)
 =4t\|Tx\|^2+\tfrac43(t-1)|x_1-x_3|^2 .
$$

Subtract this from $x^*K(b-4)x$. Since
$|x_1-x_3|^2\le2(|x_1|^2+|x_3|^2)$, the result is strictly greater than
$\tfrac43(t-1)(|x_1|^2+|x_3|^2)$. If $Tx=0$ and $x\ne0$, all three
coordinates agree. The sides cost zero and the coefficient on the two
outer squares is $4(t-1)$, so strictness holds there too. This proves (1).

Below $5/2$ the margin is negative. No other common matrix can rescue this
comparison, since it must lie below $K(R_0)$. Remembering one side versus
two still suffices by (10)-(11) of the paper. At and above $5/2$, a single
choice is $K(b-4)$: it exceeds every finite cost and lies below or equals
every centre. This answers the question for this family and this comparison.

## Checks

I pushed the [registration](https://github.com/nurdymuny/gigi/commit/ef6d9c6a30216965c31caa91905b20357843d2a1)
and then the [program](https://github.com/nurdymuny/gigi/commit/b09d350f55daf0b7bcbaf50d400fc641e514f0d0)
before collecting coefficients. Both M1 and M2 passed. I checked the
expansion a second way by inverting the two by two matrix in the original
coordinates. Six exact values identify each cleared polynomial of degree
at most five. They check the coefficients; it is their signs that cover
the interval. The deliberately weakened pair $(4/3,1)$ at $9/4$ gave
determinant $-11141/2997$ as expected. This is a failure of that bound,
not the threshold calculation.

I also replayed (1) on the original 6,226 records. None failed. Those
records were already known and are not needed for the proof.

To reproduce, use the [first run's instructions](sector-comparison-results-2027-01-01.md#checks-and-reproduction)
for the original blocks.csv. Its digest includes the platform-dependent
floating check. The replay requires the registered bytes. In a fresh
directory for outputs, run from the repository root:

```text
python -B scripts/sector_middle.py collect coefficients.json
python -B scripts/sector_middle.py score coefficients.json DIGEST run/blocks.csv
```

Replace DIGEST by the value printed after collection. Mine was
`ec442e23e94018fc0768c74ba4424367c42abc5f3b7f2e2bb4e44a8bfea01ae6`.
The coefficient table can also be checked directly from $L$ without
the earlier data.
