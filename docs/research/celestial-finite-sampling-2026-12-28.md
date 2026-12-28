# Two Windows, One Curve

28 December 2026 | **PROVED in the draft:** finite sampling bounds | **COMPUTED earlier:** synthetic calibration

[Paper (17-page draft)](../papers/celestial-memory/two-windows.pdf) |
[LaTeX and figure source](../papers/celestial-memory/two-windows.tex) |
[First paper](../papers/celestial-memory/memory-note.pdf) |
[Study registration](celestial-memory-registration-2026-12-28.md) |
[Results](celestial-memory-results-2026-12-28.md) |
[Code](../../scripts/celestial_memory.py) |
[Data and replay instructions](../../research/celestial-memory-20261228/README.md)

I have one record. I can ask for the difference between an average and the
average over twice as much time. I can also ask for the difference when I
triple the time. If I am allowed twelve answers, can I draw the curve between
them? What would a thirteenth answer buy me?

For a specified slope bound and tolerance, the thirteenth answer is decisive.
The fourteenth, fifteenth and sixteenth cannot improve the best worst-case
guarantee, even if I start over and choose every scale again. The seventeenth
can. The unit I am counting is a signed comparison, not a detector sample.

## What I measured first

In [New Gravitational Memories](https://arxiv.org/abs/1502.06120), Pasterski,
Strominger and Zhiboedov derive a relative delay for light travelling around
a loop in opposite directions. The time integral of the shear enters the
circulation in their equation (4.5). My question concerns the stability of
reading one fixed angular component. The [conformal basis](https://arxiv.org/abs/1705.01027)
and the [memory and Goldstone pairing](https://arxiv.org/abs/2202.11127)
give different mathematical tools for describing the radiation and testing
its memory. A complete basis does not by itself give an error bound for a
particular measurement.

For a concrete example, take $c_T(u)=T/[\pi(u^2+T^2)]$. Its area is one at
every width. Its norm in the radiative convention of the first paper is
$1/(2T)$. Subtracting $c_T$ from $c_1$ changes the full area from one to
zero even as the distance between the two packets tends to zero.

For the earlier registered study I used $I_U=\int_{-U}^U c(u)\,du$ and
$W_{r,U}=(rI_U-I_{rU})/(r-1)$. These are two rows from the
[finite-window record](../../research/celestial-memory-20261228/windows.csv)
at $T=100$, $r=2$:

| Half-width $U$ | $W$ on $c_1$ | $W$ on $c_1-c_{100}$ |
| ---: | ---: | ---: |
| 10 | 0.904902 | 0.903666 |
| 10000 | 0.999905 | 0.009453 |

I changed the duration without changing either packet. The first pair of
numbers agreed closely; the full areas did not.

- **Window test.** The predicted nonzero zeros of the reduced Mellin kernel
  are $2\pi n/\log r$. Across four ratios I located 27 indexed zeros, each
  at three scales and two quadrature orders. Those are 162 detections, with
  maximum absolute location error below $3\times10^{-11}$. They are zeros
  of the measurement kernel, not of a gravitational wave.
- **Helike comparison.** Across $T=10,100,1000$, the largest principal sine
  between the two radiation planes fell from 0.09714282 to 0.000999996.
  In the chosen units the signed response operators stayed distance 2 apart.
  I supplied the signed response separately. GIGI compared the planes;
  it did not infer an unobserved tail. All 132 native comparisons passed.

These were synthetic calibration checks at the
[results commit](https://github.com/nurdymuny/gigi/tree/7d4fc691a8095e248188a0de557bac8541683a97/research/celestial-memory-20261228).
They did not test the finite schedules below. See also the
[mathematical checks and corrections](celestial-memory-sharpening-2026-12-28.md).

## What the finite problem asks

Write $A(U)=I_U/(2U)$. One report in the new problem is

$$
D_r(U)=\frac{r-1}{2rU}W_{r,U}=A(U)-A(rU),\qquad r\in\{2,3\}.
$$

The observer returns that one number, not both averages. I restrict the
half-widths to $[U_0,6U_0]$ and want the whole relative curve

$$
F(x)=A(U_0\,6^x)-A(U_0),\qquad 0\le x\le1.
$$

The two permitted steps in this coordinate are $\alpha=\log_6 2$ and
$1-\alpha=\log_6 3$. Moving forward by the first or backward by the second
implements one irrational rotation. Its orbit is dense, but the physical
ends are **not** the same point. I have to pay to find the difference
between the first and last averages.

## How much can be recovered?

**Theorems 3.1 and 4.1, pp. 4–6.** Suppose $F$ has known modulus of continuity
$\omega$. Assign each measured edge its error allowance and each unmeasured
move of length $d$ the cost $\omega(d)$. The exact worst-case uniform error
is the greatest shortest-path cost from the anchor to a target point.
Opposite signs of the distance function give identical zero readings.
That is also why choosing the next scale after seeing earlier answers
cannot improve the deterministic worst case.

For $n\ge1$ noiseless calls, let $G_n,s_n$ be the largest and smallest
circular gaps made by the first $n$ multiples of $\alpha$, starting at zero.
The optimal error is

$$
R_n(0)=\omega\left(\min\left\{\frac{G_n}{2},
\max\left(\frac{G_{n+1}}2,s_{n+1}\right)\right\}\right).
$$

The smallest gap enters because the last interval can have a known value at
only one end. The lower bound covers disconnected lists of comparisons too.

**Theorem 5.1, pp. 6–8.** Suppose the slope in normalized log scale is bounded
by $K>0$. Set the tolerance to $K/20$, an absolute error, not a percentage
of the unknown curve. In units of $U_0$, each arrow below costs one report:

$$
\begin{aligned}
1&\to2\to4\to4/3\to8/3\to16/3\to16/9,\\
1&\to3\to3/2\to9/2\to9/4\to9/8\to27/8,\\
2&\to6.
\end{aligned}
$$

Put $u=8\alpha-3$ and let $\delta$ bound the error in each normalized
report. For $0\le\delta\le K/1000$ the optimal error at **each** budget
from 13 through 16 is $Ku/2+4\delta$. Five long gaps tie for the largest
uncertainty. The proof shows why even a rearranged design with sixteen
calls leaves one such gap.

| Per-report allowance | Minimum calls for $K/20$ |
| --- | ---: |
| $0\le\delta\le\delta_*$ | 13 |
| $\delta_*<\delta\le K/1000$ | 17 |

Here $\delta_*=(K/4)(1/20-u/2)$. For the seventeen-call design, start at
one and repeatedly triple the current scale if it is below two, otherwise
halve it. This replaces the earlier schedule.

## The distinction that changes the answer

**Theorem 6.1, p. 9.** A positive error allowance on every report limits the
value of a long chain. With $Q=\lfloor\omega(1)/\delta\rfloor$, at most
$2Q+1$ calls attain the same worst-case accuracy as all comparisons.

**Theorems 7.1 and 8.1, pp. 10–13.** Now suppose all reports are exact functions
of the same perturbed radiation record. Its error is paid once. The
measurement vectors span a subspace; the projector and the signed data give
an explicit reconstruction and a sharp error certificate for that list.

Let $R$ bound the radiative norm of the signal, $\epsilon<R$ the norm of
the common error, and $\Psi(d)$ the norm of the difference of two averaging
kernels at log separation $d$ (equation 7.1). Every finite list has error
strictly above $\epsilon\Psi(1)$, the all-scales limit. But for $N\ge2$
the endpoint schedule and linear interpolation give

$$
\|\widehat F-F\|_\infty\le
\epsilon\Psi(1)+R\,\frac{\log 6}{2\pi}\sqrt{\frac{\log 2}{2}}\,G_N.
$$

This gives a sufficient count for any positive margin above the limit.
**Open:** the minimum count at such a margin for this radiation-norm class.
The thirteen-call lower bound is for the slope class, not for this class.

Neither observer can recover the absolute offset or the missing time tail
from the relative curve. Page 13 treats the full-area target separately.
The [registered minimax study](celestial-minimax-registration-2026-12-28.md)
concerns moment recovery, not the finite curve counts. No new numerical run
was used to test these schedules.

## Computational record and reproduction

Appendix A (pp. 15–17) records the two registered calibration checks and
the separate arithmetic check of the finite schedules. Figures 1, 4 and 5
use the archived rows. Figures 2 and 3 are consequences of the proof.

The [reader and rational checker](../papers/celestial-memory/sampling_record.py)
uses only the Python standard library. It verifies the candidate hashes,
counts and numerical discrepancies, compares the figure coordinates with
the archived rows and checks the finite inequalities at both ends of the
enclosure of $\alpha$. The [record](../papers/celestial-memory/sampling-record.txt)
includes the input digests. This does not rerun the original experiment.

From `docs/papers/celestial-memory/` in a checkout:

```text
python -B sampling_record.py
pdflatex -no-shell-escape two-windows.tex
pdflatex -no-shell-escape two-windows.tex
```

The paper builds directly from its source, the [house style](../papers/celestial-memory/dgstyle.tex)
and the [plot coordinates](../papers/celestial-memory/sampling-data.tex).
Use `python -B sampling_record.py --write` only to regenerate the latter.
