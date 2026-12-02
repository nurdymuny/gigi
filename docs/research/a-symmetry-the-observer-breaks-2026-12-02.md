# A symmetry the observer breaks

Bee Rosa Davis · 2 December 2026 · Research note with a proof and a GIGI fixture

**PROVED / COMPUTED / STRUCTURAL.** The mathematics underneath
[The shape comes back before the arrow does](the-shape-comes-back-2026-12-02.md),
[The arrow has charge one](the-arrow-has-charge-one-2026-12-02.md) and
[The mop does not come back the same way](the-mop-does-not-come-back-the-same-way-2026-12-02.md), stated once.

## Where it came from

I was following a turning particle in a camera recording and saw the returns of its projected shape alternate: long,
short, long, short. The flow it lives in has a half-turn symmetry, and a half-turn symmetry should make every
half-period alike. Within the Jeffery model, a camera leaning by under two degrees was enough to make the record
alternate, and nothing else about the record changed. (A second camera later showed that the motion or that camera
breaks the symmetry too; see below.)

I want the general statement, because the same thing keeps happening: in the small room, on the mop, in the camera.
**A symmetry of the motion shows in the record exactly when the observer respects it. When it does not, the record
measures how the observer fails it, to first order and with a sign.**

## The setting

- **The motion.** A flow $\dot x=F(x)$ and an involution $g$ ($g^2=1$) with $F(gx)=g\,F(x)$. A periodic orbit
  $\gamma$ of period $T$ carries the symmetry *in time*: $\gamma(t+T/2)=g\,\gamma(t)$. Half a period later the state
  is the mirror of where it was.
- **The observers.** A smooth family $h_\tau$ of observation maps, with $h_0$ the "aligned" one.
- **What is recorded.** Not $h_\tau$ itself but an invariant reading of it, $Q\circ h_\tau$. Here $Q$ forgets what
  the observation cannot carry; for a camera it is the line, $q\mapsto qq^{\mathsf T}$, not the arrow.
- **The key relation.** Conjugating the observer by the symmetry reverses its parameter:
  $$Q\circ h_\tau\circ g=Q\circ h_{-\tau}.\tag{$\ast$}$$
- **Events.** A fixed-phase rule: the times $E_\tau$ at which the recorded reading crosses a fixed reference value,
  transversally, with exactly two crossings per period.

## The theorem

**Theorem.** Under these assumptions:

1. **The shift law:** $E_{-\tau}=E_\tau+T/2$.
2. **An aligned observer sees equal halves.** At $\tau=0$ every interval between consecutive events is exactly
   $T/2$.
3. **The alternation is odd and linear.** Let $\Delta(\tau)=2\,(e_1(\tau)-e_0(\tau)-T/2)$ for the event pair that
   continues smoothly from $\tau=0$. Then $\Delta(-\tau)=-\Delta(\tau)$, so
   $\Delta(\tau)=c\,\tau+O(\tau^3)$. The sign of the alternation tells which way the observer leans; its size is
   proportional to the lean.

**Proof.**
1. By the time symmetry and $(\ast)$,
   $Q\,h_\tau(\gamma(t+T/2))=Q\,h_\tau(g\,\gamma(t))=Q\,h_{-\tau}(\gamma(t))$. The $\tau$ observer's record at
   $t+T/2$ is the $-\tau$ observer's record at $t$. A fixed-phase rule reads both records the same way, so the
   events of $-\tau$ are the events of $\tau$ shifted by $T/2$.
2. At $\tau=0$, part 1 says $E_0=E_0+T/2$. With exactly two events per period, the two must be half a period apart.
3. By transversality and the implicit function theorem, the events move smoothly with $\tau$. By part 1 the
   continued events satisfy $e_0(-\tau)=e_1(\tau)-T/2$ and $e_1(-\tau)=e_0(\tau)+T/2$. Hence
   $\Delta(-\tau)=2\,(e_0(\tau)-e_1(\tau)+T/2)=-\Delta(\tau)$. A smooth odd function has only odd powers. $\square$

**A caution I learned by checking.** The theorem needs events at a **fixed phase**. If returns are instead counted
as "half a turn after the previous return", the sequence depends on where counting starts. Then the oddness holds
only at leading order: on a test orbit $\Delta(\tau)$ and $-\Delta(-\tau)$ differed by about 1% at a 1° tilt, against
$10^{-13}$ with fixed-phase events.

