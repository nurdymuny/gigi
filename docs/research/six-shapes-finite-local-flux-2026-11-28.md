# Six Shapes: common-domain local flux at \(g=10^{-20}\)

Companion to [the exterior and spectral projection note](six-shapes-finite-cut-action-2026-11-28.md).
Use that note's Dirichlet domains, cutoffs and energy units, $h=10^{-40}$,
and $|\lambda-\lambda_*|\le3\times10^{-8}$. The local input to be
certified is $[0.997,1.003]$ times the leading local flux, uniformly
in this interval, for the positive, normalized Dirichlet ground states.
A proof of this input has to cover the launch, transport, normal
derivatives, and the integral. An interval check of the resulting
inequalities is not a substitute for those four steps.

## 1. Normalize at each well

Write $v_i$ for the Dirichlet ground state and $B_i=h^{-k_i/4}
b_i e^{-\phi_i/h}$ for the leading transported state, $k_i=9,6$.
Use the normal affine chart $(c+n)R$ at the winding orbit and Cartesian
coordinates at the origin. Here $n\perp c\mathfrak {so}(3)$; the
horizontal metric in the quotient is $G=I-B^T(L^T L)^{-1}B$,
where $L(K)=(c+n)K$ and $B=L^T|_{N_c}$. All complexifications below
use bilinear transpose, not Hermitian transpose. For $|n|\le10^{-3}$,
$\|G-I\|\le4|n|^2$, $\|DG\|\le10|n|$, and $\|D^2G\|\le12$:
$B(0)=0$, $\|B\|\le|n|$, and perturbing the inverse of $L^TL$
gives inverse norm below 4. The normal volume $j$ is the
determinant of the chart differential. Its logarithmic derivative
is bounded by $18/(1-2|n|)$. In the invariant Cartesian Laplacian
the first-order coefficient is $\operatorname{div}(G^{-1})+
G^{-1}\nabla\log j$ and has norm below 20 for $|n|\le5\times10^{-5}$.

At the orbit put $H=|\nabla^2W(c)|$ on the six normal directions,
so $u I\le H\le4I$ with $u=1/\sqrt3$. On the backwards half-line
minimize the quadratic kinetic-plus-potential action perturbed
by the true $G(n)$ and $|\nabla W(c+n)|^2/2$. In the energy norm
$\|z\|_E^2=\int(|\dot z|^2+|Hz|^2)$ we have
$\|z\|_\infty\le\|z\|_E/\sqrt u$, $\|z\|_2\le\|z\|_E/u$.
The linear minimizer with endpoint $\xi$ is $e^{tH}\xi$ and has
norm at most $2|\xi|$. In the ball of radius $4\times10^{-4}$
in this norm the second variation differs from the identity by
less than 0.05. For the potential use
$\|\nabla^2 V-H^2\|\le24|n|+6|n|^2$; for the kinetic term
differentiate $G$ twice and use the three bounds above.
Inverting the quadratic form on zero-endpoint paths gives an
analytic stationary branch for $|\xi|\le10^{-4}$. For the
endpoint Hessian, its linear response has norm at most 2 and
the correction has norm at most $0.1/0.95$. The Hessian of the
endpoint action consequently differs from $H$ by less than 0.3.
Restriction to complex lines and the Schwarz lemma give
$\|D^2\phi-H\|\le3000|n|$, $\|D\phi-Hn\|\le1500|n|^2$.
On $|n|\le10^{-6}$ this is the real distance phase: a path leaving
the $10^{-5}$ well tube pays more than the stationary trial cost,
and inside that tube the zero-energy stationary phase calibrates
the action. At the origin take $\phi=W$; the same upper bounds
hold there. A smooth phase at a well is for the distance to the
orbit, not to a chosen point in the orbit.

