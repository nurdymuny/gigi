# The mop does not come back the same way

Bee Rosa Davis · 2 December 2026 · Research note

**FELT / PROVED / COMPUTED / STRUCTURAL / OPEN.** A kitchen-floor version of
[The shape comes back before the arrow does](the-shape-comes-back-2026-12-02.md) and
[The arrow has charge one](the-arrow-has-charge-one-2026-12-02.md).

## What I felt with the mop

I was mopping and noticed that the force does not go straight from me to the floor. It goes from my shoulder to
my elbow, my wrist, my hands, down the handle, through the swivel, and into the head. Each piece points a little
differently from the one before. And none of them holds still: while I push, every one of those directions is
turning. I could not keep the push even across the stroke. Something kept twisting out from under me, and I had
to keep correcting with my wrist.

It felt like the same thing I have been writing about all day. Every little piece of the motion makes sense where
it is. The whole stroke does not add up to nothing.

## What the geometry says

**PROVED (the chain).** A chain of joints carries a force by passing it from one frame to the next. Each joint
rotates the frame. The force that reaches the head is my force carried through the product of those rotations.
Read link by link, each rotation is ordinary and local; I can always choose a frame for one piece. The question
is what the product does when the stroke comes back to where it started.

**PROVED (the handle's roll).** Take the handle alone. Its direction $n$ moves on the sphere of directions. Suppose
I never spin the handle about its own axis, and I carry a mark on it along with the motion and nothing more. When
$n$ comes back to where it began, the mark does **not**. It has rolled about the handle by an angle equal to the
**solid angle** that $n$'s path enclosed on the sphere:
$$
\text{roll}=\oint\text{(no spin)}=\Omega_{\text{enclosed}}\pmod{2\pi}.
$$
This is Gauss–Bonnet for the unit sphere, the same law as Foucault's pendulum. The roll does not depend on how
fast I stroke or how I parametrize the stroke. It depends only on the area my handle's direction sweeps.

**COMPUTED.** I carried a mark around closed handle paths with exact small rotations (200,000 steps per loop) and
compared it with the enclosed solid angle.

| Stroke of the handle direction | Roll after the stroke | Solid angle |
| --- | --- | --- |
| circle, handle tilted 30° from vertical | 48.2309° | 48.2309° |
| same, twice around | 96.4617° | 96.4617° |
| circle, tilted 45° | 105.4416° | 105.4416° |
| circle, tilted **60°** | **180.0000°** | 180.0000° |
| same, twice around | **0.0000°** | 0 |
| figure eight, equal lobes in opposite senses | 0.0000° | 0 |
| one lobe of that eight alone | 6.1334° | 6.1334° |
| back and forth along one arc | 0.0000° | 0 |

Every case agrees to better than $2\times10^{-9}$ rad.

So the twisting I felt is not sloppiness. Holding the push even relative to the head means my wrist has to put
back, every stroke, the roll the geometry took away. That correction is the effort I was feeling.

**Two cases are worth stopping on.**
- **The 60-degree circle comes back rolled exactly half a turn.** The handle returns; the mark is reversed.
  Twice around and it is restored. That is my line and my arrow from this morning, done with a mop. A flat
  mop head looks the same after a half-turn, so it cannot tell. A head with a marked front can.
- **The figure eight undoes itself.** The two lobes enclose equal solid angles with opposite signs, so their
  rolls cancel. A back-and-forth stroke encloses nothing at all. **FELT, not tested:** this may be part of why
  the figure-eight stroke is the one people teach. You get coverage without paying a twist each pass.

## Locally harmonic, globally holomorphic, and three ways of not coming back

This morning I wrote that I can read every little piece correctly and still not know what space makes the whole
thing fit. The mop shows me that there is more than one way for the whole not to fit.

1. **A hole (monodromy).** The square root $\xi=\sqrt w$ and the harmonic conjugate of $\log|w|$ are fine in
   every small patch. Around the round point they come back with a sign, or short by $2\pi$. The answer depends
   only on how many times I went around, not on the size of the loop. That is a flat world with a puncture.
2. **Curvature (holonomy).** The handle's roll is fine in every small patch too: each tiny step has a perfectly
   good "no spin" rule. But the tiny rotations do not cancel; they add up to the area I enclosed. There is no
   hole to point at. The obstruction is spread over the whole surface as curvature, and a bigger stroke costs
   more twist.
3. **The group itself (the double cover).** Hold a plate flat on your palm and turn it one full turn: your arm
   ends up twisted. Turn it once more, the same way, and the twist undoes. Rotations in three dimensions have this
   built in; it is the cover in [*Three Ways Across a Turn*](https://www.davisgeometric.com/research/papers/three-ways).
   It is the same parity as the arrow: odd comes back reversed, even comes back whole.

The 60-degree mop circle is where the second kind lands exactly on the third: a curvature roll of exactly half
a turn. The local readings, harmonic in the morning's sense and "no spin" here, are always available. What is
not always available is one global frame that agrees with all of them at once. **Holomorphic on the right
space** means finding the space where that global agreement exists: the two sheets for the square root, the
cover for the turn, and, for the mop, the bundle of frames over the sphere of handle directions.

**STRUCTURAL.** Small swimmers and falling cats use exactly this. A closed loop of body shapes that encloses area
gives a net displacement or turn, even though every small piece of the motion "goes nowhere" by itself. The mop
is the same mechanism, read from the other side: I do not want the net turn, so I have to pay to cancel it.

## What I would test

**OPEN, not registered.** Tape a phone to the mop handle and record its gyroscope. For circular strokes with a
relaxed wrist, the roll drift per stroke should equal the solid angle swept by the handle direction:
- about 48° per circle at a 30° tilt;
- half a turn at 60°;
- near zero for figure eights and straight back-and-forth strokes.

A drift that tracked speed rather than area would count against this reading. Before doing it, I would register
the strokes, the tilt estimate and the tolerance.

## Receipts and sources

- [`research/mop-holonomy-20261202/transport.py`](../../research/mop-holonomy-20261202/transport.py) writes
  `transport.json` and exits 1 if any case misses the solid angle by more than $10^{-6}$ rad.
- M. V. Berry, *Quantal phase factors accompanying adiabatic changes*, Proc. R. Soc. Lond. A **392** (1984) 45–57.
- A. Shapere and F. Wilczek, *Geometry of self-propulsion at low Reynolds number*, J. Fluid Mech. **198** (1989)
  557–585.
- The plate trick and the double cover of the rotation group: any treatment of $SU(2)\to SO(3)$; my own is
  *Three Ways Across a Turn*.
