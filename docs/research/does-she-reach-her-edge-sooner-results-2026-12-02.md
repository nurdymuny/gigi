# She reaches her edge sooner: results

Bee Rosa Davis · 2 December 2026 · Results of
[Does Helike reach her edge sooner? Registration](does-she-reach-her-edge-sooner-prereg-2026-12-02.md)
(committed before this computation)

**COMPUTED.** Every control and every prediction passed. When the field already carries Helike with amplitude
$a$, her lower edge moves toward her. It moves by $\kappa|a|$ to first order, with
$\kappa=0.64727$, predicted from the cubic coupling and measured to $6\times10^{-7}$ relative. The kink at
$a=0$ is real. At larger amplitudes the motion slows.

## Controls

| | result | gate |
| --- | --- | --- |
| E0: edge at $a=0$ against the paper's cubic root | $-4.611584248322408$, difference $1.8\times10^{-15}$; one sign change on $[-5,-4]$; even and odd minima match the closed forms to $1.7\times10^{-14}$ | pass |
| E1: the half-turn still commutes at $a\ne0$ | $\lVert[A,R]\rVert/\lVert A\rVert=0$ at every point used | pass |
| E2: same edge for $h_1$, $h_2$, $+a$ and $-a$ | largest spread $7.1\times10^{-15}$ over all nine amplitudes | pass |

## Predictions

| | prediction | measured | |
| --- | --- | --- | --- |
| P1 | Helike does not move at first order | first-order block $3.8\times10^{-17}$ relative | pass |
| P2 | rival's doublet splits $\pm c_A$, traceless | $c_A=2.5126$ (in $A$, including the change of $G$); trace $2.1\times10^{-16}$ | pass |
| P3 | $x_*(a)=x_*(0)+\kappa\lvert a\rvert$, $\kappa=c_A/\partial_x\Delta>0$ | $\partial_x\Delta=3.88182$, $\kappa=0.6472725$; Richardson value $0.6472721$, relative error $6.2\times10^{-7}$ | pass |

The secant slopes $g(a)$ approach $\kappa$ from below: 0.64720 at $a=10^{-4}$, 0.64691 at
$5\times10^{-4}$ and 0.64655 at $10^{-3}$. The approach is linear in $a$, as the Richardson step assumed.

## Finite amplitude (P4, reported without a prediction)

| $a$ | edge $x_*(a)$ | shift | first-order prediction | ratio |
| --- | --- | --- | --- | --- |
| 0.01 | $-4.605183$ | 0.006401 | 0.006473 | 0.989 |
| 0.02 | $-4.598922$ | 0.012663 | 0.012945 | 0.978 |
| 0.05 | $-4.580933$ | 0.030651 | 0.032364 | 0.947 |
| 0.1 | $-4.553366$ | 0.058218 | 0.064727 | 0.899 |
| 0.2 | $-4.505802$ | 0.105783 | 0.129455 | 0.817 |
| 0.5 | $-4.403851$ | 0.207733 | 0.323636 | 0.642 |

For $a\le0.1$ a quadratic fit gives shift $\approx0.643\,a-0.610\,a^2$. The edge stayed bracketed in
$[-5,-4]$ at every amplitude. On the scale of the background ($y=1.5$, $|x|\approx4.6$), $a=0.5$ is about a
tenth of the field.

## What it says

At the bare field, Helike's lower edge is where her charge-1 rival meets her. Put some Helike into the field and
two things happen at first order. Her own level does not move: charge forbids it. Her rival's lower half falls:
the cubic coupling allows it. So the meeting point comes toward her. Her interval shrinks from the left, by the
same amount whichever way her amplitude points. The motion is a $|a|$ kink: the edge is not a smooth function of
her amplitude at zero.

I would say it this way: by enough, but not too much, and a little less of it when she is already there.

**Not claimed.** The background $M+ah$ is a field with given content, read by its Hessian, as in the edge
paper. It is not a solution of an equation of motion, and the amplitudes are not dynamics. The upper edge
was not studied. The slowing at larger $a$ is measured, not explained.

## Receipts

[`research/charge-parity-20261202/edge.py`](../../research/charge-parity-20261202/edge.py) writes
[`edge.json`](../../research/charge-parity-20261202/edge.json). It uses the hash-checked builder, exits 1 on a
failed control, and runs in about one second. One fix came before the first run produced any number: a
keyword name that Python rejects (`g_1e-3=`) was renamed.
