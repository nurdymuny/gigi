# Six Shapes: the action penalty outside the midpoint tube

Source: `5a6e6bdcde6d3c25a02f9a763d371a8b1009b6ef`. This note concerns the
reduced neutral SU(2) operator at $t=3$, in Cartesian $p=gq$ coordinates.
It does not change the operator, the paper, or the registered experiments.

## Gate

On the whole dividing surface $W=d/2$, a point outside the
$5\times10^{-14}$ midpoint chart must have
$D_{\rm o}+D_{\rm w}-d\ge6\times10^{-28}$. The chart uses the
orthogonal projection of the positive polar factor onto the five-dimensional
symmetric tangent plane at the exact midpoint. A point without a positive
orientation is outside the chart. The target is set before using the
arithmetic check: it beats even a loss of $\exp(2.1\times10^{12})$ for
each of two tails at $h=10^{-40}$.

Use a complete crossing, not a calculation restricted to
paths that end on the known branch. In particular, the test must exclude
the outgoing branch which moves away from the origin. The check must use
an outward enclosure of the midpoint, both cap inequalities, and a
positive transverse contraction margin. No matrix eigensolve or spectral grid.

## 1. Use the complete route

Write $u=1/\sqrt3$, $d=u/2$, and $V=|\nabla W|^2/2$, with $W=W_1$ in
[Section 6](../papers/six-shapes/sections/s6-path.tex). Put $\Sigma=\{W=d/2\}$.
If the sum of the two distances at a candidate $p$ on $\Sigma$ were less
than $d+\eta$, where $\eta=6\times10^{-28}$, concatenate two near-minimal
paths: winding orbit to $p$, then $p$ to the origin. Reparametrize with
speed $v=(|\nabla W|^2+\epsilon^2)^{1/2}$. Relative to the Agmon length,
the kinetic-plus-potential action increases by at most
$\epsilon$ times half the Euclidean length. Since the inequality is
strict, $\epsilon$ can be chosen so that the full path $P$ has defect
cost less than $\eta$. The exact identity is

$$
\dot P=-\nabla W(P)+a,\qquad
\tfrac12\int |a|^2\,dt
=\int (\tfrac12|\dot P|^2+V(P))\,dt+W(P_{\rm end})-W(P_{\rm start}).
$$

On **every subsegment**, any increase in $W$ costs at least twice the
increase. This follows by bounding the kinetic-plus-potential integral
below by the absolute change in $W$. We will use this to rule out a
turnaround on the wrong branch, not to assume it away.

## 2. Both branches contract in the five normal directions

Let $\Gamma$ be both outgoing diagonal branches and their colour
translates, joined across the winding orbit. Keep the inward branch to
$r=0.47$, the outward branch to $r=1$, where
$y=1\pm r$, $x=u\pm rz$. Each starts at
$z=\Omega=(\sqrt{11}-\sqrt3)/2$. The scalar equations are

$$
\dot r=rz(1\pm r),\qquad
\dot z=2\pm r-z/u-(1\pm r)z^2.
$$

The signs at $z=u,1$ keep $u\le z\le1$ on both arcs. Each reaches its
cap in finite time once $r>0$. On the inward branch the components of
the negative tangent are positive: they start positive and their
linearized evolution in $(x,y)$ has positive off-diagonal entries.
Positivity on the outward branch follows directly from the equations.
Write $A=|\dot x|$, $B=|\dot y|$. Then
$0\le A/B=(2\pm r-z/u)/((1\pm r)z)\le 1/u$.

At a diagonal representative the tangent space of $\Gamma$ consists of
the three colour directions and the path tangent. For each off-diagonal
pair $(ij,ji)$, the normal vector has proportional components
$(q_j,q_i)$ with positive entries, where $q=(x,y,y)$. The Hessian block
has diagonals $\omega_i,\omega_j\ge u$ and off-diagonal $q_k>0$.
The diagonal mode $(0,1,-1)/\sqrt2$ costs $u+x$. In the remaining
diagonal plane, use coordinates $(x,\sqrt2\,y)$. With
$b=A/(\sqrt2 B)\le\sqrt{3/2}$, the unit normal is proportional
to $(1,-b)$ and its Hessian cost is

