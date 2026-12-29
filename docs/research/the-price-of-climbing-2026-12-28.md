# The price of climbing: can the energy go up and still bend down?

**Bee Rosa Davis | Davis Geometric | 28 December 2026**

I was trying to simplify the language on the overview page for the Floor Theorem.
Just the part you land on before you open the paper.

The [first sentence of the introduction](https://zenodo.org/records/25068716/files/paper.pdf#page=1) says, “The second variation measures how the
Yang–Mills energy bends in each direction.”

Then I got to the question on the page, and I stopped.

**Can the energy go up and still bend down?**

Yes. You can be walking uphill and feel the hill getting less steep. What struck me
was how much of the mathematics I could see in that one little question.
For a moment I just sat with it.
I could take that question almost anywhere. Even to a triangle.

**Look at a triangle. When can I tell that one of the sides isn't straight anymore?**

Keep the two corners fixed. Stretch a thread between them. If I can see daylight
between the ink and the thread anywhere along that side, I have my answer.
But suppose all I get to see are the two corners and a mark halfway across.
All three line up. Would you say the ink followed the thread?

I can give you three readings of my field that line up exactly. The bend at the
middle reading is the deepest one the field allows. I'll show you where to put
the three marks.

I wanted to put the field on the board and see what somebody would do with it.

The Floor Theorem had already told me which directions bend down the most. So I
asked a second question. If the energy is going up, could I be traveling in one
of those very directions?

I gave the same questions to three reviewers. With my own solution on the table,
I had what looked like four different answers. All four agreed on this point:
at this field, in every direction that bends down the most, the slope is zero.

That was where the problem changed for me. If I have to give up some of that bend
to go uphill, **how much do I have to give up?** And if I tell you exactly how fast
I want to climb, is there a least expensive way to do it?

Here are two directions through the same field. You can check my starting energy.
You can check how fast the energy is rising. You will get the same two numbers both times.

Now check how the energy bends.

| At the Berger field | Starting energy | Slope | Second variation |
| --- | ---: | ---: | ---: |
| Tilt straight towards the gradient | $43/2$ | $12$ | $0$ |
| Choose the least expensive direction with that slope | $43/2$ | $12$ | $-4/9$ |

Both directions have length one. I have not changed the speed at which I traverse the line.
I have changed something the slope cannot see.

**Status: proved here by finite-dimensional calculation.** At the Berger field of stretch
$t=3$, among all unit, gauge-orthogonal, left-invariant variations, the exact price above
the Hessian floor is $19\sigma^2/648$ throughout the range where positive slope $\sigma$
and negative second variation can coexist. The direct gradient tilt costs $21\sigma^2/648$.
The saving is $2/21$ of the cost above the floor. The answer for **every** feasible slope,
including the part where the quadratic price alone is no longer attainable, is in
[The exact price](#the-exact-price).

![Left: two curves of second variation against slope cross zero at 12 and at 12 times the square root of 21 over 19. Right: at a larger slope, the preferred correction reaches the available length and the circle of minimizers disappears.](figures/curvature-cost-2026-12-28.png)

*Two different thresholds.* On the left, the question is whether the bend can still be
negative. On the right, it is whether more than one direction can still give the
best bend at the prescribed slope. The second threshold comes much later. These
are plots of the formulas below.

## One problem, four answers

These were informal reviews of the board problem. What varied was the part of
the mathematics each solution made easy to see.

1. **Complete the squares.** The lower bound and every equality case come out of one identity.
2. **Split the Hessian into blocks.** The floor is a doublet. A third mode also bends down, but not as far.
3. **Tilt and turn.** A tilt towards the gradient gives an exact angular window. A commutator gives a signed reading of the turn.
4. **Use sums and differences.** The last solution recovered the same blocks and the tilt. It also wrote the turn directly in two real entries. The observation that a gradient component *costs curvature* made me want to fix the slope and find the exact cost.

These are four solution accounts, not four independent proofs of the final optimization.
The question of the exact price came afterwards. It needs its own proof.

The six eigenvalues themselves are already in
[The Floor Theorem, version 4, Proposition 3.1(3), p. 4](https://zenodo.org/records/25068716/files/paper.pdf#page=4).
That proof uses exact symbolic computation. Here I want to see the six directions by
hand, and then use them to solve a different problem.

## The board problem

Imagine a meter that gives the energy at every point on a straight line through a field.
I tell you the starting field. I do not tell you the direction I chose.

- **The bend.** At the starting field, can the energy be rising while the curve bends down?
- **The floor.** Which unit directions bend down the most? Can any of them give the first reading? What happens on the approach to the starting field?
- **The turn.** If I take one of the minimizing directions and turn it, can you tell which way I turned from the entire energy curve? If not, what extra reading would suffice?

Here is the precise problem. Work in the homogeneous sector $j=0$ of the $SU(2)$
Yang–Mills field on the Berger sphere at $t=3$. I number the axes $1,2,3$ here, with
the long axis first; the paper numbers the same axes $0,1,2$. The rows of a real
$3\times3$ matrix $A$ are the spatial components in the orthonormal frame. Its columns
are the internal colour components. The energy per unit volume is

$$
\mathcal E(A)=\frac12\lVert\operatorname{cof} A-DA\rVert_F^2,
\qquad
D=\frac{2}{\sqrt3}\operatorname{diag}(3,1,1),\qquad
A_0=\frac1{\sqrt3}\operatorname{diag}(-1,3,3).
$$

The cofactor is the matrix of signed minors, not its transpose. Its rows are the
cyclic cross products of the rows of $A$. In the paper's bracket convention these
give the commutator term in the curvature. The moving frame contributes $-DA$.
Divide both energy and squared length by the same volume.

Use the Frobenius inner product $\langle B,C\rangle=\operatorname{tr}(B^T C)$ and
its norm throughout. An infinitesimal colour rotation at the background has the
form $A_0\Omega$ with $\Omega^T=-\Omega$. The permitted directions are precisely

$$
\lVert B\rVert_F=1,\qquad A_0^T B=B^T A_0.
$$

The second condition makes $B$ orthogonal to those rotations. Together the conditions
give the unit sphere in a six-dimensional linear space. Keep the direction fixed along
the line, and read in the direction of increasing $s$:

$$
 f_B(s)=\mathcal E(A_0+sB),\qquad
 \sigma=f'_B(0),\qquad Q(B)=f''_B(0).
$$

Here *bend* means the second derivative with respect to this unit-speed parameter,
not the curvature of a graph drawn with arbitrary axis scales.

## Two answers to the first question

Take either of the following diagonal directions. They both have unit norm and satisfy
the symmetry condition.

| Direction | Slope | Bend |
| --- | ---: | ---: |
| $\operatorname{diag}(0,2,-1)/\sqrt5$ | $8\sqrt{3/5}$ | $-14/5$ |
| $\operatorname{diag}(0,4,-3)/5$ | $8\sqrt3/5$ | $-322/75$ |

For the first one set $c=\sqrt{3/5}$. The three diagonal entries of the curvature
matrix along the line are

$$
 5+cs-\frac25s^2,\qquad -3-cs,\qquad -3 .
$$

Half the sum of their squares gives the first row. The positive slope comes from
the linear terms. The negative bend is possible because the quadratic term in the
first entry meets a nonzero background. Keeping only the squared first derivative
of the curvature matrix would miss it entirely.

## The calculation shared by the four answers

Write $F(A)=\operatorname{cof} A-DA$. Each minor has degree at most two, so the
following expansion is exact, with no remainder:

$$
 F(A_0+sB)=F_0+sL+s^2\operatorname{cof}B,\qquad F_0=\operatorname{diag}(5,-3,-3).
$$

The energy has degree at most four. It need not have degree four: for a rank-one
direction all the two-by-two minors vanish. The slice condition gives

$$
 B=\begin{pmatrix} a&u^T\\ -u/3&X\end{pmatrix},
 \qquad u\in\mathbb R^2,\qquad X=X^T\in\mathbb R^{2\times2},\qquad q=\operatorname{tr}X .
$$

Expanding the minors once gives

$$
 \sqrt3 L=\begin{pmatrix}3(q-2a)&-5u^T\\ -7u/3&(3a-q)I_2-X\end{pmatrix}.
$$

Consequently

$$
\begin{aligned}
 \sigma&=\langle F_0,L\rangle=8\sqrt3(q-2a),\\
 Q(B)&=\lVert L\rVert_F^2+2\langle F_0,\operatorname{cof}B\rangle\\
 &=\lVert L\rVert_F^2+10\det X-6aq-2|u|^2 .
\end{aligned}
$$

### First route: read the equality case

Use $2\det X=q^2-\lVert X\rVert_F^2$ and
$\lVert B\rVert_F^2=a^2+(10/9)|u|^2+\lVert X\rVert_F^2$. Collecting squares gives

$$
 Q(B)+\frac{14}{3}\lVert B\rVert_F^2
 =\frac43\left[4(2a-q)^2+(a-q)^2+2q^2+10|u|^2\right].
$$

Every term on the right is nonnegative. They vanish together exactly when $a=q=0$
and $u=0$. All that remains is a symmetric traceless block of norm one:

$$
 B_\phi=\frac1{\sqrt2}
 \begin{pmatrix}
 0&0&0\\
 0&\cos\phi&\sin\phi\\
 0&\sin\phi&-\cos\phi
 \end{pmatrix},\qquad 0\leq\phi<2\pi .
$$

The floor is $-14/3$. The unit directions attaining it form a circle. This is the
homogeneous Helike doublet. Every one of those directions has **zero slope**.

A rising reading therefore rules out the deepest bend at the background. The converse
would be false: $I_3/\sqrt3$ also has zero slope, but its bend is $-2/3$.
That direction will matter again.

### Second route: find the competitors

Put

$$
 X=\frac1{\sqrt2}\begin{pmatrix}v+w&z\\ z&v-w\end{pmatrix},
 \qquad \eta=\frac{\sqrt{10}}3u.
$$

These are orthonormal coordinates:
$\lVert B\rVert_F^2=a^2+v^2+w^2+z^2+|\eta|^2$. The factor in $\eta$ counts
both appearances of $u$ in $B$. Substitution gives

$$
 Q(B)=18a^2-24\sqrt2\,av+14v^2
      -\frac{14}{3}(w^2+z^2)+\frac{22}{3}|\eta|^2.
$$

Only $a$ and $v$ interact. In the order $(a,v),(w,z),\eta$ the compressed Hessian is

$$
 K\oplus\left(-\frac{14}{3}I_2\right)\oplus\left(\frac{22}{3}I_2\right),
 \qquad K=\begin{pmatrix}18&-12\sqrt2\\ -12\sqrt2&14\end{pmatrix}.
$$

The characteristic polynomial of $K$ is $\lambda^2-32\lambda-36$. Hence the six
eigenvalues, including multiplicities, are

$$
 -\frac{14}{3},\quad -\frac{14}{3},\quad
 16-2\sqrt{73},\quad \frac{22}{3},\quad\frac{22}{3},\quad16+2\sqrt{73}.
$$

There are three negative modes. The third cannot tie the first two:
$-14/3<-2<16-2\sqrt{73}<0$. In the $(a,v)$ plane zero slope requires $v=\sqrt2\,a$,
but $K(1,\sqrt2)^T=(-6,2\sqrt2)^T$ is not parallel to $(1,\sqrt2)^T$.
The third negative mode can therefore be oriented uphill.

These are the eigenvalues of the **compression** to the gauge-orthogonal space.
They are not obtained by striking three numbers off a list of nine. The full Hessian
need not preserve the slice at a nonstationary field.

### Third route: tilt the direction, or follow the line?

These are two different ways to make the reading. In the first I stay at $A_0$ and
change the direction. In the second I keep the direction and change where I stand.

The unit vector along the gradient is

$$
 N=\frac1{\sqrt6}\operatorname{diag}(-2,1,1),\qquad
 \sigma=24\sqrt2\,\langle N,B\rangle.
$$

For a tilt $B=\cos\alpha\, B_\phi+\sin\alpha\,N$, $0\leq\alpha\leq\pi/2$, the
cross term vanishes because $B_\phi$ is an eigenvector orthogonal to $N$. Thus

$$
 \sigma=24\sqrt2\sin\alpha,\qquad
 Q(B)=-\frac{14}{3}\cos^2\alpha+\frac{98}{3}\sin^2\alpha .
$$

The energy goes up and bends down at the background precisely when

$$
 0<\alpha<\arctan(1/\sqrt7),\qquad\text{equivalently}\qquad 0<\sigma<12
 \quad\text{on this family}.
$$

It is tempting to stop here. The gradient gets the most ascent per unit length.
But does that make it the cheapest way to buy ascent **in units of bend**?

Now put the tilt aside and walk along a floor direction. Here
$L=-B_\phi/\sqrt3$ and $\operatorname{cof}B_\phi=-E_{11}/2$, where $E_{ij}$
is the matrix with a single one in position $(i,j)$. Substitution gives the entire line:

$$
\begin{aligned}
 f_{B_\phi}(s)&=\frac{43}{2}-\frac73s^2+\frac18s^4,\\
 f'_{B_\phi}(s)&=\frac{s(3s^2-28)}6,\qquad
 f''_{B_\phi}(s)=\frac{9s^2-28}6 .
\end{aligned}
$$

The line has minima at $s=\pm 2\sqrt{21}/3$ with energy $191/18$ and a local
maximum at zero. It is rising and bending down exactly on

$$
 -\frac{2\sqrt7}{3}<s<0 .
$$

At $s=-1$ the two readings are $25/6$ and $-19/6$. By the time I get to the
background the slope is zero. The bend is then the lowest available. The maximum
is along this line; $A_0$ is not a critical point of the energy in all directions.

### Back to the triangle

Here is the same energy curve twice. Only the three places where I read it change.

![Left: three readings climb with a smaller second rise, forming a triangle above the chord. Right: three equally high readings on the same curve conceal two valleys.](figures/curvature-chord-2026-12-28.png)

On the left, read at $s=-2,-1,0$. The first step gains $41/8$ in energy. The
second gains $53/24$. Both steps climb. The second gains less. The middle mark
sits $35/24$ above the thread joining the outside marks.

On the right, put $h=\sqrt{56/3}$. The same polynomial gives

$$
 f_{B_\phi}(-h)=f_{B_\phi}(0)=f_{B_\phi}(h)=\frac{43}{2},
 \qquad f''_{B_\phi}(0)=-\frac{14}{3}.
$$

Three readings agree exactly. Between them lie two valleys.

There is a precise distinction here between **detecting a bend** and **measuring
the bend at a point**. For any of our lines set

$$
 \delta(h)=f_B(0)-\frac{f_B(-h)+f_B(h)}{2},\qquad h>0 .
$$

This is the signed vertical distance from the middle mark to the thread. The
triangle made by the three marks has area $h|\delta(h)|$, even if the thread
slopes. A nonzero area disproves straightness. A zero area did not prove it.

How much more would we have to see? The odd powers cancel in the two outside
readings. The coefficient of $s^4$ is $\lVert\operatorname{cof} B\rVert_F^2/2$.
Consequently the following is an identity, not a small-step approximation:

$$
 C(h)=-\frac{2\delta(h)}{h^2}
 =Q(B)+h^2\lVert\operatorname{cof}B\rVert_F^2 .
$$

One middle mark above the thread already certifies $Q(B)<0$ for this energy.
If I want the exact bend, I keep the middle mark and move each outside mark
halfway in. The unwanted term is now a quarter as large, so

$$
 Q(B)=\frac{4C(h/2)-C(h)}{3}.
$$

Five exact readings of the energy suffice. This last step uses the quartic form.
For an arbitrary smooth curve, no finite set of collinear marks can certify that
the curve stays straight between them.

### Fourth route: keep the entries you can measure

Write $x_i=B_{ii}$, $q=x_2+x_3$, $d=x_2-x_3$, $c=B_{23}=B_{32}$ and
$(p_1,p_2)=(B_{21},B_{31})$. The slice forces $(B_{12},B_{13})=-3(p_1,p_2)$.
In the unscaled entries the calculation reads

$$
\begin{aligned}
 1&=x_1^2+(q^2+d^2)/2+2c^2+10(p_1^2+p_2^2),\\
 \sigma&=8\sqrt3(q-2x_1),\\
 Q(B)&=18x_1^2-24x_1q+7q^2-\frac73 d^2-\frac{28}3 c^2
       +\frac{220}3(p_1^2+p_2^2).
\end{aligned}
$$

The sum affects the slope. The difference does not. The apparent discrepancy between
$-7/3$ and $-28/3$ disappears when each is divided by its coefficient in the
squared length. Both give $-14/3$. This gets back to the same two-dimensional
space without changing coordinates to find its basis.

The two real entries also solve the last part of the board problem. I could give you
the **entire** floor polynomial, not just two derivatives, and you still could not
tell me which $B_\phi$ I used. Conversely, any permitted direction giving that
polynomial has the floor as its second derivative at zero. By the first route it must
be on this circle. We know exactly what the curve forgets.

## What turns twice

Let $R_\theta$ fix the first axis and rotate the second towards the third. Turn the
spatial and colour frames together, acting on a matrix by $A\mapsto R_\theta A R_\theta^T$.
This fixes $A_0$ and preserves the slice. The cofactor transforms in the same way,
and $D$ commutes with the rotation, so the energy is unchanged.

On the transverse block write

$$
 X=\begin{pmatrix}\beta&\gamma\\ \gamma&-\beta\end{pmatrix},\qquad
 (\beta,\gamma)=\frac1{\sqrt2}(\cos\phi,\sin\phi).
$$

Multiplying out the turn gives

$$
 \begin{pmatrix}\beta'\\ \gamma'\end{pmatrix}
 =\begin{pmatrix}\cos 2\theta&-\sin 2\theta\\
                  \sin 2\theta& \cos 2\theta\end{pmatrix}
   \begin{pmatrix}\beta\\ \gamma\end{pmatrix},
 \qquad R_\theta B_\phi R_\theta^T=B_{\phi+2\theta}.
$$

There is a second way to see the two. With spatial basis $e_i$ and colour basis
$\tau_i$, identify $e_i\otimes\tau_j$ with $E_{ij}$. Then

$$
 B_\phi=\frac1{\sqrt2}\operatorname{Re}
 \left[e^{-i\phi}(e_2+i e_3)\otimes(\tau_2+i\tau_3)\right].
$$

Each factor picks up $e^{-i\theta}$. Their product picks up $e^{-2i\theta}$.
This coordinated turn is the twist in Helike. The downward bend measures a response
of the energy. The double angle describes the directions that realize its floor.

| Turn of the two frames | Effect on the floor direction |
| ---: | --- |
| $45^\circ$ | A quarter turn in the plane: $B_0$ goes to $B_{\pi/2}$ and $B_{\pi/2}$ goes to $-B_0$. |
| $90^\circ$ | The direction reverses. |
| $180^\circ$ | The direction returns. |

Suppose I start with a known $B=B_\phi$, turn it behind a screen by $0\leq\theta<\pi$,
and call the result $C=R_\theta B R_\theta^T$. I tell you only that
$\langle B,C\rangle=0$. Is the turn $45^\circ$ or $135^\circ$?

The tilt solution and the entry solution give the same extra measurement. With
$J=E_{32}-E_{23}$ take

$$
 M=\frac12[J,B]=\frac12(JB-BJ)=R_{\pi/4} B R_{\pi/4}^T=B_{\phi+\pi/2}.
$$

The commutator is the derivative of the turn at zero. The factor of one half
removes the double speed. In the real entries all I did was replace
$(\beta,\gamma)$ by $(-\gamma,\beta)$. Now

$$
 (\langle B,C\rangle,\langle M,C\rangle)=(\cos 2\theta,\sin 2\theta).
$$

The second reading is $+1$ for $45^\circ$ and $-1$ for $135^\circ$. A single
signed comparison settles the ambiguity. It uses an oriented reference. No
precision in the energy curve alone supplies that reference.

## The exact price

Return to the question the tilt left open. I specify a positive slope $\sigma$.
You may use **any** permitted unit direction. How far down can you make the energy bend?

Call the least second variation $Q_{\min}(\sigma)$. The price is its increase
above the floor, $Q_{\min}(\sigma)+14/3$. There is a short way to find the
candidate, and a geometric way to see exactly where it stops working.

### The short calculation

Fixing the slope fixes $k=q-2a=\sigma/(8\sqrt3)$. In the first solution's
sum of squares, substitute $a=(q-k)/2$. Only one scalar square is left to complete:

$$
 4k^2+\frac{(q+k)^2}{4}+2q^2
 =\frac{38}{9}k^2+\frac94\left(q+\frac{k}{9}\right)^2.
$$

For a unit direction this says

$$
 Q(B)+\frac{14}{3}
 =\frac{19}{648}\sigma^2
  +3\left(q+\frac{k}{9}\right)^2+\frac{40}{3}|u|^2 .
$$

So the preferred choice is $u=0$, $q=-k/9$, $a=-5k/9$. Look at what that
says about the long axis and the mean of the two transverse entries:

$$
 \operatorname{diag}(a,q/2,q/2)=-\frac{k}{18}\operatorname{diag}(10,1,1).
$$

That is where the ten comes from. The remaining traceless transverse block can
supply whatever length is missing. It cannot take length away. The preferred part
alone has squared length $102k^2/18^2$, so this price is attainable only up to
$\sigma_c=144/\sqrt{34}$, inclusive.

### Why a direction of zero slope helps

Use the other unit vector we met in the first solution, $P=I_3/\sqrt3$. It has
zero slope and is orthogonal to $N$. Every permitted unit direction has a unique
orthogonal decomposition

$$
 B=xN+yP+H+Z,\qquad x^2+y^2+\lVert H\rVert_F^2+\lVert Z\rVert_F^2=1 .
$$

Here $H$ is in the Helike plane, and $Z$ is in the mixed block with eigenvalue
$22/3$. The slope fixes $x=\sigma/(24\sqrt2)$ and nothing else. In particular
the feasible nonnegative slopes are exactly $0\leq\sigma\leq24\sqrt2$.

In the $(a,v)$ coordinates the columns of $U$ below are $N$ and $P$. The
second solution's two-by-two block becomes

$$
 U=\frac1{\sqrt3}\begin{pmatrix}-\sqrt2&1\\1&\sqrt2\end{pmatrix},
 \qquad U^TKU=\frac13\begin{pmatrix}98&8\sqrt2\\8\sqrt2&-2\end{pmatrix}.
$$

Subtract the floor times the squared length and complete the square:

$$
\begin{aligned}
 Q(B)+\frac{14}{3}
 &=\frac{112}{3}x^2+\frac{16\sqrt2}{3}xy+4y^2+12\lVert Z\rVert_F^2\\
 &=\frac{19}{648}\sigma^2+4\left(y+\frac{\sigma}{36}\right)^2
   +12\lVert Z\rVert_F^2 .
\end{aligned}
$$

The first derivative sees $x$ alone. The second derivative sees $xy$ as well.
A straight tilt sets $y=0$. At a positive slope, as long as some length remains,
using a little of it for a **negative** $y$ lowers the price.

### All slopes, including the endpoint

Put $r=\sqrt{1-\sigma^2/1152}$. After paying for $x$, there is length $r$ left.
For every $y\in[-r,r]$ I can set $Z=0$ and let $H$ have squared length $r^2-y^2$.
A nonzero $Z$ would cost strictly more at the same $x,y$. Thus the only choice
left is the point of the interval nearest to $-\sigma/36$:

$$
 y_*=-\min\left\{\frac{\sigma}{36},r\right\}.
$$

This proves the full answer. With $[b]_+=\max\{b,0\}$, for $0\leq\sigma\leq24\sqrt2$,

$$
 \boxed{\displaystyle
 Q_{\min}(\sigma)=-\frac{14}{3}+\frac{19}{648}\sigma^2
 +4\left[\frac{\sigma}{36}-\sqrt{1-\frac{\sigma^2}{1152}}\right]_+^2 .}
$$

Every minimizing direction, and no other, has the form

$$
 B=xN+y_*P+\sqrt{r^2-y_*^2}\,B_\phi .
$$

The nearest point $y_*$ is unique. The only possible freedom is the angle in the
remaining plane. In particular, define

$$
 W=-\frac{\operatorname{diag}(10,1,1)}{\sqrt{102}},\qquad
 \sigma_c=\frac{144}{\sqrt{34}} .
$$

- **Before the transition** ($0\leq\sigma<\sigma_c$), the optimizers form a circle:
  $B=(\sigma/\sigma_c)W+\sqrt{1-(\sigma/\sigma_c)^2}\,B_\phi$.
- **At the transition**, $\sigma/36=r$. The circle has shrunk to the single matrix $W$.
- **After the transition**, the unique optimizer is $xN-rP$. At maximum slope only
  $N$ is possible, with bend $98/3$.

Reversing $B$ reverses the slope and preserves the bend, so the price is even.
If all I demand is *some* positive slope, there is no cheapest direction. The
infimum of the bend is $-14/3$, approached as $\sigma$ decreases to zero but
never attained while climbing.

## How fast can the energy rise and still bend down?

The quadratic part reaches zero before the circle collapses:

$$
 \sigma_0=\sqrt{\frac{14}{3}\frac{648}{19}}
 =12\sqrt{\frac{21}{19}}<\sigma_c .
$$

Up to $\sigma_c$ the extra square is zero. Beyond it the square cannot make a
positive value negative. Thus a permitted unit direction with positive slope and
strictly negative bend exists at the prescribed slope **if and only if**

$$
 \boxed{\displaystyle 0<\sigma<12\sqrt{\frac{21}{19}} .}
$$

The straight tilt gives $Q+14/3=21\sigma^2/648$. The least price through
$\sigma_c$ is $19\sigma^2/648$. At any positive slope in that range the saving
is exactly $2/21$ of the tilt's cost above the floor.

Here are the two directions from the opening. Pick any $\phi$ and set $x=1/(2\sqrt2)$:

$$
\begin{aligned}
 B_{\rm tilt}&=xN+\sqrt{7/8}\,B_\phi, &
 Q(B_{\rm tilt})&=0,\\
 B_{\rm best}&=xN-\tfrac13 P+\sqrt{55/72}\,B_\phi, &
 Q(B_{\rm best})&=-4/9 .
\end{aligned}
$$

Both have slope $12$. In the second line I took $1/9$ of the squared length
out of the deepest bending plane and gave it to a direction that does not go
up at all. **The energy climbs just as fast, and now it bends down.**

## Scope and verification

The [published Floor Theorem](https://doi.org/10.5281/zenodo.25068716) addresses
the spectral floor. The optimization here is for straight lines in the homogeneous
gauge-orthogonal slice at this one background, in the stated normalization. It
does not optimize over higher harmonics or over curved paths. No quantum spectral
gap follows from the calculation.

The proofs are algebraic. The [identity check](../../scripts/curvature_cost_check.py)
starts from the three cross products and compares coefficients exactly. The
[figure source](../../scripts/curvature_cost_figure.py) draws both figures
from the formulas. No fitted data or numerical minimization enter the bounds.
