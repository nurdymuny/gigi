# H8 closed at the five registered couplings

This is a post-v1 result for the undressed, colour-singlet reduced
SU(2) model, t = 3, s = 1. At each of the five registered couplings
the ground state is simple and neutral, and the first excitation
is neutral. In the paper's zero-based notation,

\[
 E_{0,0}\text{ is the simple ground level},\qquad
 E_{1,0}<\inf_{m\ne0}E_{0,m}.
\]

## Charge one

The [odd axial parity proof](charge-three-geometric-floor-proof-2026-11-29.md)
is unchanged. At fixed independent rows 2 and 3, the combined
spatial and colour half-turn forces odd parity in the plane of those
rows. The shifted axial oscillator then costs at least
$5\sqrt 3/2$. The transverse form contributes at least
$\sqrt{(9+m^2)/3}$. At $m=\pm1$ this yields
$E_{0,\pm1}\ge 5\sqrt3/2+\sqrt{10/3}$.
The [charge-one receipt](../../research/h8-charge-one-geometric-20261129/receipt.json)
encloses this lower-bound expression in `[6.1558688772, 6.1558688773]`.
Its smallest margin over a neutral ceiling is `1.0336588772`.
Without the odd axial cost the previous estimate fails the comparison.

## Assembly of the ordering

Theorem A of [Six Shapes, section 2](../papers/six-shapes/sections/s2-setup.tex)
gives compact resolvent here. On the original connected flat
configuration space the smooth nonnegative potential has a
positivity-improving Schrödinger semigroup by the Feynman--Kac
formula, so the lowest eigenvalue is simple with a strictly
positive normalized eigenfunction. Each commuting colour or
spatial rotation sends that eigenfunction to another one of the
same norm and sign, hence fixes it. The ground state is therefore
a singlet of charge zero. This is the analytic ground-state
argument of [section 10, item 2](../papers/six-shapes/sections/s10-open.tex),
not an eigenvalue test in the verifier.

The six replayed form lower bounds cover both signs for magnitudes
one through six. For all $|m|\ge7$, the published
[T7 bound](../papers/six-shapes/sections/s9-fences.tex) is uniform
from below by $F_7=274/(30\sqrt3)$. Indeed, the quadratic branch
is increasing up to $15$, the linear branch is increasing from
$15$, and they coincide at $15$. The outward lower endpoint
for $F_7$ is `5.2731324585`, so the infinite tail is covered
without truncating the charge decomposition.

The minimum of the replayed lower endpoints (including the tail)
is `5.2041649986`, from the charge-five bound. This is the weakest
of these **bounds**, not a claim about which charged eigenvalue is
lowest. For each coupling the original T8 receipt proves
$E_{1,0}<\mu^*(g)$; the exact assembly checks
$\mu^*(g)<5.2041649986\le\inf_{m\ne0}E_{0,m}$:

| g^2 | Neutral upper ceiling | Certified lower separation from every nonzero charge |
| ---: | ---: | ---: |
| 0.002 | 5.12221 | 0.0819549986 |
| 0.004 | 5.12196 | 0.0822049986 |
| 0.03 | 5.11796 | 0.0862049986 |
| 0.05 | 5.11395 | 0.0902149986 |
| 0.07 | 5.11399 | 0.0901749986 |

With the simple neutral ground state, this strict inequality
puts the first excitation in charge zero. It does not determine
its multiplicity within the neutral sector or identify its
eigenfunction with a particular well. It also says nothing here
between the registered couplings, about the sourced switch, or
about the physical dressed theory (H2 and H2b).

## Replay

The [frozen spec](charge-one-h8-closure-spec-2026-11-29.md) separates
the charge-one test from the final coverage gate. The
[closure receipt](../../research/h8-registered-closure-20261129/receipt.json)
records the hashes of all six exact-replay outputs and their
common pinned T8 source. Its tail check is a comparison using a
written theorem, not a computation on finitely many high charges.

The old axial baseline refused the first T8 comparison. The
final run passed 40 focused tests and both existing origin-splitting
controls. An edited sign list, missing or duplicate coupling,
altered margin, missing receipt and tied tail all fail. A missing
receipt also replaces a previous successful closure output with
a refusal. No grid or spectral solve ran.

```powershell
python -B -m unittest discover -s scripts -p 'test_h8_geometric_charge_floor.py' -v
python -B scripts/check_h8_geometric_charge_floor.py --charge 1
python -B scripts/check_h8_geometric_charge_floor.py --h8
```