$$
\frac{3u+2\sqrt2\,yb+(u-x)b^2}{1+b^2}.
$$

The last two terms together are nonnegative even on the outward branch:
there $u-x=-rz$, and $2\sqrt2(1+r)\ge rzb$. The quotient is at least
$6u/5$. The same bounds hold at the winding orbit by continuity.
Thus $\nabla^2 W\ge u I$ as a quadratic form on the five normals to
$\Gamma$, along **both** branches, without assuming the Hessian is
positive on the ambient space.

## 3. A low-defect route stays close and must use the inward branch

Take $R=3.4\times10^{-14}$ and set $m(t)=\operatorname{dist}(P(t),\Gamma)$.
Before any nearest point lies on a cap, take a nearest interior point
$q$ and write $e=P-q$. It is orthogonal to the colour and path directions.
For an upper derivative of $m^2$, move this particular $q$ by its exact
gradient flow; it is not necessary to differentiate a nearest-point
selection or to assume the projection is unique. Taylor expansion of
$\nabla W$ has exact remainder $-\operatorname{cof}e$, of norm at most
$|e|^2$. At almost every time before a cap or a side exit,

$$
m'\le -(u-m)m+|a|\le-0.57m+|a|,\qquad
m^2\le \frac{\eta}{0.57}<R^2.
$$

The last estimate is convolution with $\exp(-0.57t)$ and
Cauchy--Schwarz. It also holds at the first stopping time by continuity.
The original path starts on the winding orbit, so $m(0)=0$. Hence it
cannot leave through the side before reaching a cap.

- **Inward cap.** The outward interval calculation gives
  $0.468<r_*<0.469$ for the exact midpoint. On $[0.46,0.47]$,
  $-dW/dr=(A^2+2B^2)/B\ge2r(1-r)u>0.28$. Thus at this cap
  $W<d/2-0.00028$. Within $R$ the change in $W$ is less than $40R$.
  The route cannot have visited this cap before the sample at $W=d/2$:
  it would have to climb by more than $\eta/2$.
- **Outward cap.** Here $y=2$, $2u\le x\le u+1$. Convexity in $x$
  and the two endpoint values give $W<-1$. The $40R$ change does not
  allow a return even to $W=0$; the route cannot visit this cap.
- **Wrong branch at the sample.** The norm of its representative is
  larger than the winding-well norm. If the sample were on this side
  of $\Gamma$, the route to the origin would have to cross the
  winding-well radius. At that crossing, unless a cap was hit first,
  the nearest representative has norm within $R$ of the well norm.
  The same conclusion holds if comparison stopped at the inward cap
  earlier, because its radius is strictly smaller than the winding
  radius, so the intermediate crossing already occurred. Along both
  arcs $d\|q\|/dy\ge2y/\|q\|>1/2$, and
  $|dq/dy|\le\sqrt5$. Hence the point with winding-well radius lies
  within $6R$ of the winding orbit, and has $W>d-240R$. The same
  estimate shows that a sample near the outward branch at $W=d/2$
  really has norm larger than the winding radius; it cannot straddle
  the classification within $R$. This return towards the well would
  require a forbidden increase in $W$.

The sample is therefore within $R$ of an interior point on the inward
branch. The loose $40R$ bound places its representative between
$r=0.46$ and $r=0.47$. Since $e$ is orthogonal to the path tangent,
the linear term in $W(q+e)-W(q)$ vanishes. The Hessian norm is less
than 10 there and the path speed exceeds 0.19. It follows that the
representative is within $30R^2$ of the exact midpoint after rotation
into the diagonal frame. The left polar map $P\mapsto(PP^T)^{1/2}$
has derivative norm at most $\sqrt2$ at every invertible matrix
(in singular vector coordinates its off-diagonal block has norm
$\sqrt{2(\mu_i^2+\mu_j^2)}/(\mu_i+\mu_j)$). The straight segment to
the representative stays invertible with positive determinant. The
polar coordinate is within $1.42R+30R^2<5\times10^{-14}$ of the
midpoint, and lies on the local $W=d/2$ graph. This proves the gate by
contraposition. In particular the proof applies to the whole cut and
does not assume a compact rounded surrogate for it.

