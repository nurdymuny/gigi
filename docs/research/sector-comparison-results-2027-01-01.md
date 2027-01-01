# How much of the sector label did I need?

1 January 2027 | [Registration](sector-comparison-registration-2027-01-01.md)
| [Exact comparisons and numerical check](../../scripts/sector_comparison.py)
| [Receipt](../../research/sector-comparison-20270101/score.txt)

At a stretch of $9/4$ I took the two sides of sector 14 and gave them
the centre of sector 1. The energy fell below the floor.

There is no such block on the sphere. I made it by forgetting which parts
belonged together. Keep the original centre and the same sides pass.
In fact, I only had to remember whether there was one side or two.

## What I tested

I used the gauge-fixed blocks in (4) of
[The Global Floor at the Berger Field](https://doi.org/10.5281/zenodo.25819639).
I subtracted the known floor and left the candidates and the blocks without
a centre alone. In the remaining blocks the three middle coordinates have
matrix $K(R)$. The sides take away a matrix $C_{pr}$ when I minimize over
them. The sector enters the centre through just one number:

$$
 K(R)=4tE+4\operatorname{diag}(t,1,t)+(R-16/t)I,\qquad
 R=4pr+2(p+r)+(p-r)^2/t .
$$

I asked for one matrix between **all** the costs and **all** the centres,
at each fixed stretch. The smallest centre is $K(2+1/t)$, so there is no
better common choice in these coordinates. A failure on even one vector
rules out every such matrix.

| Registered prediction | What I found |
| --- | --- |
| P1. Below $5/2$ a finite balanced block objects. | Yes at all four stretches. |
| P2. From $5/2$ through $9/2$ the common centre works. | Strictly positive in all 3,962 comparisons on this part of the grid. |
| P3. The price suggested by the balanced limit covers all the finite blocks. | Strictly positive in all 6,226 comparisons on the full grid. |

Here is the first sampled $p=r=n$ where the middle coordinate alone
gave a negative result. I counted all failures of the common centre,
including unbalanced blocks, with the two charge signs counted separately.

| Stretch | First sampled $n$ | Sector $j=2n$ | Negative blocks out of 566 |
| --- | ---: | ---: | ---: |
| $9/4$ | 7 | 14 | 110 |
| $12/5$ | 14 | 28 | 22 |
| $49/20$ | 32 | 64 | 6 |
| $249/100$ | 64 | 128 | 5 |

I tested every charge with a centre in sectors 1 through 32, then only
$n=32,64,128,256,512,1024$ on the balanced line. There are gaps in that
list. For example, 64 is not a claim about the first possible failure at
$249/100$. There were no singular nonnegative remainders.

## The calculation I can do by hand

At $t=9/4$, $p=r=7$, the two sides have the same pivot after I remove
the outer coordinates. In the notation of (6) put

$$
 d=224-64/9,\quad a=d+4,\quad c=d+9,\quad f=9-972/d,\qquad
 M=\begin{pmatrix}a+f&f\\f&c+f\end{pmatrix}.
$$

Take $e=(0,1,0)$. The common centre gives $52/3$ on this vector.
Each link sends it to a multiple of $(1,1)$, up to sign. The two squared
link factors sum to $16tu=2016$, since $u=56$. Subtracting both costs gives

$$
 \frac{52}{3}-2016\,\frac{a+c}{ac+f(a+c)}
 =-\frac{14272756}{879471213}<0 .
$$

The true centre has $R=224$ instead of $22/9$. Putting it back adds
$224-22/9$ on every unit vector. The original block passes on all of them.

## Where the evidence stops

**Known from the comparison.** The balanced limit on $e$ is $6-15/t$.
It excludes one common centre for every $9/4\le t<5/2$. Two centres
suffice throughout the registered interval: use $R=2+1/t$ for one side
and $R=8$ for two. These are the least values in their classes and meet
the bounds in (10)-(11) of the paper. Below $5/2$ the distinction really
is needed if I insist on this form of comparison.

**Computed.** The third prediction asks for the sign of

$$
 N_{pr}=K(16/t-4)-C_{pr}.
$$

The common remainder is exactly $N_{pr}+(6-15/t)I$. At $5/2$ the extra
term is zero. No finite block in the test spoiled the comparison there,
although the middle entry tends to zero along the balanced line.

**Open.** Is the common remainder nonnegative for every block and every
$5/2\le t\le9/2$? A proof of $N_{pr}\succeq0$ there would suffice.
The finite test does not supply it. Nothing here changes the spectral
floor or decides what a different kind of certificate could do.

## Checks and reproduction

I pushed the [registration](https://github.com/nurdymuny/gigi/commit/e2672e3eeba60df37da3f30cef67668ad5d7f18e)
before writing the test and the [program](https://github.com/nurdymuny/gigi/commit/a3c60ba3571d501531c6b4f0e5034f1b4d841081)
before collecting the blocks. I saved the unscored matrices and their digest
before running the scorer. All sign decisions used exact fractions and all
seven nonempty principal minors. Both the original and two-centre controls
passed throughout. The scorer distinguished the three test matrices and
rejected a missing block and a duplicate in place of a required block.

The separate operator assembly agreed on all 297 small blocks. The largest
absolute difference between ordered eigenvalues was below $5\times10^{-14}$
against a limit of $10^{-8}$. This checks the implementation, not the infinite
tail. The stretch and sector grids are deterministic, not statistical samples.

I used Python 3.12.10, NumPy 2.4.0 and SymPy 1.14.0. From the repository root,
choose a fresh output directory. Replace DIGEST with the value printed by
the first command:

```text
python -B scripts/sector_comparison.py collect run
python -B scripts/sector_comparison.py score run DIGEST
```

My unscored blocks.csv had SHA-256
`b4135df81bf1a8f368b14c6a7f7642b8c2b9ef8a29ba353750260ba30ce5f58c`.
The floating check can vary by platform. Compare the exact-row digest
and the exceptions digest in the receipt. The latter covers all 143
negative blocks, with every principal minor. A successful process exit
alone does not mean the predictions passed.
