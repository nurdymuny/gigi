# Two Windows, One Curve

*The Geometry and Optimal Recovery of Gravitational Spin Memory*

28 December 2026 | **Proved:** rates and finite sampling bounds | **Certified:** seven minimax intervals | **Computed:** synthetic calibrations

[Paper (research draft)](../papers/celestial-memory/two-windows.pdf) |
[LaTeX and figure source](../papers/celestial-memory/two-windows.tex) |
[First paper](../papers/celestial-memory/memory-note.pdf) |
[Study registration](celestial-memory-registration-2026-12-28.md) |
[Results](celestial-memory-results-2026-12-28.md) |
[Code](../../scripts/celestial_memory.py) |
[Data and replay instructions](../../research/celestial-memory-20261228/README.md)

## How well can I measure the full memory?

The same record can be consistent with two different values of integrated
shear. The question is how far apart those values can be. Assume the
integrated absolute shear outside $[-U,U]$ is at most $MU^{-p}$ for every $U>0$,
with an error radius $\epsilon$ in the radiative norm of the paper.
For the moment of order $n=0,1$ and $p>n$, Theorem 2.1 gives the minimax error

$$
C_{n,p}M^{(n+1)/(p+1)}\epsilon^{(p-n)/(p+1)}.
$$

The spin-memory channel uses $n=0$. The first moment $n=1$ requires one
more power of decay. The exponents of $\epsilon$ are the harmonic measures
seen from the corresponding scalar Mellin poles. The proof uses dilation.

**Theorem 3.1, Table 1 and Appendix B.** At $p=1$ the normalized area
constant lies between 2.060960884 and 2.061523688. A compensated pair at
ratio 7.73594 is within 1.014% of optimal. The two-box guarantee is within
2.722% for all four tabulated area cases. A plain odd window is within 2%
for all three first-moment cases. These are bounds on a deterministic
free-field problem in one angular channel, not detector sensitivities.

I used the fourteen fixed fine-grid CSVs from the
[registered comparison](celestial-minimax-registration-2026-12-28.md).
The [original results](celestial-minimax-results-2026-12-28.md) retain
the sampled scores and unsuccessful predictions. The new
[verifier](../papers/celestial-memory/certify.py) bounds the tail on
every interval, corrects window means exactly and encloses both frequency
integrals by rational arithmetic. The [record](../papers/celestial-memory/minimax-proof.txt)
lists all seven outward intervals and the witness adjustments. The gap
for the area case at $p=3$ is still above the registered 2% target.
The shapes in Figure 3 are properties of these particular witnesses.

## What if I cannot extend the record?

The ratio 7.73594 cannot fit a sixfold range. I can ask for the difference between an average and the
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

**Theorems 5.1 and 6.1, pp. 8–10.** Suppose $F$ has known modulus of continuity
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

**Theorem 7.1, pp. 10–12.** Suppose the slope in normalized log scale is bounded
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

**Theorem 8.1, p. 13.** A positive error allowance on every report limits the
value of a long chain. With $Q=\lfloor\omega(1)/\delta\rfloor$, at most
$2Q+1$ calls attain the same worst-case accuracy as all comparisons.

**Theorems 9.1 and 10.1, pp. 14–17.** Now suppose all reports are exact functions
of the same perturbed radiation record. Its error is paid once. The
measurement vectors span a subspace; the projector and the signed data give
an explicit reconstruction and a sharp error certificate for that list.

Let $R$ bound the radiative norm of the signal, $\epsilon<R$ the norm of
the common error, and $\Psi(d)$ the norm of the difference of two averaging
kernels at log separation $d$ (equation 9.1). Every finite list has error
strictly above $\epsilon\Psi(1)$, the all-scales limit. But for $N\ge2$
the endpoint schedule and linear interpolation give

$$
\|\widehat F-F\|_\infty\le
\epsilon\Psi(1)+R\,\frac{\log 6}{2\pi}\sqrt{\frac{\log 2}{2}}\,G_N.
$$

This gives a sufficient count for any positive margin above the limit.
**Open:** the minimum count at such a margin for this radiation-norm class.
The thirteen-call lower bound is for the slope class, not for this class.

Section 7.1 gives the rotation-gap recursion behind the count. In ratios
of widths each of the five longest gaps splits as
$(32/27)=(9/8)(256/243)$: a Pythagorean minor third into a whole tone and
a limma. The same near returns control how close the two sets of kernel
zeros come. The count also has to pay for the physical endpoint.

## How much area can the same instrument recover?

Neither observer can recover the absolute offset or the missing time tail
from the relative curve. In Section 11 I return to integrated shear with
the absolute tail bound and no upper budget on the signal norm. For
$B=6U_0$ the best effective ratio on a perfect record is
$\min(6,1+1/p)$. At $p=1$ one call attains the exact error $4M/B$.

For one noisy field, Theorem 11.2 minimizes the exact worst-case bias
plus the common noise cost of a single compensated weight. Equation
(11.4) gives converging bounds from finite schedules. At $p\ge1$ and
any positive common noise radius, Theorem 11.3 rules out attainment
by any finite list. For smaller $p$, (11.7) tests whether two endpoint
comparisons already attain the optimum. This is a different target and
signal class from the curve in Theorem 10.1.

The [registered minimax study](celestial-minimax-registration-2026-12-28.md)
concerns moment recovery, not the finite curve counts. No new numerical run
was used to test these schedules.

## Computational record and reproduction

Appendix A records the two registered calibration checks and
the arithmetic of the finite schedules. Figures 1, 7 and 8 use the calibration
records. Figures 4–6 illustrate the sampling proof. Appendix B
verifies the bounds underlying Table 1 and Figures 2 and 3 without a new search.

The [reader and rational checker](../papers/celestial-memory/sampling_record.py)
uses only the Python standard library. It verifies the candidate hashes,
counts and numerical discrepancies, compares the figure coordinates with
the archived rows and checks the finite inequalities at both ends of the
enclosure of $\alpha$. The [record](../papers/celestial-memory/sampling-record.txt)
includes the input digests. This does not rerun the original experiment.

The minimax checker converts CRLF to LF before hashing its fourteen CSV
inputs. The SHA-256 hashes in `minimax-proof.txt` therefore compare the
same text across platforms. The package manifest instead hashes the
exact bytes delivered, including their line endings.

From `docs/papers/celestial-memory/` in a checkout:

```text
python -B sampling_record.py
python -I -B certify.py
pdflatex -no-shell-escape two-windows.tex
pdflatex -no-shell-escape two-windows.tex
```

The paper builds directly from its source, the [house style](../papers/celestial-memory/dgstyle.tex)
and the [sampling](../papers/celestial-memory/sampling-data.tex) and
[moment](../papers/celestial-memory/minimax-data.tex) plot coordinates.
Use `python -B sampling_record.py --write` only to regenerate the sampling coordinates.
