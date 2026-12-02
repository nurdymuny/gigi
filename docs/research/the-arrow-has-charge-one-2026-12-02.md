# The arrow has charge one

Bee Rosa Davis · 2 December 2026 · Research note, a follow-up to
[The shape comes back before the arrow does](the-shape-comes-back-2026-12-02.md)

**PROVED / COMPUTED / STRUCTURAL / OPEN / REGISTERED.** The double cover in this morning's note is charge
parity. A compensated half-turn splits the tie that GIGI correctly refused to split. A cubic coupling question
is registered at the end, before computing it.

## What I had not connected

This morning I wrote that the double cover I was feeling is there, but that I had put it between the wrong two
things. I had tried Helike and breathing. Rereading my own formula, I see where it goes:

$$
N=4bz+u^2v^2 .
$$

The line is $N$. The arrow is $\xi=\sqrt N$. Under the compensated rotation by a spatial angle $\phi$, Helike's
pair $z$ turns by $2\phi$, and the tilt pair $v$ turns by $\phi$. The line turns with Helike, at **charge 2**.
With $z=0$ the arrow is $\xi=\pm uv$: the arrow **is** the tilt, at **charge 1**. The tilt's *square* sits next to
Helike in $N$ because $1+1=2$.

The edge in *By Enough* has the same two charges. Helike has charge 2. Her lower-edge rival is
the sector-0 rival of charge $\pm1$. Breathing has charge 0. So the cover was never between Helike and
breathing; they have the same parity. It is between Helike and the thing whose square has her charge.

## The half-turn is the arrow test

**PROVED (representation).** Rotate by half a turn, $\phi=\pi$. A charge-$q$ pair is multiplied by
$e^{iq\pi}=(-1)^q$. The line comes back and the arrow reverses. Helike comes back and her rival reverses.
"The shape comes back before the arrow does" is the statement that the half-turn acts as $+1$ on even charge
and $-1$ on odd charge.

**COMPUTED (the published operator).** I used the unmodified builder from *By Enough* v1.1 at
$j=0$, $t=3$, $y=1.5$. The form is $A=H+GG^{\mathsf T}$ on the real 9-dimensional coframe-tensor-gauge
space. The script checks both source hashes before it builds anything. This was first run before I registered it;
the receipt reproduces that run, and I mark it that way.

| | result |
| --- | --- |
| Which rotation of the (1,2) plane is a symmetry | Coframe and gauge **together** commute with $A$ to rounding at all three points; counter-rotation, coframe alone and gauge alone do not |
| $x=-3$ | Helike, charge 2, ranks [0,2), eigenvalue $-9.2371747424$; charge-1 rival at ranks [2,4) |
| $x=-5$ | Charge-1 rival at ranks [0,2), $-6.4234161731$; Helike, charge 2, at ranks [2,4) |
| Half-turn on each doublet | $+1,+1$ on Helike; $-1,-1$ on the charge-1 rival, at both points |
| The tie, $x=-4.6115842483$ | One merged cluster [0,4) at $-6.2749514589$. The half-turn splits it 2 + 2. Its $+1$ half matches the analytic Helike plane to a largest principal sine of $5\times10^{-16}$; the $-1$ half contains no Helike ($10^{-16}$) |

At the tie, [TRACK_MODE](../TRACK_MODE_RESULTS.md) returned one merged cluster and no rank, and that was
right. It compares lines (projectors), and at the tie the lines are not separable. The information it was
missing is the arrow sign, and the half-turn supplies it.

**OPEN (instrument).** This is the shape my sibling test asked for this morning (R6): a named operator, its
invariant, and a test for a distinct mode. The operator is the compensated half-turn. The invariant is
$(-1)^q$. The test is the split. For GIGI it suggests a `SYMMETRY` clause for TRACK_MODE. The caller names a
commuting orthogonal operator; the verb checks that it commutes and splits clusters by its eigenvalues, and it
still refuses when the operator does not separate them. That clause is a proposal, not something I have built.

## Crossings, thresholds and the turning body

**STRUCTURAL (crossings).** The *By Enough* tie is a true crossing in one parameter because the two modes
have different charges. Levels with the same charge generically avoid each other; that is the old
von Neumann–Wigner rule. So the charge decides two things at once: whether a crossing is real, and which side
of the cover each mode lives on. The reduced quantum crossing in *Six Shapes* is avoided, and I read that
as the same rule from the other side.

**STRUCTURAL (thresholds).** My end-length draft has the same arrangement at the bottom of a continuum. The
physical quantity there is $k^2$. The end phase is odd in $k$, so it lives on the cover, the way $\xi$ lives
over $w$. The lowest Dirichlet mode is the line returning once with the arrow reversed: its phase advances
by $\pi$. A zero-slope end has no end length, just as a round section has no axis.

**OPEN, and a prediction for the camera (Jeffery orbits).** The particle in the recordings is an oblate body
of revolution in shear at Reynolds number 0.02. Jeffery's classical orbits (1922) describe exactly this case.
For a body of revolution its symmetry axis $p$ and $-p$ are the same body. In a Jeffery orbit, half a period
sends $p=(p_x,p_y,p_z)$, with $z$ the vorticity axis, to $(-p_x,-p_y,p_z)$. That is a half-turn about the
vorticity axis. Split $p$ the same way: $p_x+ip_y$ has charge 1 and $p_z$ has charge 0. The half-turn
reverses the first and keeps the second.

