# Step 4: paired transverse rotations at charge two

One circular mode can stop paying potential energy when its frequency
goes to zero. A colour singlet still cannot put all its turning into
that mode: the other circular mode must cancel its colour angular
momentum. This is the constraint that the previous row-split estimate
did not use.

## Axial and transverse forms

Use the same reduced colour-singlet SU(2) form, spatial circle, and
compact smooth charge form core as
[Six Shapes](../papers/six-shapes/sections/s2-setup.tex). Write
$x=X_1$, $b=X_2$, $c=X_3$, $a=\sqrt t$, and $u=1/a$.
The axial form $K_A+P_A$ is the $x$ oscillator with restoring force
$a x-g b\times c$, at fixed $(b,c)$. Its ordinary shifted-oscillator
bound is $3a/2$ after integration. No odd-parity condition is used.

For the transverse form $K_B+P_B$, fix $x$ with $r=|x|>0$ and
choose an oriented orthonormal colour frame with first axis $x/r$.
The longitudinal coordinates of $b,c$ give the complex coordinate
$z_0=b_1+ic_1$. Put $z_b=b_2+ib_3$, $z_c=c_2+ic_3$, and

\[
 z_+=(z_b+iz_c)/\sqrt2,\qquad z_-=(z_b-iz_c)/\sqrt2 .
\]

These are three real two-planes: the transformation is orthogonal
on the six real entries of $(b,c)$. It preserves flat measure
and the kinetic form in $(b,c)$. The two transverse rows of
$\nabla W$ are $ub+g x\times c$ and $uc-g x\times b$. Since
$x\times$ acts by $ir$ on the perpendicular colour plane, the
same coordinate change turns these two rows into
$(u z_0,(u+gr)z_+,(u-gr)z_-)$. The transverse potential is
therefore the sum of three isotropic planar oscillator potentials,
with frequencies

\[
 w_0=u,\qquad w_+=|u+gr|,\qquad w_-=|u-gr|.
\]

No derivative in $x$ is taken after choosing this frame. The bound
is uniform in the slice, including at zero frequency. The exceptional
slice $x=0$ does not affect the original Lebesgue integral.

## What the two rotations require

The spatial circle rotates the three planes with signs $(+,+,-)$.
Colour rotation about $x$ fixes the longitudinal plane and rotates
both circular planes with sign $+$. Expand the slice into angular
Fourier labels $(\ell_0,\ell_+,\ell_-)$ in the three planes. The
original form is diagonal in these labels because the kinetic form
and the potential are invariant under the three plane rotations.
Colour invariance and charge give, on every nonzero component,

\[
 \ell_++\ell_-=0,\qquad
 \ell_0+\ell_+-\ell_-=\pm m .
\]

A planar oscillator at positive frequency $w$ has energy
$w(N_++N_-+1)$ and angular index $N_+-N_-$ in its
[circular creation basis](https://ocw.mit.edu/courses/8-06-quantum-physics-iii-spring-2016/3e3e804176b9c697b16abd811b5dfa89_MIT8_06S16_Supplementry.pdf)
(the oscillator part of the operator, without the magnetic angular
term). Its form on an angular component is at least
$w(1+|\ell|)$ times its squared norm. If $w=0$ the same lower
bound is simply zero by nonnegativity of the kinetic form; no
oscillator basis or inverse frequency is needed there.

Apply this estimate to each plane on a Fourier component.
Writing $k=\ell_+=-\ell_-$ and using
$w_++w_-\ge2u$, the transverse lower bound on that component is

\[
 u(1+|\ell_0|)+(w_++w_-)(1+|k|)
 \ \ge\ u(3+|\ell_0|+2|k|)
 \ \ge\ u(3+|m|).
\]

The last step uses $|\ell_0+2k|=|m|$. Summing orthogonal components
and integrating over $x$ gives the same bound for the transverse
form of a normalized state. With the independent axial estimate,
taking the infimum on the original form core gives

\[
 E_{0,m}\ge \frac32\sqrt t+\frac{3+|m|}{\sqrt t}.
\]

This separates the form, not the full wavefunction or Hamiltonian.
Both wells and both sides of the soft frequency are included.
The [registered comparison](charge-two-geometric-floor-spec-2026-11-29.md)
applies it only at $t=3$, $m=\pm2$, where the lower bound is
$19/(2\sqrt 3)$ and its exact square is $361/12$.

## Five fixed comparisons

The exact checker encloses the lower-bound expression, not the
eigenvalue, in `[5.4848275573, 5.4848275574]`. Subtract the unchanged
T8 ceiling from the lower endpoint:

| g^2 | Neutral upper ceiling | Lower margin, both charge signs |
| ---: | ---: | ---: |
| 0.002 | 5.12221 | 0.3626175573 |
| 0.004 | 5.12196 | 0.3628675573 |
| 0.03 | 5.11796 | 0.3668675573 |
| 0.05 | 5.11395 | 0.3708775573 |
| 0.07 | 5.11399 | 0.3708375573 |

Both signs of charge two are excluded at these five couplings in
the stated reduced model. With the previously certified charges
and the published high-charge barrier, only charge magnitude one
still needs a registered comparison. H8 is not marked closed.

## Gate evidence

The executable previous row-split estimate refused the first
ceiling before enabling the paired bound. The focused checks verified
the real orthogonal blocks and the signs of both circle actions.
The longitudinal and paired trial states were checked by exact
Gaussian energies below, at and above the soft point. At $gr=u$,
an unpaired trial carrying all its charge in the soft plane has
transverse energy $15u/4<5u$, but its colour angular index is nonzero.
This is a negative control on a fixed axial slice, not a competing
singlet of the full Hamiltonian.

All 33 focused tests and both existing origin-splitting tests
passed. A missing rotational cost, a tie, and disagreement between
charge signs fail acceptance. Charges three through six replayed
byte-for-byte. The [charge-two receipt](../../research/h8-charge-two-geometric-20261129/receipt.json)
uses the same pinned T8 input. No eigensolve or grid ran.

```powershell
python -B -m unittest discover -s scripts -p 'test_h8_geometric_charge_floor.py' -v
python -B scripts/check_h8_geometric_charge_floor.py --charge 2
```