Under the backwards phase flow the complex normal coordinate
contracts at rate at least 0.45 on $|n|\le5\times10^{-5}$, since
$G^{-1}\nabla\phi-Hn$ has norm at most $1600|n|^2$.
In the transport equation
$\nabla\phi\cdot\nabla\log b=e_i-\lambda U-\Delta\phi/2$
the right-hand side vanishes at the well and has modulus at
most $10^4|n|$ on that ball. The Laplacian estimate follows
from the normal Hessian estimate and the coefficient 20 above.
Integration gives $|\log(b(n)/b(0))|\le5\times10^4|n|$.
For $|n|\le10^{-6}$, a complex disk of radius $4\times10^{-5}$
then gives normal gradient at most $62500$ and Hessian at most
$3.125\times10^9$ for $\log b$. In the Cartesian Laplacian this
implies $|\Delta b/b|<10^{11}$. The Gaussian normalization at
the well is that in Appendix F, with $0.005<b(0)<1$ for both
wells. It is independent of $\lambda$.

Cut off $B_i$ between normal radii $10^{-7}$ and $2\times10^{-7}$.
Its norm differs from one by less than $10^{-12}$: inside
$32g$ compare its squared density to the normalized oscillator
using $|\phi-\tfrac12n^T H n|\le500|n|^3$, the bound on $\log b$,
and the chart Jacobian. Outside $32g$ use
$\phi\ge0.28|n|^2$ and a Gaussian tail with half the exponent.
The normalized cutoff state has residual at $e_i$ below $10^{-29}$.
In the interior this is the exact transport residual
$h(\lambda^2 Z-\Delta b/(2b))$; on the cutoff use the
exponential decay at radius $10^{-7}$. The one-well oscillator
separation on the specified domains, proved in the companion
note, gives $|E_i-e_i|<10^{-29}$ and $L^2$ distance below
$2\times10^{-28}$ from the normalized cutoff state to $v_i$.

For $|n|\le3g$ rescale a Cartesian ball of radius $g$. The
rescaled difference is multiplied by $g^{k_i/2}$.
On the orbit, an invariant function's $L^2$ mass in such a ball
is at most $100g^3$ times its full mass: in a normal slice the
admissible rotations have Frobenius diameter at most $4g$, and
Haar mass at most $100g^3$ (use rotation angle density
$(2/\pi)\sin^2(\theta/2)$). Thus the $L^2$ norm of the rescaled
difference is at most ten times the full unscaled norm in both
cases. Kato's inequality for its absolute value gives
$\Delta f\ge-20f-2\times10^{-28}$ on the unit rescaled ball.
Add $2\times10^{-28}$ and multiply by $e^{5z}$ in one extra
coordinate to use the subharmonic mean bound. Its constant is
less than $10^4$. Dividing by the leading state, bounded below
in these units by $0.005e^{-18.01}$, and restoring the
normalization gives $|v_i/B_i-1|<5\times10^{-12}$ on the core.

## 2. Carry the core bound to the launch collar

For $F_i=v_i/B_i$, the exact comparison equation is

$$
(\mathcal L_i-c_i)F_i=0,\quad
\mathcal L_i=\tfrac h2\Delta+(-\nabla\phi_i+h\nabla\log b_i)\cdot\nabla,
\qquad
c_i=h(\lambda^2 Z-\Delta b_i/(2b_i))-(E_i-e_i).
$$

On $3g\le r=|n|\le10^{-7}$ the preceding bounds give
$|c_i|<10^{-28}$, $\mathcal L_i\log r<-0.15$, and
$\mathcal L_i r^2\le-1.1r^2+10h$. In the logarithmic estimate
the largest radial diffusion term is $7h/(2r^2)$, while the
normal metric changes it by $O(h)$ and the drift is at most
$-u+1600r$. The quadratic variation rate of $r^2$ is at most
$4.1hr^2$. Thus the mean exit time is below 210 uniformly, and
$\exp(r^2/(100h)-0.1t)$ is a supermartingale until exit.
From $r\le2^{-23}/10$, its side-exit bound up to $10^{16}$
is exponentially smaller than the coarse wall ratio
$\exp(9\times10^9)$ from the companion note. Survival beyond
$10^{16}$ is at most $2^{-\lfloor10^{16}/420\rfloor}$
by the mean time bound and the strong Markov property.
The exponential moment estimates
$\mathbb E e^{s\tau}\le(1-210s)^{-1}$ for $210s<1$
follow by iterating that uniform mean bound in the ordered
time integrals. Apply Cauchy--Schwarz to the rare wall exit
and the stopped Feynman--Kac identity on the core exit.
This proves $|F_i-1|<10^{-10}$ throughout the launch collar.