## 4. The penalty beats the finite-coupling wavefunction loss

Here is also a bulk envelope that does not depend on a smooth distance
phase outside the tube. Work on the Dirichlet comparison domains
$D_i<0.24$, with closures containing $D_i\le0.22$ and cutoffs
$\chi_i=1$ on $D_i\le0.18$, supported in $D_i<0.21$.

The scaling $X=\operatorname{diag}(u,1,1)^{-1}p$ gives
$\nabla W=\operatorname{diag}(1,u,u)(X-\operatorname{cof}X)$.
For signed singular values $a\ge b\ge|c|$, the defect norm
$\epsilon=\|X-\operatorname{cof}X\|$ bounds $a-bc,b-ac,c-ab$ in
absolute value. If $c\le0$ then $a\le\epsilon$. If $c>0$ their
pairwise differences give $a-b,b-c\le\sqrt2\epsilon$. For
$\epsilon\le0.01$ this first gives $a<2$ and then
$|a(a-1)|<10\epsilon$. Therefore the distance in $p$ coordinates
to one of the two wells is less than $40\epsilon$.
If $|\nabla W|\le0.001$, the nearest such well must be the labelled
well on $D_i<0.24$: a straight segment to the other one would cost
at most $3(0.04/u)^2<d-0.24$. The same straight-segment estimate
to the correct well gives $D_i\le14400|\nabla W|^2$. If
$|\nabla W|>0.001$, the required comparison follows directly from
$D_i<0.24$. In both cases $V\ge2\times10^{-6}D_i$ on the domain.

The same defect bounds give confinement. For $a\ge4$,
$\epsilon<a/4$ would imply $b,c>(1-\sqrt2/4)a$ in the positive
determinant case, making $bc-a>a/4$; the opposite determinant case
already costs at least $a$. Thus $|\nabla W|\ge\|p\|/12$ for
$\|p\|\ge7$, and one cannot reach $\|p\|=8$ from a well for
action less than 0.24. The domains above are bounded within that
ball. They and the cutoffs can be chosen by radial mollification of
$D_i$, which is 100-Lipschitz in the ball of radius 9, preserving
colour and charge. For the cutoffs a mollification radius $10^{-6}$
and a transition strictly between $0.18$ and $0.21$ leave ample
room for first and second derivative bounds below $10^{20}$.

For normalized Dirichlet ground states with $|E_i|\le10$ and
$0\le\lambda\le3\lambda_*/2<1.5$, the tilt and energy in the
$hA$ equation have combined magnitude below $60h$ there.
Use the logarithmic weight
$\Phi(D)=D-Bh\log(1+D/(Bh))$, $B=10^8$. For $D_i\ge Bh$ the
weighted potential has at least $40h$ of positivity, since
$V-|\nabla\Phi|^2/2\ge V Bh/(D_i+Bh)\ge100h$.
In the core, $\exp(\Phi/h)\le e^B$. The weighted energy identity
bounds the weighted norm and scaled gradient with weight $\Phi$
by $e^{2B}$; converting to weight $D_i$ costs less than $e^{73B}$.
On the cutoff supports, all balls of radius $h$ are inside the
Dirichlet domain. Positivity and the subharmonic mean bound applied
to the rescaled state times $e^z$ in one extra coordinate control
its sup on a half-ball by the unweighted local $L^2$ norm with a
fixed polynomial factor in $h^{-1}$. The scaled equation and
ball Poisson formula bound its first derivative there. The
weight changes by at most $100h$ on the ball; these local factors
fit inside the remaining $5B$ of the exponent. In particular one
can use $e^{8\times10^9}e^{-D_i/h}$ for $|v_i|+h|\nabla v_i|$
on the cutoff supports.

