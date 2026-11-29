# Step 4: the odd axial cost at charge three

The fourth-charge estimate separated the part of the field that turns
from the axial row. At odd charge, that axial row cannot sit in its
even ground state: a half-turn of the transverse rows, read in a
rotated colour frame, reverses the in-plane part of the axial row.
That costs one axial oscillator quantum.

## From the half-turn to the form bound

Work in the same colour-singlet form core and charge convention as
[Six Shapes](../papers/six-shapes/sections/s2-setup.tex). Write
$a=\sqrt t$, $x=X_1$, $b=X_2$, $c=X_3$, and $n=b\times c$.
When $n\ne0$, define the proper colour half-turn

\[
 Q=2\,nn^{\mathsf T}/|n|^2-I .
\]

It fixes $n$ and reverses $b$ and $c$. The spatial half-turn
$R_\pi$ sends $(x,b,c)$ to $(x,-b,-c)$. Applying $Q$ to each
colour vector sends this to $(Qx,b,c)$. Colour invariance and
the charge condition together give

\[
 \psi(Qx,b,c)=\psi(x,-b,-c)=(-1)^m\psi(x,b,c).
\]

Fix such a pair $(b,c)$. The axial derivative of the superpotential
is $G_A=a x-g n$, so the axial form in $x$ is exactly the
three-dimensional oscillator of frequency $a$, centred at $h=g n/a$.
Because $Qh=h$, translation to $y=x-h$ does not change the half-turn:
it reverses the two in-plane coordinates and fixes the normal
coordinate. The product Hermite functions have energies
$a(k_1+k_2+k_3+3/2)$ and half-turn sign $(-1)^{k_1+k_2}$,
by the [one-dimensional oscillator energy and parity law](https://ocw.mit.edu/courses/8-04-quantum-physics-i-spring-2013/808334d09369e3a726f6f20d82315c20_MIT8_04S13_Lec08.pdf)
in each coordinate. Odd $m$ requires $k_1+k_2$ odd, hence at least
one. So the axial form on every such slice is bounded below by
$(5a/2)$ times the squared norm on that slice.

The set $|b\times c|^2=0$ is a nonzero polynomial's zero set in
$\mathbb R^6$, hence null. Fubini gives $K_A+P_A\ge5a/2$ for normalized
core states. There is no condition at the exceptional set, since
the original smooth core and Lebesgue measure are retained. We
translate and choose the oscillator axes only at fixed $(b,c)$.
No derivative in $(b,c)$ is taken in that moving frame.

Keep $K_B+P_B$ in the original coordinates. The
[axial/transverse proof](charge-four-geometric-floor-proof-2026-11-29.md)
still gives $K_B+P_B\ge\sqrt{(9+m^2)/t}$ for the same state;
the two bounds use disjoint kinetic and potential terms. After
taking the infimum on the charge form core,

\[
 E_{0,m}\ge\frac{5}{2}\sqrt t+\sqrt{\frac{9+m^2}{t}}
 \qquad(m\text{ odd}).
\]

The first term is a form inequality, not a claim that the full
state separates. It holds with the coupling-dependent centre at
each fixed pair, not only at the origin. The charge and colour
actions, potential and Hilbert space have not changed.

## Registered charge-three comparison

At $t=3$, $m=\pm3$, the bound is $\sqrt{75/4}+\sqrt6$.
The old split, without odd parity, instead gives
$3\sqrt3/2+\sqrt6$. The comparison is frozen by the
[spec](charge-three-geometric-floor-spec-2026-11-29.md).
No other charge is reclassified here.

The checker encloses the analytic floor, not the eigenvalue, in
`[6.7796167617, 6.7796167618]`. The square root enclosures use
integer arithmetic and guard digits. Each difference below uses
the lower endpoint and the exact, unchanged T8 ceiling:

| g^2 | Neutral upper ceiling | Lower margin, both charge signs |
| ---: | ---: | ---: |
| 0.002 | 5.12221 | 1.6574067617 |
| 0.004 | 5.12196 | 1.6576567617 |
| 0.03 | 5.11796 | 1.6616567617 |
| 0.05 | 5.11395 | 1.6656667617 |
| 0.07 | 5.11399 | 1.6656267617 |

Both signs of charge three are excluded at these controls. With the
existing higher-charge results, only charges one and two still need
registered comparisons. H8 is not marked closed.

## Gate evidence

The executable ordinary axial cost refused the first T8 comparison
before enabling the odd upgrade. The final tests check the proper
half-turn, its distinction from full inversion, an even singlet and
an odd non-singlet, and the raised axial cost by exact Gaussian
moments. They also reject missing odd cost, a tie, unequal sign
computations, and a modified transverse contribution. The latter
fails the exact-result contract, not the weaker ceiling comparison.
All 28 focused tests and both existing origin-splitting checks
passed. The charge-four through charge-six receipts replayed
byte-for-byte. The [charge-three receipt](../../research/h8-charge-three-geometric-20261129/receipt.json)
has the same T8 source digest. No eigensolve or grid was run.

```powershell
python -B -m unittest discover -s scripts -p 'test_h8_geometric_charge_floor.py' -v
python -B scripts/check_h8_geometric_charge_floor.py --charge 3
```