## 3. Winding phase and transport on the strip

Let $\gamma$ be the inward diagonal reference path through
$r=1-y=0.471$. In positive polar coordinates the endpoint
phase is constructed from the fixed-endpoint control action
$\tfrac12\int R\cdot R$ with
$R(Z)=\Pi_{\gamma+Z}(\dot Z+J_\gamma Z-\operatorname{cof} Z)$,
$Z$ symmetric, $\Pi$ horizontal projection and $J=\nabla^2 W$.
Along the reference arc $\|J\|\le4$, and the reference matrix
$\gamma=\operatorname{diag}(x,y,y)$ has smallest singular value $x>0.21$
(the minimum is at its final endpoint).

For clarity, the following bounds are in the ordinary $H^1$
norm on each prefix. With $L=DR(0)$ we have $\|L\|<5$ and
$\|Y\|_{H^1}\le10^4\|LY\|_2$ for zero endpoint. To see the
inverse, pass to the moving horizontal representative.
The five normal components solve a stable forced equation
with lower curvature $u$. The normalized path tangent $T$
satisfies $\dot T=-JT+\langle JT,T\rangle T$.
The tangential equation has forcing
$R_T-2\langle JT,N\rangle$ and zero final value. Its backwards
kernel is the speed ratio, bounded by
$5.3e^{-0.30(s-t)}$ for $s\ge t$. This follows by bounding
$A/B\le\sqrt3$ and $\dot r/r\ge0.529u$.
Young's inequality bounds the tangent in $L^2$ by $270\|R\|$.
Its derivative bound, the normal derivative bound from the
same equation, and the inverse projection to symmetric
coordinates (norm at most $\sqrt2$, projection derivative
at most 4) give the stated $H^1$ bound.

For complex $\|Z\|_{H^1}\le10^{-5}$ the projection formula
using $L_p(K)=pK$ gives $\|\Pi\|\le1.2$, $\|D\Pi\|\le12$,
$\|D^2\Pi\|\le280$. Differentiate $R$ to get
$\|DR-L\|\le125\|Z\|$, $\|D^2R\|\le130$ and
$\|R-LZ\|\le63\|Z\|^2$. For endpoint $|\xi|\le2\times10^{-13}$,
the linear least-squares response has $H^1$ norm
$\le50001|\xi|$ and $L$ norm $\le5|\xi|$.
Correct it by solving the stationarity equation on zero
endpoints. In the ball $\|Lw\|\le1.5|\xi|$, the inverse
equation is a contraction with derivative norm below 0.06
in the $L$ norm, using the same second-variation comparison.
The resulting path has $\|Z\|\le65001|\xi|$ and
$\|R\|\le6.6|\xi|$.

On overlaps, center times can be translated before comparing
the two stationary paths. The speed-ratio bound controls the
$H^1$ change of the background by 100 times the distance
of the two nearby centers. The residual stays below
$1.5\times10^{-12}$ on their interpolating segment:
use the two endpoint residual bounds and
$\|D^2R\|\|Z_1-Z_2\|^2/8$. The second variation on zero
endpoints remains positive there. Thus the real branches
agree; their holomorphic extensions agree on overlapping
endpoint balls. At $r=10^{-9}$ the complete perturbed
prefix stays in the local well chart: the reference is
within $2\times10^{-9}$ and the perturbation is below
$1.31\times10^{-8}$ in polar $H^1$. Transforming by the
local Procrustes chart preserves smallness in the local
energy norm (even the factor 100 suffices); the local
stationary solution is unique in its $4\times10^{-4}$
energy ball. This identifies the initial branch. The fixed-endpoint
stationary paths have zero energy by evaluating at the
winding end of the half-line. This gives the eikonal identity
and the usual calibration inequality along any path in the
constructed branch region.

