# Helike touches her rival at cubic order: results

Bee Rosa Davis · 2 December 2026 · Results of the test registered in
[The arrow has charge one](the-arrow-has-charge-one-2026-12-02.md) (committed before this computation)

**COMPUTED.** The controls pass. The coupling $\bar z\,v^2$ is **present** in all three registered parts at all
three points. Q2's predicted slope is met to better than $10^{-8}$. One registered Q2 gate **fails** at
$x=-3$, and I keep it scored as a failure.

## Controls

| | $x=-3$ | $x=-5$ | tie $x=-4.6115842483$ |
| --- | --- | --- | --- |
| C0: cubic formula against the exact coefficient of `energy()` (20 directions) | pass | pass | pass |
| C0: constant $k$ in $\delta^{\mathsf T}H\delta=k\,E_2(\delta)$ | 2 | 2 | 2 |
| C1: largest forbidden block of $T$, relative to $\lVert T\rVert$ | $1.0\times10^{-17}$ | $1.7\times10^{-17}$ | $6.0\times10^{-18}$ |
| C2: published Hessian along Helike against $3k\,T(h,\cdot,\cdot)$ | pass | pass | pass |

C1 confirms the charge assignment: every block that charge forbids is zero to rounding. The allowed blocks are
not small; $\mathcal{HVV}$ is 11 to 18% of the whole tensor.

**The background is not a critical point.** $|\nabla E|$ is 89, 155 and 141 at the three points. This is the
field with a current, as in *By Enough*. So $T$ is the cubic Taylor coefficient about that field, not a coupling
of small oscillations about an equilibrium.

## Q1: is $\bar z\,v^2$ there?

$\kappa=\max|T(h,v,v)|/\lVert T\rVert_F$ over unit $h$ in the Helike plane:

| $v$ ranges over | $x=-3$ | $x=-5$ | tie | verdict |
| --- | --- | --- | --- | --- |
| (a) the whole charge-1 space, 4 dimensions | $8.76\times10^{-2}$ | $4.63\times10^{-2}$ | $5.32\times10^{-2}$ | present |
| (b) the rival's own doublet | $7.78\times10^{-3}$ | $2.90\times10^{-2}$ | $2.60\times10^{-2}$ | present |
| (c) charge 1, orthogonal to the gauge directions | $1.19\times10^{-2}$ | $3.16\times10^{-2}$ | $2.96\times10^{-2}$ | present |

All values clear the registered bar of $10^{-8}$ by at least five orders of magnitude. My prediction for
(a) and (b) was right. For (c) I made none; it is present too, so the coupling is not a gauge artifact.
On the rival's own doublet the coupling is weakest where Helike wins comfortably ($x=-3$). It is three to four times
larger at the tie and after the loss.

## Q2: what Helike does to the rival

The rival's doublet in the energy Hessian $H$ is exactly degenerate at each point (to about $10^{-15}$).
I moved the background by $\varepsilon h$ along Helike and read the doublet again.

| | predicted slope $c$ | measured at $\varepsilon=10^{-6}$ | sum / split at $\varepsilon=10^{-6}$ | registered gate |
| --- | --- | --- | --- | --- |
| $x=-3$ | 0.3623778588 | relative error $3.7\times10^{-9}$ | $1.4\times10^{-6}$ | **FAIL** (sum above $10^{-6}$) |
| $x=-5$ | 1.674542672 | $7.4\times10^{-10}$ | $3.0\times10^{-7}$ | pass |
| tie | 1.435534611 | $8.1\times10^{-12}$ | $3.5\times10^{-7}$ | pass |

The split is $\pm c\,\varepsilon$ to first order, as predicted. The slope matches $T$ at every $\varepsilon$ I
tried ($10^{-4}$ to $10^{-7}$). The $x=-3$ failure is in the sum: it is $1.4\times10^{-4}$, $1.4\times10^{-5}$,
$1.4\times10^{-6}$ and $1.5\times10^{-7}$ of the split at the four step sizes. That is proportional to
$\varepsilon$, which is what a second-order term looks like, and the first-order sum is zero. But my
registered bar at $\varepsilon=10^{-6}$ was $10^{-6}$, the measured value is $1.4\times10^{-6}$, and I did
not fix $\varepsilon$ in the registration. I keep this gate scored as a failure rather than choose a step that passes.

## What it says, and what it does not

**COMPUTED.** At quadratic order Helike and her rival do not touch: they are in different charge sectors, so
the Hessian is block diagonal. At cubic order they do. A Helike amplitude $\varepsilon$ splits the rival's
doublet by $\pm c\,\varepsilon$, so one rival direction gets cheaper at first order in her amplitude. At the
tie, $c\approx1.44$ in the units of $H$.

I would put it this way: she is not just the neighbour at the edge. Where she is present, she bends her rival's
doublet, and one half of it falls.

**Not claimed.** These are curvatures of a static energy about a non-critical field, not frequencies, rates or
quantum amplitudes. "Feeds" is a picture for the split, not a decay or resonance law. The split is in $H$; the
gauge-fixed form $H+GG^{\mathsf T}$ and the gauge-orthogonal compression were not run through Q2. Part (c) shows
the coupling survives on gauge-orthogonal directions, but not the size of the split there.

**OPEN.** Does the split move the edge? At finite Helike amplitude, the lower half of the rival doublet comes
down at rate $c$, and the edge in *By Enough* is set by where that rival meets her. Whether a nonlinear Helike
state reaches its own edge sooner is the next question. It needs its own registration.

## Receipts

[`research/charge-parity-20261202/cubic.py`](../../research/charge-parity-20261202/cubic.py) writes
[`cubic.json`](../../research/charge-parity-20261202/cubic.json). It uses the hash-checked builder and `energy()`
in `scripts/`, and exits 1 on a failed control. Q1 and Q2 are reported either way. Runtime is under 2 seconds.
