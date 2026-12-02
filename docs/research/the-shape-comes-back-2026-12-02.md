# The shape comes back before the arrow does

Bee Rosa Davis · 2 December 2026 · Research note

**FELT / PROVED / COMPUTED / OPEN.** A double cover in the projected geometry of
*Six Shapes*, a measured instance in a turning particle, and a two-camera test
that does not yet settle the return in three dimensions.

## The nibbling feeling

I went back to the beginning of *The Geometry of Sameness*. I had written about
two ways of finding sameness. One uses translators: I know how to get from my
description to yours. The other asks the geometry what we actually have in
common. I kept coming back to something I had tried to say before I could name
it cleanly: locally harmonic, globally holomorphic. I don't mean that every
thing that moves is holomorphic. I mean that I can read the little pieces
correctly and still not know what space makes the whole thing fit.

Then I had this nibbling feeling about Helike. Maybe the breathing competitor
was her gauge copy. Maybe the copy had a copy, or a sibling had a sibling. I
want to leave that first thought on the page because it is how I got here.
But it is not what the mathematics says. In the small room, changing the
internal color frame is a change of description. Helike and breathing are
distinct physical normal directions after removing that freedom. Helike's
two real directions rotate together through twice the compensated spatial
angle; breathing stays put under that rotation. Charge here names a turning
rule, not electric charge. The double cover I was feeling is there. I had put
it between the wrong two things.

The thing to follow is an arrow on a line. The line is the thing the shape
gives me. Choosing which end gets the arrowhead is more information. I can
pick that end in a small enough patch. I wanted to know what happens if I keep
my choice continuous and come all the way back.

One more thing was bothering me: **the observer is part of the equation.**
Am I following the thing, or am I following how it appears from where I
stand? A camera picks a plane. My procedure picks a feature of what lands
in that plane. Those choices can affect the numbers before I've done any
calculation on them. I want to write the observation into the problem,
not treat the camera as an invisible witness.

## What the mathematics says

### The line and the arrow

**PROVED (measurement geometry).** Take a planar symmetric second-moment
matrix with entries $a,b;b,c$ and positive trace. Encode what distinguishes
one direction from another by

$$
w=\frac{a-c+2ib}{a+c}.
$$

$w$ ("double-u") is one complex number. Its size is the eigenvalue gap divided
by the trace: zero means the section has no preferred axis **by this
measurement**. For the major axis, twice the axis angle is the argument of
$w$, modulo one full turn. Rotate the matrix back from its principal frame:
the two traceless entries become the gap times the cosine and sine of twice
the angle. The minor axis is a quarter turn from the major axis; using it
instead does not change the winding.

Away from zero, a choice of square root $\xi$ ("xi"), with $\xi^2=w$, holds
the arrow angle. Its magnitude is part of that complex function; the normalized
unit arrow is not what I claim is holomorphic. Around a loop of winding $m$,
the root comes back multiplied by $(-1)^m$. A single turn around zero returns
the line and reverses the arrow. Two turns restore it. The initial sign is
arbitrary; the final sign *relative to the initial sign* is not.

### Harmonic in the patches, holomorphic on which space?

**PROVED (one complex variable).** On a small disk not containing zero there
is a holomorphic square root, and its real and imaginary components are
harmonic. Their slopes are coupled by the Cauchy–Riemann equations; they are
not just two smooth fits. Carry the pair around zero once and both components
change sign. They cannot be the real and imaginary parts of one single-valued
square root on the punctured disk. On the space of pairs $(w,\xi)$ satisfying
$\xi^2=w$, both sheets are kept and $\xi$ is globally holomorphic. The forward
squaring law is already single-valued. It is carrying its inverse that needs
the sheets.

This tells me what to test when the obstruction is not a sign. Start with
a specified harmonic reading $U$ in a specified complex coordinate $x+iy$.
The local slopes of its conjugate are the differential $-U_y\,dx+U_x\,dy$.
Harmonicity makes the form closed. A global real conjugate exists exactly
when its integral around every closed loop in the connected planar domain
is zero: then integrating from a reference point does not depend on the
route. For $U=\log|w|$ on a punctured disk, the integral around the hole is
$2\pi$ once counterclockwise. The local conjugate angle does not come back
as a real number. Exponentiating half the complex logarithm turns that
additive period into the square root's sign change. Not every obstruction
amounts to two sheets.