The **smaller real strip** has polar distance $\le8\times10^{-15}$
to the arc and clock caps $r=10^{-9}$ and $r=0.47$, where away
from the reference $r=1-(P_{22}+P_{33})/2$ in the SPD factor $P$.
This branch is the actual distance there. Indeed a competing
prefix with cost at most the constructed control cost has
$\tfrac12\int|a|^2<1.4\times10^{-27}$. The companion
contraction estimate tracks it within
$\sqrt{1.4\times10^{-27}/0.57}$ of the two-branch sheet,
or less than $7.1\times10^{-14}$ in positive polar coordinates.
The far inward cap at 0.471 cannot be visited before the target
(it would require an increase of $W$); the outward cap is
excluded by the same increase test. If the path visits the
wrong branch and then crosses the winding-well radius, the
nearest point argument at that radius gives $d-W=O(R^2)$,
with explicit bound $180R^2$ since $\nabla W=0$ at the well.
So any wrong-branch segment before the return has
$d-W(q)\le185R^2+(1.4\times10^{-27})/2$. Since the wrong
branch has $d-W(q)\ge u r^2$, this can occur only inside the
local well chart. All competitors are therefore in the
calibrated region. The stationary path attains the phase there.

On a prefix, perturbing the Hessian of the control minimum
uses the same absolute path and residual bounds, even if the
prefix endpoint is not in the initial endpoint disk. For a
unit endpoint direction its linear response has $L$ norm
$\le5$ and $H^1$ norm $\le50001$. The change in response
has $L$ norm $<0.27$. With $\Delta=125\|Z\|$ the change in
endpoint Hessian is bounded by
$2\Delta(50001)5+\Delta^2(50001)^2+
130\|R\|(50001)^2+1.06(0.27)^2<1.4$.
For lifting to Cartesian coordinates use the left polar
square root; at a complex symmetric point its Sylvester
inverse has norm $\le2.6$, derivative norm $\le1.5$, second
derivative norm $\le20$, and its first derivative changes by
at most $13\|Z\|$. Together with the $-W$ part these give a
Cartesian Hessian change below 4 from the reference.
On the reference the combined action Hessian in the five
transverse directions lies in $[2u,8]$: in the shifted Jacobi
equation $Y'=JY$ the transverse normal curvature is in
$[u,4]$; integrate $(X\cdot Y)'=|Y|^2$ from the well.
Thus the winding phase Cartesian Hessian is bounded by 16.

Transport from the launch time takes at most 42. At that time
the complex prefix is within $2\times10^{-8}$ of the well
in polar coordinates, with affine normal coordinate bounded
by 100 times this displacement, by the local Procrustes
formula. The local logarithmic amplitude changes by less than
one there. Integrating the difference of the transport
equations gives
$|\log b_{\rm w}(q+\xi)-\log b_{\rm w}(q)|<1000$ on the
complex endpoint disk ($|\Delta\phi/2|$ changes by at most 18).
Cauchy on real centers in the strip now gives polar gradient
$\le10^{16}$, Hessian $\le2\times10^{29}$ for $\log b_{\rm w}$.
After the Cartesian lift, Section 2's comparison equation
has $|c_{\rm w}|<2\times10^{-8}$ uniformly.

## 4. Stop the two comparisons at the cut

In the winding strip let $\theta=\log(r/(1-r))$. Its span is
less than 21, $|\nabla\theta|\le2\times10^9$, and
$|\Delta\theta|\le4\times10^{19}$. On the reference its drift
under $\nabla W$ is $-z$. Within the strip the change in
$\nabla W\cdot\nabla r$ is below $5\times10^{-12}$ by the
polar derivative bounds. A second error of the same size
covers $\nabla Q$ where $Q=\phi_{\rm w}+W-d$, by the control
endpoint gradient bound $(5+125\|Z\|)\|R\|$ and the polar
lift. The $h$ terms are smaller. Consequently
$\mathcal L_{\rm w}\theta\le-1/2$ and the mean exit time
is at most 42. At strip starts over the midpoint cut,
survival beyond time 100 is below $e^{-10^{22}}$: the
clock martingale would have to exceed 29 with quadratic
variation at most $4\times10^{-20}$. The far cap is at
least 0.003 higher in the clock, and $\exp(10^{21}\theta)$
is a supermartingale. Its corresponding exit probability is
at most $e^{-3\times10^{18}}$.