The area of $\Sigma$ inside the ball of radius 8 is at most
$18\cdot16^8$: in each coordinate direction $W$ is quadratic with
positive leading coefficient, and the sum of absolute direction
cosines of its unit normal is at least one. The cut is regular
because the only critical values of $W$ are $0,d$, as is also
immediate from the signed singular-value equations above.
Consequently the exterior flux for the cutoff states
$f_i=\chi_i v_i$, in units $e^{-d/h}$, is below
$\exp(-5\times10^{12})$ at $h=10^{-40}$. The penalty is relative
to the full tunnelling exponent, not a bare assertion that the
outer wavefunction is small.

## 5. What transfers to the spectral problem

The wrong-side cutoff terms in Green's formula over the sublevel
$W<d/2$ do not need another off-path estimate. On the origin side
$D_{\rm w}\ge d-W$, so where $[\!A,\chi_{\rm o}\!]$ is nonzero their
action sum is at least $0.18+d/2$. On the other side use $D_{\rm o}\ge W$
and the winding cutoff's lower distance $0.18$. The same action
sum applies to both wrong-side terms. Green's formula then gives
the full Wronskian and the volume overlap multiplied by $E_{\rm o}-E_{\rm w}$.
In particular this calculation does not assume the cutoff for the
origin is identically one throughout the global sublevel.

The individual residuals have exponential scale
$\exp(-0.18/h+9\times10^9)$, so their **squares** beat the tunnelling
scale by the fixed action $0.36-d>0.07$. The volume overlap has scale
$\exp(-d/h+17\times10^9)$; bounding its coefficient by an algebraic
power of $h$ is not enough for a relative bound with this envelope.
We need the detuning on the actual weight-handoff band.

### Explicit isolation and the exact projected pair

Use well radius $\rho=10^{-12}$, and a two-well IMS partition with
transitions on $[\rho,2\rho]$; choose sine and cosine of a ramp with
derivative at most $4/\rho$. The cost in energy units is at most
$8h/\rho^2$. In the exterior the singular-value defect estimate
gives $V\ge \nu=\rho^2/9800$. Indeed if $|\nabla W|<0.001$ the
distance to a well is less than $40|\nabla W|/u<70|\nabla W|$; if
not, the bound is automatic. Globally $A\ge V/(2h)-50$ as a form:
use the bound on the source in the ball of radius 8 and confinement
outside. Thus the exterior form exceeds $\nu/(2h)-50$.

In the orbit chart write $p=(c+n)R$, $c=\operatorname{diag}(u,1,1)$,
$n\perp c\mathfrak {so}(3)$. These are actual normal coordinates:
the closest rotation is the unique polar maximizer of
$\operatorname{tr}(p^T cR)$ when $|n|\le2\rho$. In reference tangent
norm $|\eta|^2+|cK|^2$, the chart differential is
$(\eta,K)\mapsto\eta+cK+nK$ up to an orthogonal rotation, a perturbation
of an isometry by at most $2|n|$. Consequently its volume factor
relative to the well product volume lies between $(1-4\rho)^9$
and $(1+4\rho)^9$. Singlets are independent of $R$. The kinetic
form compares to the normal Euclidean form using the same
singular-value bounds; the origin chart has no distortion.
The normal frequencies are all at least $u$: at the orbit this
follows from the five normal bounds above and the one unstable
frequency $\Omega$. Since
$|\nabla W(c+n)-\nabla^2W(c)n|\le |n|^2$, the potential comparison
is multiplicative on these balls. The variation of the tilt from
its value on the well is at most $10\rho$.

After division by the physical norm, the local Rayleigh quotient
minus the constant source shift is thus between
$(1\pm200\rho)$ times the oscillator quotient plus an error
bounded by $10\rho$. For the upper bound, cut off each oscillator
ground state by radius $2\rho$. The lost mass is at most
$9h/(2u\rho^2)$ by the oscillator second moment. The cutoff energy
above the oscillator floor is at most $16h/\rho^2$, by its exact
ground-state form identity and the retained norm. The neutral
oscillator margins in Appendix D are
$\delta=\min(2u-\Omega,\Omega/2)>0.36$. Restrict the lower
min--max comparison to the joint kernel of the two linear
functionals obtained from localization and oscillator ground
projection. Its energy is above $e_++0.18$, while the trial pair
lies below that number. Thus there are exactly two neutral
levels below $e_++0.18$. The same one-well bounds give
$|E_i-e_i|<10^{-8}$ for the comparison ground energies.

