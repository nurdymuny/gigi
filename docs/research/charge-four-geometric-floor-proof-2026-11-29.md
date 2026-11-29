# Step 4: the axial-transverse floor at charge four

The charge circle does not turn the axial row. The compensating colour
rotation does not turn it either. The earlier geometric estimate let
the whole potential pay for the charge motion. Keeping the axial
energy separate gives a stronger bound without changing the potential.

## Form proof

Take the same colour-singlet charge-$m$ form core as in
[Six Shapes, section 9](../papers/six-shapes/sections/s9-fences.tex).
Let $A$ be the first row and $B$ the two remaining rows of the field.
Write $G=\nabla W$ and $Z=\mathbf X-\Gamma_{Y_*}$ with
$Y_*=-g\sqrt t X_1$, the compensating colour generator. The first row
is zero in both $\mathbf X$ and $\Gamma_{Y_*}$, since
$[X_1,X_1]=0$. The last term of the published completed square is
exactly $t|G_A|^2$. Subtracting it gives the exact transverse norm
identity

\[
 Z_A=0,\qquad |Z_B|^2=t|G_B|^2,\qquad G_B\cdot Z_B=0 .
\]

The last equality follows from invariance of $W$ and $Z_A=0$. The
determinant term of $W$ is linear in each row, so
$\Delta_A W=3\sqrt t$ and $\Delta_B W=6/\sqrt t$. Set
$\sigma_A=3\sqrt t/2$ and $\sigma_B=3/\sqrt t$.

For a normalized core state $\psi$, define
$K_j=\|\nabla_j\psi\|^2/2$ and
$P_j=\|\psi G_j\|^2/2$ for $j=A,B$.
The full form is exactly $E=(K_A+P_A)+(K_B+P_B)$. In the real
$L^2$ inner product, integration by parts in the original flat
coordinates gives

\[
 \langle\psi G_A,\nabla_A\psi\rangle=-\sigma_A,
 \qquad
 \langle\psi G_B,\nabla_B\psi\rangle=-\sigma_B.
\]

There is no zero denominator: both pairings are nonzero. The charge
identity gives
$\langle i\psi Z_B,\nabla_B\psi\rangle=\pm m$,
and $\|i\psi Z_B\|^2=2tP_B$. In the axial block use Cauchy--Schwarz.
In the transverse block, subtract the two orthogonal projections onto
$\psi G_B$ and $i\psi Z_B$; the squared residual is nonnegative.
For $m\ne0$ the second projection also has a nonzero denominator. Thus

\[
 4P_AK_A\ge\sigma_A^2,\qquad
 4P_BK_B\ge\sigma_B^2+m^2/t .
\]

Apply arithmetic-geometric mean in each block separately and take the
infimum on the form core:

\[
 E_{0,m}\ge \sigma_A+\sqrt{\sigma_B^2+m^2/t}
   =\frac{3t/2+\sqrt{9+m^2}}{\sqrt t}.
\]

This splits the derivatives and squared norms, not the state or the
Hamiltonian into independent systems. $G_A$ and $G_B$ still depend on
all the rows. The argument divides only by global norms of vectors on
the form core, not by a pointwise orbit length. It covers both wells
and singular rank strata, with no localization or finite-basis step.

At $t=3$, $m=\pm4$, the right side is $19/(2\sqrt 3)$, with exact
square $361/12$. The previous pooled estimate had square $289/12$.
The [spec](charge-four-geometric-floor-spec-2026-11-29.md) fixes the
five comparisons and the controls; the published pointwise barrier
itself is unchanged.

## Fixed-coupling comparison

Only the radical is enclosed, not the eigenvalue. Integer square root
gives the outward interval `[5.4848275573, 5.4848275574]`. Subtracting
each exact T8 ceiling from the lower endpoint gives:

| g^2 | Neutral upper ceiling | Lower margin, both charge signs |
| ---: | ---: | ---: |
| 0.002 | 5.12221 | 0.3626175573 |
| 0.004 | 5.12196 | 0.3628675573 |
| 0.03 | 5.11796 | 0.3668675573 |
| 0.05 | 5.11395 | 0.3708775573 |
| 0.07 | 5.11399 | 0.3708375573 |

Together with the [charge-five and charge-six results](charge-five-geometric-floor-results-2026-11-29.md)
and the published higher-charge barrier, this leaves magnitudes one
through three open at the five registered couplings in the reduced
model. It does not close H8.

## Gate evidence

The executable pooled baseline refused the first ceiling before
enabling the row split. The final tests reject removal of any of the
three contributions, unequal sign floors, a ceiling tie, and altered
receipt data. Exact nine-coordinate checks and the Gaussian moment
control verify the partial Laplacians, the transverse norm identity,
and the partial derivative pairings. The 22 focused tests and the two
existing origin-splitting controls passed. Charges five and six replayed
byte-for-byte; the [charge-four receipt](../../research/h8-charge-four-geometric-20261129/receipt.json)
uses the same pinned T8 input. No grid, eigensolve, or localization ran.

```powershell
python -B -m unittest discover -s scripts -p 'test_h8_geometric_charge_floor.py' -v
python -B scripts/check_h8_geometric_charge_floor.py --charge 4
```