On the side wall $Q\ge1.7\times10^{-29}$ by the control
contraction argument: exiting at polar distance
$8\times10^{-15}$ needs Cartesian distance at least
$(8\times10^{-15})/1.42$ to the reference sheet; the
required cost is at least 0.57 times its square.
The two phases give the exact identity
$\nabla\phi_{\rm w}\cdot\nabla Q=|\nabla Q|^2/2$.
With $|\Delta Q|\le200$ and the amplitude gradient bound,
$\mathcal L_{\rm w}\exp(Q/(2h))\le51\exp(Q/(2h))$.
Stop this barrier before time 100; the side exit bound is
$\exp[(Q_{\rm start}-Q_{\rm wall})/(2h)+5100]$ plus the
survival tail. Use the exponential moment from the uniform
mean time, then Cauchy--Schwarz for this wall term in the
stopped ratio formula. The coarse wall ratio is below
$\exp(9\times10^9)$, since the transported reference
log-amplitude has magnitude below $10^4$ and the bulk
bound is $\exp(8\times10^9)$.
For $Q_{\rm start}\le(49/2)10^{-36}$ this leaves an
exponentially small error. The launch error $10^{-10}$
and reaction give $|F_{\rm w}-1|<8\times10^{-6}$
on the $10^{-18}$ midpoint patch. For an arbitrary start
on the larger local cut, retain $Q_{\rm start}$ in the
formula. After multiplying by $e^{-Q/h}$ the wall
term is bounded by $e^{-3Q/(4h)}e^{-3\times10^{10}}$.
This is a *weighted* annulus comparison, not a claim
that the unweighted ratio is uniformly close to one there.

On the origin side use the moving $10^{-9}$ ball about
the reference downhill path from the midpoint. On this
arc $J\ge I/100$: the diagonal $(x,\sqrt2 y)$ block
has determinant greater than 0.03 and trace at most
$4u$ starting at $r=0.468$ (interval check). Its smallest
eigenvalue increases as $x,y$ decrease, by testing the
quadratic form on absolute coordinates; the remaining
blocks are further from zero. This gives contraction
at rate $1/200$ on the moving ball. The origin phase
is $W$ there. Its backwards flow has first derivative
bounded by $e^{-t/200}$ and second derivative by
$400e^{-t/200}$. Integrating $\lambda U$ along that
flow gives $|\nabla\log b_{\rm o}|<400$ and
$|\Delta b_{\rm o}/b_{\rm o}|<3\times10^6$,
so $|c_{\rm o}|<2\times10^{-29}$ using the improved
single-well energy bound.
For squared distance $s$ from the moving center,
$(\partial_t+\mathcal L_{\rm o})s\le-0.01s+10h$.
The barrier $\exp(s/(1000h)-0.01t)$ bounds exit by
$e^{-9\times10^{18}}$ up to time 100 for any start
on the local cut. At that time the ball is in the
launch collar, since $\|q(t)\|\le e^{-ut/2}$ along
this part of the reference. The same ratio equation
and bulk wall bound give $|F_{\rm o}-1|<6.7\times10^{-6}$.

## 5. Integrate on the common cut

Use the cut graph in the symmetric tangent variable $v$,
with displacement $v+\sigma(v)n$, $n$ the unit cut normal,
and $|\sigma(v)|\le20|v|^2$. Here the local cut extends
to $|v|\le5\times10^{-15}$. The exterior proof in the
companion applies at this smaller radius with contraction
radius $3.4\times10^{-15}$ and defect $6\times10^{-30}$;
all cap inequalities improve. The bulk weighted estimate
still suppresses the exterior by more than
$e^{-4\times10^{10}}$ relative to $e^{-d/h}$.