Let $P$ be the exact projection onto the two levels. The distance
from each $E_i$ to the remaining neutral spectrum is greater than
0.17, so $\|(1-P)f_i\|\le 10\|(A-E_i)f_i\|$. The two Gram and
energy matrices before and after projection differ by terms
quadratic in the residuals, using commutation with $P$. With
$S=(\langle f_i,f_j\rangle)$, the Taylor remainder after the
linear term of $S^{-1/2}$ is quadratic in $S-I$. In the resulting
orthonormal basis the diagonal is $E_i$ up to a negligible
error, and the off-diagonal entry is

$$
B_{12}=\langle f_{\rm o},(A-E_{\rm w})f_{\rm w}\rangle+
 \tfrac12(E_{\rm w}-E_{\rm o})\langle f_{\rm o},f_{\rm w}\rangle
 +\mathcal E.
$$

For both the diagonal errors and $\mathcal E$ one can use
$\exp(25\times10^9-0.36/h)+\exp(50\times10^9-2d/h)$.
These constants cover the projection factor 10, the energy
bound 10, the cutoff derivatives, and the bounded volume.
The estimate compares to the first tunnelling scale
$T_h=h^{-5/4}e^{-d/h}$, and is not just small in absolute
energy units.

### Weight handoff and finite-width reduction

Write $M$ for the winding indicator, with a fixed well
neighborhood containing the $\rho$ tube and leaving the origin
$\rho$-ball disjoint. In the just-constructed basis its matrix
differs from $\operatorname{diag}(0,1)$ by less than $10^{-8}$:
the local mass outside the correct $\rho$ neighborhood is at most
$112h/\nu$, by the lower potential form and energies below 6.
Outside the support of a trial function nothing is retained; its
overlap with the other trial function is bounded by the product
of the weighted tails. The same estimates persist after the
exponentially accurate projection and orthonormalization.

Let $w=\langle u_0,Mu_0\rangle$ be the exact ground weight.
The ground state is positive and simple, so is neutral, and
$w$ is continuous. The endpoints of the source interval
$0\le\lambda\le3\lambda_*/2$ have detuning of opposite signs
with magnitude bounded below, and the off-diagonal entry is
exponentially small; thus they bracket the entire band
$1/4\le w\le3/4$. On this band the winding coefficient
$\widehat w$ in the orthonormal two-state basis has
$|\widehat w-w|<10^{-8}$. Exact two-by-two algebra gives
$G=|B_{12}|/\sqrt{\widehat w(1-\widehat w)}<3|B_{12}|$.
First use just the bulk overlap bound:
$|B_{12}|\le\exp(18\times10^9-d/h)$.
The diagonal energy difference is bounded by $G$ plus the
projection error; thus $E_{\rm w}-E_{\rm o}$ is exponentially
small here. This makes the overlap term in Green's identity
and the explicit orthonormalization overlap term quadratic at
the tunnelling scale. The tuned tilt is also within $3\times
10^{-8}$ of $\lambda_*$, by the two oscillator energy comparisons
and $e_{\rm w}-e_{\rm o}=\Omega-(5/6)\lambda$.

For the derivative of the measured weight use
$Q=\partial_\lambda A=U+2h\lambda Z$. On the pair,
$\|PQP+(5/6)PMP\|<10^{-8}$. To check this, bound
$\int V|u|^2\le112h$ for a unit vector in the pair. In the two
$\rho$ neighborhoods $U+(5/6)M$ differs from zero by at most
$10\rho$. In the rest of the ball of radius 8 the loss is at most
$35(112h/\nu)$; outside this ball use $|p|^2\le288V$.
The $hZ$ term is smaller than $200h+864h\int V|u|^2$.
The derivative of $u_0$ off the pair has norm below $5\times10^4$:
$|Q|$ is bounded in form by $34(A+51)$, and
$(A+51)^{1/2}(A-E_{0,0})^{-1}(1-P)$ has norm below 50.
The compression of $M$ has trace within $2\times10^{-8}$ of
one and determinant at most $10^{-8}$, giving
$||\langle u_1,Mu_0\rangle|^2-w(1-w)|\le3\times10^{-8}$.
Differentiating the exact expectation then gives throughout the band