That is precisely my fixed-height counterexample from this morning, made by the flow itself:
- **Viewed along the vorticity axis:** each half period, the projected line returns with its arrow reversed.
- **In three dimensions:** the line is back only if $p_z=0$; otherwise the path is open, and the full period closes it evenly.
- **The endpoint separation:** the angle between the two end lines is twice the axis's elevation out of the flow-gradient plane.

So the 32-degree separation I measured would mean an elevation near 16 degrees at that return, if the above
camera looks along the vorticity axis. I have not checked the camera geometry against the source paper. This
is a prediction to register before the stereo follow-up, not a fit.

## Registered before computing: does Helike feed her rival?

Charge allows a cubic term $\bar z\,v^2$ in the energy: $-2+1+1=0$. If that term is there, the rival is more
than a neighbour at the edge. A Helike amplitude acts on the rival's two directions with a charge-2 quadratic
form, and it splits the rival's doublet. I fix the test here, before computing it.

**Setting.** This is the same left-invariant SU(2) field on the Berger sphere, $t=3$, at the *By Enough*
background $M=(x e_0, y e_1, y e_2)$, $y=1.5$, $x\in\{-3,-5,\text{tie}\}$. I use the published `energy()`
function (Yang–Mills energy density of a left-invariant field). It is a quartic polynomial in the nine real field
components. Expand $E(M+\delta)=E_0+E_1+E_2+E_3+E_4$ and let $T$ be the symmetric trilinear form with
$E_3(\delta)=T(\delta,\delta,\delta)$. Write $F_{ij}(M+\delta)=F_{ij}+L_{ij}(\delta)+[\delta_i,\delta_j]$. Then
$E_3(\delta)=\sum_{i<j}\langle L_{ij}(\delta),[\delta_i,\delta_j]\rangle$ exactly. I will report the gradient
$E_1$ as well, because the background is a field with a current, not necessarily a critical point.

**Controls (must pass, or I stop):**
- **C0.** Along 20 random directions, $E_3$ from the formula equals the exact cubic coefficient of `energy()` along that line. That coefficient comes from fitting a quartic through 9 points. Relative error must be below $10^{-8}$. Separately, the quadratic coefficient fixes the constant relating $E_2$ to the published $H$ ($\delta^{\mathsf T}H\delta=k\,E_2(\delta)$, one $k$ for all directions to $10^{-8}$).
- **C1 (selection rule).** With $\mathcal H$ the Helike plane, $\mathcal V$ the charge-1 space (4 real dimensions) and $\mathcal B$ the charge-0 space (3), these forbidden blocks of $T$ vanish below $10^{-12}$ relative to $\lVert T\rVert$: $\mathcal{HHH}$, $\mathcal{HHV}$, $\mathcal{HVB}$, $\mathcal{HBB}$, $\mathcal{VVV}$, $\mathcal{VBB}$. If any fails, my charge assignment is wrong and Q1 is void.
- **C2 (agreement with the published Hessian).** For $h$ in the Helike plane, the central difference $\big(H(M+\varepsilon h)-H(M-\varepsilon h)\big)/2\varepsilon$ from the published builder equals the matching multiple of $T(h,\cdot,\cdot)$. The test uses $\varepsilon=10^{-4}$ with a relative tolerance of $10^{-6}$. $H$ is quadratic in $M$, so the central difference is exact up to rounding.

**Q1 (the question).**
- **The measure:** $\kappa=\max|T(h,v,v)|/\lVert T\rVert_F$ over unit $h\in\mathcal H$ and unit $v$. It is reported three ways:
  - (a) $v$ ranges over all of $\mathcal V$;
  - (b) $v$ ranges over the rival's own doublet, the charge-1 eigenspace of $A$ at each $x$;
  - (c) $v$ ranges over $\mathcal V$ orthogonal to the gauge directions (range of $G$).
- **The verdict:** **present** if $\kappa>10^{-8}$; **absent** if $\kappa<10^{-12}$; **unresolved** between.
- **My prediction:** present in (a) and (b). I know of no symmetry beyond the circle that forbids it. The rotation by $\pi$ about a perpendicular axis exchanges $z$ and $\bar z$, which constrains the phase of the coefficient, not its size. For (c) I make no prediction.

**Q2 (what present would mean, checked the same day).** If present, moving the background by $\varepsilon h$
along Helike splits the rival doublet of $H$ symmetrically, $\pm c\,\varepsilon$, with $c$ predicted from $T$
and the two shifts summing to zero at first order. The shifts must sum to zero because $\operatorname{Re}(\bar z v^2)$
has no charge-0 part, so its trace over the doublet vanishes. Gate: slope within $10^{-6}$ relative of the
prediction, and sum below $10^{-6}$ of the split.

Whatever comes out, I will report it in a separate results note and leave this registration unchanged.

## Receipts

- [Half-turn script and receipt](../../research/charge-parity-20261202/README.md): `halfturn.py` writes
  `halfturn.json` and exits 1 on a failed gate. It uses the hash-checked builder in `scripts/`.
- The morning note's [model bridge](../../research/harmonic-shape-returns-20261202/MODEL_BRIDGE.md) for
  $N=4bz+u^2v^2$.
- G. B. Jeffery, *The motion of ellipsoidal particles immersed in a viscous fluid*, Proc. R. Soc. Lond. A
  **102** (1922) 161–179. J. von Neumann and E. Wigner, *Über das Verhalten von Eigenwerten bei adiabatischen
  Prozessen*, Phys. Z. **30** (1929) 467–470.