## Why a tilted camera satisfies $(\ast)$

**PROVED.** In simple shear, the axis $n$ of a body of revolution follows a Jeffery orbit, and every Jeffery orbit
satisfies $n(t+T/2)=R_z(\pi)\,n(t)$, where $z$ is the vorticity axis. A camera tilted by $\tau$ about a horizontal
axis at azimuth $\psi$ sees $q=\Pi\,R_{\tau,\psi}\,n$, the first two components of the rotated axis. Conjugation by
the half-turn reverses a horizontal rotation axis:
$R_z(\pi)\,R_{\tau,\psi}\,R_z(\pi)^{-1}=R_{\tau,\psi+\pi}=R_{-\tau,\psi}$. And on the image plane $R_z(\pi)$ is
$-1$, which is invisible to the line $qq^{\mathsf T}$. Together these give $(\ast)$. So:
- an upright camera sees every half-turn alike;
- a leaning camera sees them alternate, linearly in the lean;
- leaning the other way swaps which halves are long.

## The same theorem elsewhere in the programme

- **The small room.** The compensated half-turn of the field is $g$; the operator commutes with it; the record is
  a spectrum. The observer that respects $g$ is a mode basis that does: Helike in the $+1$ part, her charge-1 rival
  in the $-1$ part. TRACK_MODE compares projectors (lines) and could not split the tie. The half-turn can.
- **The mop.** A figure-eight stroke is a loop that carries its own reversal, and its two lobes cancel. A circle
  does not, and the twist accumulates.
- **The resonators.** The pump's half-turn and the exchange of the two resonators combine into the half-turn of the
  common channel. Respecting it pairs every route out of A with an equally cheap mirror.

The common shape: the motion keeps a half-turn; what I read either respects it or fails it; and the record's
departure from the symmetry measures the observer, not the thing observed.

## The fixture

`tests/observer_symmetry.rs` pins the theorem in GIGI, on a synthetic Jeffery orbit (aspect 0.56) with no
laboratory data:

| Test | What it checks |
| --- | --- |
| `upright_camera_sees_equal_half_periods` | every fixed-phase interval equals $T/2$ to $10^{-9}$ |
| `opposite_tilt_is_the_same_observer_half_a_period_later` | $E_{-\tau}=E_\tau+T/2$ to $10^{-9}$ at 0.5°, 2° and 5° |
| `alternation_is_odd_and_linear_in_the_tilt` | $\Delta(\tau)+\Delta(-\tau)<10^{-9}$; $\Delta/\tau$ drifts by under 0.1% between 0.25° and 2°, and the drift grows with $\tau$ |
| `compare_paths_sees_the_halves_agree_upright_and_differ_tilted` | through the engine, COMPARE_PATHS finds the two recorded half-periods of the moment trace $(P_{11},P_{22},P_{12})$ to be the same route for the upright camera ($<10^{-9}$) and different routes at a 5° tilt. The second half at $+5°$ is the same route as the first half at $-5°$ |

A deliberately broken observer that ignores its tilt fails the two tilt-dependent tests and passes the two that
an upright camera satisfies, as it should.

**COMPUTED, on the test orbit (θ₀ = 45°).** Every upright interval was 32.04034247 (T/2). The alternation slope was
−0.012686 frames per degree at 0.25° and −0.012676 at 4° (the cubic correction), and the two signs summed to
$10^{-13}$. The slope depends on the event phase and the orbit; the oddness and linearity do not.

## What it gives an experimenter

**Alternation in the record means the symmetry fails somewhere: in the observer or in the motion.** The theorem
assumes symmetric motion. Under that assumption, equal half-periods mean an aligned observer, and alternation means a
tilt, with its sign giving the side and its size the amount once the slope $c$ is known from the fitted orbit. The
record alone cannot check the assumption. In the camera recording that prompted this note, a second, independent view
*also* alternated, which an above-only tilt does not predict. So there the cause is not yet assigned.

The test that separates the two needs no calibration grid. **Re-seat one camera deliberately and record again.** An
observer asymmetry changes that camera's alternation linearly and with sign, and leaves the other camera's alone. A
motion asymmetry changes neither.