$$
\big|G\, dw/d\lambda-2(5/6)w(1-w)\big|<10^{-7}.
$$

This is positive, so each weight in this band is attained once.
The exact two-state algebra and this derivative can now be used
at the named coupling, with no unquantified slope error.

### Integration with the common local receipt

The local input for this reduction is a factor
in $[0.997,1.003]$ uniformly on the $3\times10^{-8}$ tilt band
for the ground states on the comparison domains just specified.
The exterior, Green's identity, projection, and weight equations
above do not assume an asymptotic threshold. To stitch in the
local estimate, archive its launch, phase-transport, derivative
and cut-integral bounds with **these same domains and tilt band**.
Do not substitute the certified asymptotic coefficient for this
wavefunction estimate. The argument and replay in
[the common-domain local flux note](six-shapes-finite-local-flux-2026-11-28.md)
now supply that estimate. They use the same domains and a
narrower midpoint chart, with a separate exterior check on
its complement; the larger-chart exterior bound above is
unchanged.

There is no geometric obstruction from the new outer boundary.
On the reference winding arc up to $r=0.47$, the maximum winding
distance is at most $d/2+0.0025$: use $A/B\le1/u$, the sharper
inward wedge $z<1$, and $|dW/dr|\le5B\le1.25$, with
$0.468<r_*$. This gives $D_{\rm w}<0.147$ on the reference
arc. The small side tubes do not come close to $D_{\rm w}=0.18$,
by the distance Lipschitz bound. The reference arc from the
midpoint to the origin has $D_{\rm o}\le d/2$, and the
$10^{-9}$ moving tube about it stays below $0.18$ as well.
Thus the domains contain the required regions, and the cutoffs
are one there. This checks the domain geometry, not the
quantitative launch amplitude or transport residual for its
actual normalized eigenfunctions.

For that integration check, the leading transport coefficient
varies by less than $\exp(10|\lambda-\lambda_*|)$ in either
direction. Along the inward branch $x\le uy$; from the cut
to the origin $\dot y\le-0.468u y$, so $\int |U|<1$.
From the winding well to the cut, $|U-U(c)|\le4r$ and
$\dot r\ge ur(1-r)$, giving a transport integral below 5.
The normalizing Gaussians do not depend on $\lambda$.
With the common local estimate, the arithmetic here gives the
following conservative enclosures:

$$
0.9969\,C_*<G_{1/2}/T_h<1.0031\,C_*,
\qquad
0.9968\,\frac{12 C_*}{5\sqrt3}
<
\frac{s_{3/4}-s_{1/4}}{hT_h}
<
1.0032\,\frac{12 C_*}{5\sqrt3}.
$$

For the second interval use $ds=h\,d\lambda$, the weight
derivative above, and integrate $[w(1-w)]^{-3/2}$ from
$1/4$ to $3/4$, which gives $8/\sqrt3$. These are finite
enclosures at the named coupling for the reduced neutral
operator; they are not a published revision of the paper.

## The actual minimum on the moving source window

At $g=10^{-20}$, keep the full window
$0\le\lambda\le3\lambda_*/2$ and differentiate with respect to
$\lambda$ (so $ds=h\,d\lambda$). Write $G=E_{1,0}-E_{0,0}$,
$a=5/6$, and $\varepsilon=10^{-8}$. The same two-state compression
bound is uniform on this window:
$\|PQP+aPMP\|<\varepsilon$ and
$|\operatorname{tr}(PMP)-1|<2\varepsilon$. Feynman--Hellmann gives

$$
G'=a(2w-1)+r,\qquad
|r|< b=2(a+1)\varepsilon .
$$

In particular $G'<0$ below quarter weight and $G'>0$ above
three-quarter weight. The weight derivative established above
and the endpoint bracketing imply the intermediate band is a
single closed source interval. Every minimum of the gap over the
stated window is interior to this band. At any stationary point
in it, $|w-1/2|<b/(2a)=2.2\times10^{-8}$.

