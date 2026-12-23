# Analytic critical-kernel obstruction

This proof is formulated before the registered numerical checks. It
uses only the local exact kernel equations, not a numerical spectrum.

Let x_0,...,x_(N-2) be positive increments on an open chain, and define
z_0=0, z_(i+1)=z_i+x_i. Assume x_i != x_(i+2) wherever both are present.
For each fixed number k of down spins, impose the local triangle null
equations on all triples with every spectator fixed. For a triple with
one down spin the equation on its three amplitudes is

    x_(i+1) f_i - (x_i+x_(i+1)) f_(i+1) + x_i f_(i+2) = 0.

For two down spins the same equation uses amplitudes indexed by the
unique up site. The claim for N>=4 and 0<k<N is that the open kernel
consists precisely of the functions

    f(D) = A + B sum_(j in D) z_j,

where D is the set of down-spin sites. At the extreme weights the
kernel is the one-dimensional constant space. Each displayed function
satisfies the equations, since the sums in a triple differ by sign and
an affine coordinate term. We prove exhaustion by induction.

At k=1 the recurrence says that adjacent discrete slopes in z are
equal, so there are precisely two independent solutions. Spin flip
gives k=N-1. For N=4 it remains only k=2. Write the six amplitudes on
01,02,03,12,13,23 as A,B,C,D,E,F. With x=x_0,y=x_1,z=x_2, the four
equations are

    x A - (x+y) B + y D = 0,
    y C - (x+y) E + x F = 0,
    y D - (y+z) E + z F = 0,
    z A - (y+z) B + y C = 0.

For coefficients c1,...,c4 of a linear dependence, the D and C entries
give c3=-c1 and c4=-c2; the A and F entries then give xc1=zc2 and
xc2=zc1. Positivity and x!=z force all coefficients zero. Thus the
kernel dimension is exactly two, as claimed.

Suppose N>=5 and 2<=k<=N-2. Apply the induction hypothesis separately
to the left N-1 sites with last occupation b fixed, and the right N-1
sites with first occupation a fixed. All these slice weights are
interior. With T the down-site coordinate sum over the N-2 middle
sites, the two representations on the same configurations are

    A_b + B_b (a z_0 + T) = C_a + D_a (b z_(N-1) + T).

For each a,b in {0,1}, the number of selected middle sites is
r=k-a-b. Where 1<=r<=N-3, T has at least two distinct values because
the middle z's are strictly increasing. Thus B_b=D_a in those cells.
Both off-diagonal cells (a!=b) are interior. At least one diagonal
cell is interior: r=k for a=b=0 fails only at k=N-2; r=k-2 for
a=b=1 fails only at k=2; both cannot fail since N>=5. Consequently
all four slopes coincide. Call the result B. All four cells are
nonempty, including those with a fixed T, so comparing constants at
each cell gives A_1-A_0=B z_(N-1), C_1-C_0=B z_0. It follows that
f(D)=A_0+B sum_(j in D)z_j. The same induction applies to the right
segment with a constant translation of its coordinates. This completes
the induction over all weights.

Now close the chain with a positive x_(N-1). For 1<=k<=N-2 choose
spectators on N-3 sites with k-1 down spins and one down spin inside
the wrap triple N-2,N-1,0. Constants cancel in its kernel equation.
For the affine open-chain form the remaining coefficient is

    B [x_(N-1)(z_(N-2)-z_(N-1))
       + x_(N-2)(z_0-z_(N-1))]
    = -B x_(N-2) sum_(i=0)^(N-1) x_i.

It can vanish only when B=0. Spin flip gives k=N-1. Thus the cyclic
kernel in each weight space consists only of the constant vector,
the totally symmetric spin-N/2 multiplet. The periodic x=(1,2,3)
satisfies the assumed x_i != x_(i+2) at every nonwrapping triple pair.
This proves absence of an exact finite singlet handoff at t=1 for
every allowed N=3m with m even, not merely the checked sizes.

At t=1, every other state in the orthogonal complement of the
polarized multiplet has positive shifted energy (finite dimension).
On that subspace the shifted operator is continuous in t and starts
positive definite. Hence the polarized floor persists for some
strictly positive interval beyond t=1 for every finite N. As t is
increased the shifted operator decreases by 4(t-1) sum P_NNN, so
the first loss of positivity is a well-defined threshold. The
one-magnon trial in the registration gives an upper bracket tending
to one. Therefore the finite handoff threshold is strictly greater
than one at every finite allowed size and tends to one along this
family. Neither the induction nor this bracket determines the exact
crossing parameter or the new winning spin for all sizes.

The argument does not apply to period two: x_i=x_(i+2), so the base
rank proof fails. This is the structural difference from the known
uniform and alternating exact singlet examples. The local triangle
operator inequality and those known models are not claimed as new;
the exact obstruction above is the candidate extension requiring
independent mathematical and prior-art review.
