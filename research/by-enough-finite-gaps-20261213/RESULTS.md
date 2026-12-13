# Both finite sector-4 gaps are certified at e = 0.005

13 December 2026. Pull first: the clean research worktree fast-forwarded
to 43b967ee. Its earlier finite-e result bounds the even pair for
$0<|e|\le 3\times10^{-4}$. The present result is at **one** finite
amplitude and includes the intervening half-turn-odd mode. No earlier
certificate, manuscript, or deposit was changed.

## Certificate

The field is the same split $(3/2+e,3/2-e)$ in the physical reduced
sector $j=4$ at stretch $t=3$. Fix $e=1/200$. Starting with the pinned
rational bracket $[a,b]=[-1001332/2848089,-748955/2130253]$, take the
single closed slab

$$
X = [a+0.132669753756\,e^2,\ b+0.132669753760\,e^2].
$$

The outward decimal display of $X$ is
$[-0.351576988506448490,-0.351576988506283567]$; the assertion is
on the exact rational slab, not the rounded display. The displacement
from the unsplit root lies in
$[0.000003316743679077,0.000003316744008823]$.
For **every** $x\in X$, the lowest three eigenvalues $\lambda_1,\lambda_2,\lambda_3$
of the gauge-orthogonal sector-4 compression have half-turn parities
$(+,-,+)$. Both adjacent gaps have positive enclosures:

| Gap | Certified outward enclosure |
| --- | ---: |
| $\lambda_2-\lambda_1$ | [0.0000041796103690, 0.0000041821301382] |
| $\lambda_3-\lambda_2$ | [0.0000041797683859, 0.0000041822881551] |

Subtracting the unsplit value $\lambda_H(x)$, the separate level
brackets are:

| Level | Half-turn parity | Relative eigenvalue enclosure |
| --- | --- | ---: |
| 1 | Even | [0.0000013994775414, 0.0000014017152439] |
| 2 | Odd | [0.0000055813256129, 0.0000055816076797] |
| 3 | Even | [0.0000097613760656, 0.0000097636137681] |

## How detuning and remainder were bounded

- Recenter with the certified shift coefficient, not a minimizer
  fitted at finite $e$. The signed difference between the two
  even-model diagonal entries is in
  $[1.490391,1.669947]\times10^{-10}$ over $X$. Including the Schur
  remainder, the absolute diagonal difference is at most
  $2.3957165\times10^{-9}$ over the spectral box.
- Reduce by both the half-turn and charge parity, accounting for
  all four joint blocks. Gauge rank is $15$, so the physical space
  has dimension $30$. The complementary bordered blocks together
  have exactly $15$ negative directions, equal to the gauge dimension.
  At the bottom of the spectral box there is no lower physical mode.
- The norm bounds for the exact Schur remainder, uniform in $X$
  and $\mu\in[-10^{-5},2\times10^{-5}]$, are
  $1.1143610\times10^{-9}$ (half-turn-even cluster) and
  $1.410319\times10^{-10}$ (half-turn-odd cluster).
  These come from the cancellation-preserving resolvent identity with
  the moving gauge border, not a fitted fourth-order coefficient.
- The rival chart and the remaining coordinate columns form an
  invertible frame, with identity cluster field mass. Bordered
  Schur congruence and Weyl's inequality give physical negative
  counts $0\to1$, $1\to2$, and $2\to3$ across the three disjoint
  brackets, respectively. Subtract their outward endpoints at the
  same $x$: the common shift $\lambda_H(x)$ cancels.

The previous floating-point check at this amplitude is consistent
with both intervals but did not supply them. This does not locate the
actual minimizing detuning, extend to other amplitudes or sectors,
or certify a quantum gap.

## Gates and replay

- [SPEC.md](SPEC.md) was frozen first; initial red was the missing
  module. All six [planted tests](test_finite_gaps.py) passed after
  implementation. Removing the cross response and the lower-mode
  exclusion failed their designated tests before restoration.
  See [controls.json](controls.json).
- The first real certificate passed with the frozen domain and gates.
  No sweep, slab subdivision, or finite-e fit. The midpoint
  eigensolver in the verifier only proposes a dyadic congruence;
  interval invertibility and diagonal dominance certify its inertia.
- [receipt.json](receipt.json) contains rational and outward decimal
  endpoints, the verified solve and inertia bounds, and the input
  hashes. SHA-256:
  09af27c99a4993f5bfa616389e751c9007852892d162dbf283a01a70fe7970d4.

From this directory within the pinned research checkout:

    python -B verify_controls.py --output replay-controls.json
    python -B run_finite_gaps.py --controls replay-controls.json --output replay-receipt.json

Both commands refuse to overwrite a receipt. No commit, push, or
publication was made for this certificate.
