# Every sector at the top edge: results

Bee Rosa Davis · 2 December 2026 · Results of
[Every sector at the top edge: registration](every-sector-at-the-top-prereg-2026-12-02.md) (committed before this
computation)

**COMPUTED.** The controls pass. The charge rule got the speed of every sector's edge right (13 of 13). It got
sharp-or-soft right in 11 sectors, failed in one (sector 2) and could not be seen in one (sector 11). My guess
about the top edge was wrong. Sector 4 holds it through $a=0.2$; by $a=0.5$, sector 2 has taken it.

## Controls

- **S0 passes in all thirteen sectors.**
  - Exactly one charge sign pattern commutes; in sector 0 the $V$ factor is trivial, so its sign does not matter.
  - Both twist charges $\pm(l+2)$ carry the closed-form twist eigenvalue to $10^{-10}$.
  - The half-turn commutes with Helike present.
- **S1 passes.** The lowest sector edge is sector 4 at $-0.371581725150206$, $2.4\times10^{-13}$ from the archive.

## Each sector

| $j$ | own edge at $a=0$ | competitor charge | rule R1 | G1 window exponent (rule) | G1 | edge speed $g$ at $a=10^{-3}$ | G2 order |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | $+0.045823$ | 0 | soft, $k=1$ | 1.003 (1) | pass | $-1.6\times10^{-5}$ | second, pass |
| 1 | $-0.311775$ | 3/2 | soft, $k=2$ | 2.013 (2) | pass | $-6.5\times10^{-5}$ | second, pass |
| 2 | $-0.283958$ | 1 | soft, $k=1$ | **0.663** (1) | **FAIL** | $\mathbf{-0.2263}$ | **first**, pass |
| 3 | $-0.267283$ | 1/2 | soft, $k=2$ | 1.978 (2) | pass | $-1.5\times10^{-4}$ | second, pass |
| 4 | $-0.371582$ | 0 | soft, $k=2$ | 2.029 (2) | pass | $+7.3\times10^{-5}$ | second, pass |
| 5 | $-0.287037$ | 1/2 | soft, $k=2$ | 2.039 (2) | pass | $+5.0\times10^{-6}$ | second, pass |
| 6 | $-0.217024$ | 1 | soft, $k=2$ | 2.136 (2) | pass | $\mathbf{-0.0833}$ | **first**, pass |
| 7 | $-0.154131$ | 3/2 | soft, $k=2$ | 2.054 (2) | pass | $+7.0\times10^{-6}$ | second, pass |
| 8 | $-0.098015$ | 2 | soft, $k=2$ | 2.081 (2) | pass | $+7.3\times10^{-6}$ | second, pass |
| 9 | $-0.048319$ | 5/2 | soft, $k=2$ | 2.068 (2) | pass | $+4.5\times10^{-5}$ | second, pass |
| 10 | $-0.021071$ | 6 | sharp | window $\le3\times10^{-15}$ | pass | $+4.8\times10^{-6}$ | second, pass |
| 11 | $-0.018138$ | 13/2 | soft, $k=7$ | window $2.5\times10^{-11}$ at $a=0.2$ | unresolved | $+4.1\times10^{-6}$ | second, pass |
| 12 | $-0.015790$ | 7 | sharp | window $\le5\times10^{-14}$ | pass | $+3.6\times10^{-6}$ | second, pass |

For second-order sectors, $g$ is the slope at $a=10^{-3}$; the edge moves as $a^2$. The ratio test gave
$r=0.4995$ to $0.5000$ for them and $1.0001$ and $1.0003$ for sectors 2 and 6.

**What the rule got right.** Every sector whose competitor is a $\pm1$ pair moves at first order, with the
kink, and every other sector moves at second order. Two sectors stay sharp: 10 and 12, with competitor charges 6
and 7. There $\big|q_c-(l+2)\big|$ is odd, so the half-turn keeps them apart. Every odd sector softens, as the
half-integer rule says it must, and the soft exponents match the number of charge-2 steps.

**Where it failed.** In sector 2 the predicted window exponent was 1, and I measured 0.663. Sector 2 is also the one
first-order sector whose coupling is first order ($k=1$). Its competitor pair splits at the same order as the
coupling, so the simple gap-over-slope picture behind G1 does not hold there. That reading is after the fact,
and I have not tested it. I keep G1 scored as a failure.

## Who holds the top edge (G3)

| $a$ | top edge | sector | runner-up |
| --- | --- | --- | --- |
| 0.01 | $-0.37157$ | 4 | 1 at $-0.31178$ |
| 0.05 | $-0.37140$ | 4 | 1 at $-0.31194$ |
| 0.1 | $-0.37085$ | 4 | 1 at $-0.31245$ |
| 0.2 | $-0.36864$ | 4 | 2 at $-0.32734$ |
| 0.5 | $-0.35398$ | **2** | 4 at $-0.35209$ |

I guessed sector 4 would keep it to $a=0.5$. It does not. Sector 4's edge drifts outward slowly, at second
order. Sector 2's edge comes toward her at first order, $0.226|a|$. Between $a=0.2$ and $0.5$ sector 2 overtakes,
and the top of her band starts falling.

## What it says

The same thing happened at both ends of the band, for the same reason. At the bottom, her charge-1 rival in
sector 0 splits at first order and the edge moves toward her by $0.647|a|$. At the top, the sector whose
competitor is a $\pm1$ pair also moves at first order. It starts farther away, catches up, and takes over. Where
the competitor's charge is 1, one charge-2 step of Helike is enough to split it, and that is where the band
closes fastest from both sides.

So: by enough, but not too much. With Helike present, her own amplitude narrows the band from both ends. The
first-order competitors (charge $\pm1$) set the pace.

**Not claimed.** As before, $M+ah$ is a field with given content, read by its Hessian. Sectors above 12 were not
tested. The sector 2 failure is not explained.

## Receipts

[`sectors.py`](../../research/charge-parity-20261202/sectors.py) writes
[`sectors.json`](../../research/charge-parity-20261202/sectors.json). It uses the hash-checked builder and exits 1 on
a failed control.