**Uniqueness.** Let $u_j$, $j=0,1$, be the two exact neutral
eigenstates, $E_j=E_{j,0}$, and use the neutral reduced resolvent.
Differentiating each eigenvalue equation twice gives

$$
E_j''=\langle u_j,2h Z u_j\rangle
 +2\langle Q u_j,(E_j-A)^{-1}_{u_j^\perp}Q u_j\rangle .
$$

The pairing with the resolvent is interpreted in form sense, as
in the weight derivative. The contribution of $u_1$ to $E_0''$ is
negative and that of $u_0$ to $E_1''$ is positive. Consequently

$$
G''=\frac{4|\langle u_1,Q u_0\rangle|^2}{G}+\mathcal R .
$$

Both exact levels are below $e_++10^{-8}$ by the two disjoint
oscillator trials, so the remainder of the neutral spectrum is
more than $0.17$ above either one. Since $-50\le E_j<6$,
$\sup_{x\ge E_j+0.17}(x+51)/(x-E_j)<400$.
The form bound on $Q$ gives
$\|(A+51)^{-1/2}Q u_j\|\le34\sqrt{57}$.
The explicit $2hZ$ terms are bounded using
$|Z|\le |p|^2\le64+288V$ and $\int V|u_j|^2\le112h$.
Thus $|\mathcal R|<2\times10^8$. On the band,
$|\langle u_1,Q u_0\rangle|\ge
a\sqrt{3/16-3\varepsilon}-\varepsilon>0.36$, and
$G<3\exp(18\times10^9-d/h)<10^{-12}$. The resulting
$G''>0$ throughout the band proves there is exactly one
minimum, and it is nondegenerate.

**Value and location.** Set $m=5/16-10^{-7}>0$, so $G w'>m$
on the band. Between $w=1/2$ and the minimizing weight, write
$x=|w-1/2|$. In the direction of decreasing gap the upper
bound on the decrease of $\log G$ per unit weight is
$(b-2ax)/m$, on either side of half weight. Integrating up to
$b/(2a)$ gives

$$
0\le 1-\frac{G_{\min}}{G_{1/2}}
\le \log\frac{G_{1/2}}{G_{\min}}
<\frac{b^2}{4am}<1.3\times10^{-15}.
$$

If the two locations coincide, the difference is simply zero.
The previously printed enclosure
$0.98748<G_{\min}/T_h<0.99363$ holds for the actual minimum as
well: at the lower end use the unrounded bound
$0.9969(0.9905565925)(1-1.3\times10^{-15})>0.98748$.
For the location in source units, $|G'|\le2b$ between the two
weights, so $G(w)/G_{1/2}\le\exp(b^2/(am))$ there.
Integrate $ds/dw=hG/(Gw')$ and use the lower bound
$s_{3/4}-s_{1/4}>1.368hT_h$ to get

$$
|s_{\min}-s_{1/2}|<5.2\times10^{-8}(s_{3/4}-s_{1/4}) .
$$

These statements concern the neutral pair at the one named
coupling on this moving window; they do not locate the separate
crossing with the charge-two sector or assert a minimum outside
this window.

## Replay

Run the following from the pinned checkout. Both use one-dimensional
outward ball arithmetic, with no spectrum or parameter grid:

    python -B scripts/certify_six_shapes_finite_cut_action.py
    python -B scripts/certify_six_shapes_prefactor.py

The new check encloses $W(0.468)=0.1444860124\ldots$ and
$W(0.469)=0.1440402197\ldots$ on opposite sides of $d/2$.
With contraction $0.57$ and radius $3.4\times10^{-14}$,
the side-exit cost exceeds the target. Removing the contraction
or substituting radius $3.2\times10^{-14}$ is rejected.
The minimum-gap check also rejects removal of the positive
within-pair term in the convexity estimate.
For the interaction-matrix method see [Klein and Rosenberger,
Sec. 6](https://arxiv.org/abs/2005.13852). Their general method
is asymptotic; the finite numbers in this note come from the
model-specific estimates above.
