# Step 4: a geometric lower bound for charge six

The pointwise barrier in [Six Shapes, section 9](../papers/six-shapes/sections/s9-fences.tex)
is already sharp. I do not change it. I change how it enters the kinetic
energy estimate. Motion around the charge circle, after subtracting its
colour motion, is tangent to a level set of the superpotential. The
gradient points across that level set. A charged state has to pay for
both directions. Taking two separate lower bounds and then their
maximum does not charge for both.

## Form proof

Use the same Hamiltonian, charge convention, singlet subspace and form
core as the published theorem. Set $G=\nabla W$, $Z=\mathbf X-\Gamma_{Y_*}$,
where $Y_*=-g\sqrt t X_1$, and $\sigma=\Delta W/2$.
The completed square gives $|Z|^2\le t|G|^2$.
Circle and colour invariance give $G\cdot Z=0$.
On a normalized smooth compactly supported charge-$m$ singlet $\psi$,
colour invariance and charge give $Z\cdot\nabla\psi=i\varepsilon m\psi$,
where $\varepsilon=\pm1$ accounts for orientation.

In the real inner product $\langle a,b\rangle_{\mathbb R}
=\operatorname{Re}\int\overline a\cdot b$, consider
$A=\psi G$ and $B=i\psi Z$. The two are orthogonal. Writing
$P=\tfrac12\int|G|^2|\psi|^2$ and $K=\tfrac12\|\nabla\psi\|^2$, we have

\[
 \begin{aligned}
 \langle A,\nabla\psi\rangle_{\mathbb R}
   &=\tfrac12\int G\cdot\nabla|\psi|^2=-\sigma,\qquad &\|A\|^2&=2P,\\
 \langle B,\nabla\psi\rangle_{\mathbb R}
   &=\varepsilon m, &\|B\|^2&\le 2tP .
 \end{aligned}
\]

Integration by parts is on the unreduced Euclidean space and has no
boundary term. Since $\sigma>0$, $A$ cannot vanish; for $m\ne0$ neither
can $B$. Subtract the two orthogonal projections from $\nabla\psi$ and
use nonnegativity of the squared residual (Bessel's inequality):

\[
 2K\ \ge\ \frac{\sigma^2}{2P}+\frac{m^2}{\|B\|^2}
 \ \ge\ \frac{\sigma^2+m^2/t}{2P}.
\]

For $m=0$, omit the second projection. In either case, $E=K+P$ obeys

\[
 E\ge P+\frac{\sigma^2+m^2/t}{4P}
   \ge\sqrt{\sigma^2+m^2/t}.
\]

The final inequality is the arithmetic-geometric mean inequality.
Taking the infimum on the charge-$m$ form core proves the lower bound
for $E_{0,m}$. There is no division by $|Z(q)|$ or $|G(q)|$ at any
point: only the two global norms enter. Nothing is excised at a singular
colour orbit, a well, or a determinant boundary. The proof does not use
a harmonic approximation.

## Applying the bound

For the fixed Step 4 model, $t=3$ and $\sigma=5\sqrt3/2$. At $m=\pm6$ the
lower bound is $\sqrt{123}/2$. The [checker](../../scripts/check_h8_geometric_charge_floor.py)
compares a lower rational enclosure of this number with the original
five T8 ceilings. This is a bound on the full reduced charge-six form,
not an estimated eigenvalue, and does not reclassify charges 1 through 5
in this run.

The [frozen spec](charge-six-geometric-floor-spec-2026-11-29.md) separates
the exact identities, the independent zero-coupling controls and the
five release comparisons. The two reference vectors are square-integrable
on the form core; the oscillator checks verify their normalization but
are not the proof of the bound.

| g^2 | Neutral ceiling | Certified lower margin for both charges |
| ---: | ---: | ---: |
| 0.002 | 5.12221 | 0.4230582532 |
| 0.004 | 5.12196 | 0.4233082532 |
| 0.03 | 5.11796 | 0.4273082532 |
| 0.05 | 5.11395 | 0.4313182532 |
| 0.07 | 5.11399 | 0.4312782532 |

The checker floors and ceils the radical on a decimal lattice using
integer square root and rational arithmetic, enclosing it in
`[5.5452682532, 5.5452682533]`. Acceptance requires the lower endpoint
to be strictly greater than each unchanged ceiling. The
[receipt](../../research/h8-charge-six-geometric-20261129/receipt.json)
pins the original T8 data by their LF-normalized SHA-256.

## Replay and refusal controls

```powershell
python -B -m unittest discover -s scripts -p 'test_h8_geometric_charge_floor.py' -v
python -B scripts/check_h8_geometric_charge_floor.py --charge 6 --output research/h8-charge-six-geometric-20261129/receipt.json
```

The five-comparison test rejected the executable T7 baseline at
`g^2=0.002` before the joint projection was enabled. The final tests
also reject either missing projection, a tie, changed comparison data,
and an edited source receipt even if all five numbers still match. A bad
rerun replaces a previous successful output with a refusal. The focused
origin tests `test_su2_mechanism_and_closed_form` and
`test_su2_second_order_quasimode_solves_exactly` were replayed separately.
The vacuum check is perturbative, not a claim about a finite-coupling
eigenvalue. There was no Ritz run and no grid.