On the graph the quadratic part of the action cost is
$v^TSv/2$, with $S\ge uI$ (projection of symmetric
directions onto the horizontal space costs at most a
factor two in squared norm). The bound 1.4 on the
analytic Hessian difference and the Schwarz lemma on
the $2\times10^{-13}$ disk give a cubic remainder
bounded by $1.4(1.000001|v|)^3/(6\cdot2\times10^{-13})$.
Thus $Q\ge0.22|v|^2$. The leading amplitudes change
logarithmically by at most $1.01\times10^{16}|v|$.
The surface measure is the SPD area density times
$J(P)|\nabla W|/|\nabla_{\rm SPD} W|$, where
$J(P)=2^{-3/2}\prod_{i<j}(\mu_i+\mu_j)$ with $\mu_i$
the eigenvalues of $P$; the colour Haar measure uses
the usual rotation generators. On this chart the
density relative to its axial value differs from
one by less than $10^{-8}$, using the quotient formula
and the cut graph. At the midpoint the two normal
phase derivatives are opposite and the speed exceeds 0.20.

In the central disk $|v|\le2\times10^{-19}$, the
normal derivative comparison uses an $h$-ball.
Rescale that ball to unit radius. The phase changes
in the exponential by at most 0.41 and $2|V_h-h E_i|$
is less than 0.2; the Poisson gradient estimate
$(9+\sup|2(V_h-hE_i)|)e^{0.41}<17$ converts the
amplitude relative error to an error for
$h\partial_n v_i/B_i$. The forcing term
$2h c_i B_i$ in this rescaled equation is negligible
against $10^{-14}B_i$. The resulting relative
Wronskian error is less than 0.00065.
The central logarithmic amplitude change is less than
0.0021 and the cubical action error divided by $h$
is less than $9.4\times10^{-5}$.

In the annulus use the origin ratio bound and the
weighted winding estimate. The same $h$-ball
Poisson estimate applied to the states bounds the
absolute Wronskian, with its $h/2$ factor.
Absorb amplitude variation using
$1.01\times10^{16}|v|\le0.02|v|^2/h+1.3\times10^{-7}$.
The main annulus thus has exponent at least
$0.20|v|^2/h$; the exit term uses $0.13|v|^2/h$
and its extra constant exponential suppression.
Compared to the complete leading Gaussian integral,
the annulus is below $10^{-11}$ (split each Gaussian
exponent in two, using one half at the inner radius).
The omitted leading Gaussian tail itself is below
$10^{-18}$. The interval ledger puts the complete
local flux between 0.99717 and 1.00284 of the leading
integral before outward rounding to $[0.997,1.003]$.
All transport, spectral, and normal derivative
estimates here used the designated domains at the
same tilt; no interpolation from a larger coupling
or matrix discretization was used.

## 6. Finite result and replay

This closes the common local input in the projection and weight
calculation in the companion note. With $d=1/(2\sqrt3)$ and
$T_h=h^{-5/4}e^{-d/h}$, the half-weight neutral gap and the
quarter-to-three-quarter width in **source $s$** obey

$$
0.98748 < G_{1/2}/T_h < 0.99363,\qquad
1.368 < (s_{3/4}-s_{1/4})/(hT_h) < 1.377.
$$

Equivalently the unrounded enclosures use factors
$[0.9969,1.0031]$ around $C_*T_h$ for the gap and
$[0.9968,1.0032]$ around $(12/(5\sqrt3))C_*hT_h$
for the width. This is the gap at the exact measured
half-weight point, not a bound asserted for the global
minimum over every value of the source.

Replay from source `5a6e6bdcde6d3c25a02f9a763d371a8b1009b6ef` with:

    python -B scripts/certify_six_shapes_finite_cut_action.py
    python -B scripts/certify_six_shapes_finite_local_flux.py

The common-domain script reruns the prefactor quadrature,
checks the constants needed by the local estimates, and
rejects a weakened side action of $3\times10^{-30}$.
It checks the proof's inequalities with outward ball
arithmetic, rather than evaluating a numerical spectrum.