I don't want to confuse these harmonics with the harmonic approximation of
a normal mode. The latter describes the quadratic approximation to motion
near equilibrium. The former is a Laplace equation in the chosen complex
coordinate. Neither says a real-time trajectory, a gauge field on a
three-sphere, or a projected movie is holomorphic in time.

### Where the round point goes in *Six Shapes*

**PROVED (affine homogeneous normal slice).** Use the winding-one vacuum and
the normal basis of [*The Six Shapes of the Small Room*, §5](https://doi.org/10.5281/zenodo.24658553).
In unnormalized amplitudes, let $u=1/\sqrt{t}$ ("one over square root of $t$"),
$z=x+iy$ be the Helike pair, $v=r+is$ the tilt pair, and $b,h$ the common
two-axis and first-axis scales. I use the paper's scaled coordinates $p=gq$,
in which the positive representative of the vacuum is
$\operatorname{diag}(u,1,1)$. The coefficient matrix and its Gram matrix are

$$
p=\begin{pmatrix}h&r&s\\ur&b+x&y\\us&y&b-x\end{pmatrix},
\qquad G=pp^{\mathsf T}.
$$

Internal color rotations multiply $p$ on the right by an orthogonal
matrix, so they cannot change $G$. Taking row inner products gives the
unnormalized anisotropy in the second and third directions:

$$
N=(G_{22}-G_{33})+2iG_{23}=4bz+u^2v^2 .
$$

The real difference is $4bx+u^2(r^2-s^2)$; the off-diagonal is
$2by+u^2rs$. This is exact on the affine slice, not a linearization of the
Gram measurement or an evolution equation. The positive trace divisor does
not change zeros or winding. This is a **projected Gram block**, not in
general a central slice through the full Gram ellipsoid when tilt couples
the third direction.

With no tilt, breathing changes the scale but does not move the round point
in the Helike plane. With fixed nonzero tilt that point moves to
$-u^2v^2/(4b)$ for $b>0$ near the vacuum. The *same* circle in Helike's
amplitudes can keep or lose its reversal depending on whether the point is
inside or outside. On the circle the lift is undefined at the round point.
Pure tilt, with Helike absent and nonzero tilt amplitude, winds $N$ twice in
one circuit, so the arrow comes back. Pure breathing alone gives no axis in
this block. At fixed real $b$, $N$ is holomorphic in the specified complex
amplitudes; I am not claiming the trace-normalized version is holomorphic
or that the field physically moves along one of these circles.

### Put the observer in the equation

**PROVED (for the stated measurement).** Write the observation as
$w_{\mathrm{cam}}(t)=\mathcal{M}_{\mathrm{cam}}[X(t)]$: the record is the
underlying state read through a particular map. Changing axes **within the
same view** is not the same as moving the camera to another plane. A passive
rotation of the image axes by $\alpha$ sends $w$ to $e^{-2i\alpha}w$. For a
continuously tracked frame that returns to itself, this shifts the winding
by an even integer, so the sign test survives. A fixed reflection changes
the sign of winding, not whether it is odd. Moving the camera to a different
plane changes the observable itself: a line that looks well defined from
here can project to a point from there.

And the size of the thing matters to the observer. Away from zero, a small
error $\delta w$ changes the axis angle to first order by
$\tfrac12\operatorname{Im}(\delta w/w)$. When $|w|$ is small, a small pixel-level
error can be a large error in angle. At zero I don't have a bad estimate of
an axis. This measurement gives me no axis to estimate. That is why I score the clearance
from the round point, the continuity of the frame, and the camera clock,
instead of only asking if the graph looks like a loop.

## I wanted to see the thing move

**COMPUTED (laboratory projection).** I used the
[recordings of Di Giusto, Bergougnoux and Guazzelli](https://doi.org/10.1017/jfm.2025.10421):
a rigid oblate particle turning in a viscous shear flow. I used all five
above-camera clips at particle Reynolds number $0.02$ from the
[pinned archive](https://huggingface.co/datasets/ddg93/LeRing_JFM_experiments/tree/95e8b244330ed81db4b37be5c242706c6f2ea080/ELL_r06/experiments/Rep_0p02).
It is not a fluid version of Yang–Mills. It is a physical example in which
I can measure a changing projection with the same two-component rule.

![Measured silhouette, lifted arrow, and shape loop](../../research/harmonic-shape-returns-20261202/shape-loop.png)

The coarse contact sheet almost hid the turn: every thirtieth frame landed
close to the same place on the next cycle. At the native spacing I saw the
shape turn. In the first example the first two returns are near frames
20.961, 50.657 and 79.734. The first measured polygon, closed by a chord of
length 0.002747 in normalized anisotropy, winds clockwise once. The trace
changes by 0.936% of its endpoint mean. The two-return polygon winds twice.
These are returns of the measured second-moment description, not claims
that the whole body, its position, or every image feature came back.
[Watch the measured frames and the path together.](../../research/harmonic-shape-returns-20261202/two-returns.gif)

I counted **74 passing returns out of 75 candidates**, from 2,424 frames.
Five frames failed silhouette extraction and were not bridged. The one
refused candidate missed the cutoff (0.040156 versus 0.04). These are repeated
turns in five clips, not 74 independent experiments. Every-other-frame
checks retained all 74; every-fourth-frame checks refused all 74 on the phase
step. For the accepted polygons every edge, including the closing chord,
cleared zero by more than the threshold-variation allowance plus the
required margin. A straight homotopy between two allowable vertex choices
stays in that error tube. The winding is stable under that model, not under
every possible optical error or arbitrary motion between frames.

In run 1 the relative eigenvalue gap stayed around 0.47 to 0.54; in run 4
it went from about 0.09 to 0.36. The particle is rigid; how elongated it
*looks* is changing. The signed curvature I plotted is the turning per
distance **in descriptor space**, not the curvature of the particle or a
gauge connection. In run 1 its median is about $-1.99$ at both four- and
eight-frame spacing and $+1.99$ at sixteen. Those sparse triples wrap
around the curve. The change of sign is a sampling failure, not a new force.
[Motion and curvature plate.](../../research/harmonic-shape-returns-20261202/motion-and-curvature.png)

## What the second camera did not let me say

**COMPUTED / OPEN (three dimensions).** The source experiment documents a
shared optical signal at acquisition start, perpendicular views and 7.5
frames per second. I asked a separate question of the deposited clips:
could I establish their frame correspondence before assigning a 3D answer?
I froze the gate before decoding the side-camera data. Four pairs have
different export frame counts and no verified frame map. The remaining
pair, containing the example above, has 345 frames in both views. The
squared flow-axis component can be estimated independently from each
camera's moments under the projection model. Matching by frame number
gives the strongest correlation overall (0.989) and in each third. In
the last third the lead over a one-frame shift is only 0.01213, below the
required 0.015. The timing gate did not pass. That is not proof of a clock fault.

![Two camera views, a diagnostic three-dimensional lift, and its residuals](../../research/harmonic-shape-returns-20261202/stereo/stereo-turn.png)

I put the first two returns in the diagnostic figure anyway, with the
residual identified and without a 3D verdict. For an oblate spheroid under
the orthographic approximation, the shape matrix seen by the camera is an
isotropic term minus a multiple of the outer product of the projected
symmetry normal with itself. That normal appears along the **minor** axis
of the silhouette. The views see different blocks of the same outer product
and share the flow-axis component. This lets me fit a continuously oriented
3D unit vector without treating a drawn arrowhead as a tracked marker.

The first diagnostic fit puts the endpoint lines 10.91 degrees apart and
exceeds the view-residual limit. In the second nominal fit, the endpoint
lines are about 32 degrees apart, yet the discrete sign-choice test allows
both an odd return and an open path. I have neither a 3D reversal nor
evidence sufficient to call the reversal *only* a projection effect.
[Camera timing plate.](../../research/harmonic-shape-returns-20261202/stereo/stereo-clock.png)

There is one exact thing I can say. If a line really returns in space, and
its projection never vanishes on the way, the projected parity agrees
with the spatial parity. Lift the spatial line to a continuous vector;
then project and normalize it along the path. The projected vector has
to inherit its endpoint sign. So an odd projection cannot come from a
closed even 3D line loop with a nonvanishing projection. It could be an
odd 3D return. It could be a path that simply did not close in 3D. The
distinction is **closure**, not whether I drew one of the arrows backwards.

An exact control makes that distinction concrete. Put the tip of the
unit normal on a circle at fixed height $h$ with $0<h<1$. After half a
turn its two horizontal components have changed sign, but its height has
not. From above I see the line return and its arrow reverse. In three
dimensions the second vector is neither the first nor its negative:
the spatial line is not back. This is a counterexample to inferring
3D closure from projection alone, not a fitted model of the recorded run.

## What I would carry forward

| Idea or prediction | Status and what would change my mind |
| --- | --- |
| **R1. Local harmonic readings can fit a global holomorphic object on the space that carries their continuation.** | PROVED for the scalar square-root example; the period test gives the separate criterion for a harmonic conjugate on a planar domain. STRUCTURAL as a method elsewhere. I have to name the observable, complex coordinate, transition rule, and obstruction before I transfer it. |
| **R2. The round set controls where this reversal can change.** | PROVED for the projected normal-slice measurement, with the displaced zero given above. I can test circles inside, outside and across the zero, and use a pure-tilt even control. A change without touching zero would count against my identification of the observable or the claimed path. |
| **R3. The observer can make the same motion look like different returns.** | PROVED as a possibility for projection, not an explanation already verified for these clips. Predict that an in-plane rotation or reflection cannot change parity for a resolved loop. Change the view plane and compare the loss of axis and the return test against a calibrated 3D line. That separates relabeling from losing information. |
| **R4. Some projected returns may be spatial paths that are still open.** | OPEN for these exports. With independent time alignment and camera calibration or the matched source axis trace, first score the 3D line return, then the continuous sign, keeping the 10/15-degree closure band. The nominal 32-degree separation is a reason to ask, not enough to choose. |
| **R5. Watching the route can separate events that look the same at the ends.** | COMPUTED for these projected moments; OPEN as an operational test on other measured transitions. Keep timestamps, shape, geometric route and sample spacing separate. In a switching experiment ask whether the routes agree after separating different travel speeds, rather than asking only whether the states on either side agree. |
| **R6. There may be another sibling, or a chain of siblings.** | FELT and parked. The proposed gauge-copy explanation for breathing is false in this reduced model. More descriptions in a gauge orbit do not give new physical rivals. A future sibling claim needs a named symmetry or operator, its invariant, and a test for a distinct mode. |

## Where this sits in the larger programme

I started with sameness and translators. In [*Reading the Curve*](https://www.davisgeometric.com/notebook/reading-the-curve)
I learned that more mesh data did not repair a reading that had the wrong
geometry. In [*The Floor Theorem*](https://www.davisgeometric.com/research/papers/floor-theorem)
I learned to look at the shape that carries an eigenvalue instead of just
reading the eigenvalue. *Six Shapes* made me distinguish that shape from
a real, differently charged competitor in a different operator and
background. None of those results is changed by the camera experiment.
[*Three Ways Across a Turn*](https://www.davisgeometric.com/research/papers/three-ways)
is another place where the choice of description matters. The quaternion
rotation cover there is not the same map as this projected axis cover.
My harmonic-conjugate and bounded holomorphic work in GIGI, and the
[measured-path comparison](https://www.davisgeometric.com/notebook/what-the-endpoints-missed),
give me two different instruments: one for whether local analytic readings
fit together, and one for whether two measured routes agree. Neither
substitutes for having the right measurement.

This is the square I would mark today: **a shape can return while the
orientation used to read it does not**. I have an exact instance in the
small room and a measured instance in a camera projection. The next square
is not to add a bigger word. It is to get the frame map and camera
calibration, or the authors' 3D axis trace tied to the same frames, and see
which kind of return actually happened. I would score that with the
observer named from the start.

### Receipts and sources

- [Methods, results, figures and executable replay](../../research/harmonic-shape-returns-20261202/PACKET.md).
- [2D audit and hash receipt](../../research/harmonic-shape-returns-20261202/verification.json);
  [stereo no-go and hash receipt](../../research/harmonic-shape-returns-20261202/stereo/verification.json).
- [The geometry of sameness and coordinate translators](coordinate-translations-and-sameness.md);
  [my first note on the twist](the-twist-a-note-2026-11-21.md).
- [Allen Hatcher, *Algebraic Topology*, §1.3](https://pi.math.cornell.edu/~hatcher/AT/ATch1.pdf),
  for lifting; [complex line integrals and conjugates, UC Berkeley](https://math.berkeley.edu/~avizeff/complex_analysis_S26/lecture_9.html),
  for the closed-form criterion. The winding theorem is established mathematics;
  the work here is identifying and testing this particular measurement.
