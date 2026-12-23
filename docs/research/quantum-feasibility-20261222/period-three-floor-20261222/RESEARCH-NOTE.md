# When the Critical Floor Does Not Change Hands

## Period-three frustrated spin-1/2 rings

December 22, 2026. Registration `2399da45`, before any computation;
implementation and analytic induction frozen at `6c434b18` before the
registered controls and two new finite-size checks. No cloud work. This
is a proof-first continuation of the exact-floor programme, separate
from the stopped generic Quantum+X screening experiments.

Revised the same day after an independent review of `6b34cde1`. The
registration, the pre-run `PROOF.md`, the code and every receipt keep
their bytes. Everything added after the registered study is marked
post hoc, and Section 9 records what changed.

## 1. What was asked and what was found

The period-one and period-two ferromagnetic/antiferromagnetic zigzag
rings studied by Dmitriev, Krivnov and Ovchinnikov have exact competing
polarized and singlet modes at a local positivity boundary. I asked
whether a period-three geometry with ferromagnetic nearest-neighbor
weights (7,4,3) has the same exact handoff at its corresponding local
boundary. It does not. An elementary four-site rank obstruction extends
by induction to every length and proves that at t=1 the ground space
of every period-three ring n=3m>=6 is still exactly the symmetric
spin-n/2 multiplet. The global finite handoff is strictly beyond one,
even though it approaches one as the size grows.

For the smallest six-site ring, the exact first transition occurs at

    t_6 = (52-2 sqrt(235))/21 = 1.0162181222137...,

and the competing sector is spin zero, not one magnon. This proves the
finite-size distinction at all lengths and determines the precise
handoff for the six-site example.

Post hoc, the obstruction needs far less than the registered proof
assumed. Rigidity of the open-chain kernel survives adding a site,
whatever the new increment is, so one four-site window with unequal
alternate increments is enough (Section 3.3). The result is a
dichotomy. For any positive increments and positive next-nearest
weights, the critical ground space of a ring is exactly the polarized
multiplet unless the increments are 2-periodic, and 2-periodic
increments are precisely the uniform and alternating rings where the
exact singlet lives. In particular, every period-three ring whose three
couplings are not all equal keeps the polarized multiplet as its only
ground spin at its boundary. Off a 2-periodic ring, the handoff leaves
the boundary exactly at second order in the modulation (Section 3.4).
The exact threshold and winning spin for longer finite rings remain open.

## 2. Convention and structural floor

For n=3m>=6, all indices modulo n, define

    H(t) = -sum_i a_i sigma_i dot sigma_(i+1)
           + t sum_i sigma_i dot sigma_(i+2),
    a = (7,4,3,...) .

The polarized multiplet has exact energy E_F=-14m+3mt. With singlet
projector P_ij=(I-swap_ij)/2, we have

    (H-E_F)/4 = sum_i a_i P_(i,i+1) - t sum_i P_(i,i+2).

Use positive increments x=(1,2,3,...) and split each NN weight into
adjacent triangles. At t=1 take u_i=1+x_(i+1)/x_i and
v_i=1+x_i/x_(i+1). One cell of u is (3,5/2,4/3) and of v is
(3/2,5/3,4); indeed u_i+v_(i-1)=a_i. Moreover
u_i v_i/(u_i+v_i)=1. Thus

    Q_i = u_i P_(i,i+1)+v_i P_(i+1,i+2)-P_(i,i+2)

has zero action on fully aligned local configurations. In the local
one-down space with amplitudes f_0,f_1,f_2, its quadratic form is

    <f,Q_i f> = (1/2)[u_i |d_0|^2 + v_i |d_1|^2 - |d_0+d_1|^2]
                = (x_i x_(i+1)/2)|d_0/x_i - d_1/x_(i+1)|^2,

where d_0=f_1-f_0 and d_1=f_2-f_1. The same holds with up and down
exchanged. The blocks by local magnetization exhaust all eight states;
this proves PSD and its exact kernel, not merely positivity for a
global one-magnon trial. Equivalently, Q_i = lambda_i Pi_i, where Pi_i
projects onto one spin-1/2 doublet of the triple and

    lambda_i = (x_i^2 + x_i x_(i+1) + x_(i+1)^2) / (x_i x_(i+1)),

so the kernel of Q_i is six-dimensional: the quartet, and the doublet
whose one-down amplitude is affine in the coordinate z of Section 3.
The sum of all Q_i is (H(1)-E_F(1))/4, so its kernel is precisely the
intersection of local kernels. At 0<=t<1 the extra term (1-t) sum P_NNN
is PSD as well. The polarized floor is exact through t=1. This
elementary triangle inequality is the three-vertex case of the
interchange-process octopus inequality; in Caputo, Liggett and
Richthammer's Lemma 3.1 the three-vertex correction matrix vanishes
identically, consistent with the exact square above. No novelty is
claimed for that inequality.

**General family (post hoc).** Nothing above depends on the particular
numbers. For any positive increments x_i and positive next-nearest
weights t_i, set

    a_i = [t_i (x_i + x_(i+1)) + t_(i-1) (x_(i-1) + x_i)] / x_i .

Then (H-E_F)/4 = sum_i t_i Q_i with the Q_i above, so the polarized
floor is exact and the critical ground space is again the intersection
of the local kernels. The kernel equations involve only the ratios
x_(i+1)/x_i; the weights t_i never enter, as long as every one is
positive. If some t_i vanish, their triangles impose nothing. The
delta-chain end of Suzuki and Takano's family is of that kind, and they
report a much larger critical degeneracy there from numerics. The
registered model is x=(1,2,3) with t_i=1. Constant increments give the
uniform ring of Dmitriev, Krivnov and Ovchinnikov (DKO), and 2-periodic
increments with constant weights give their alternating family.

## 3. The open-chain kernel and the closed ring

### 3.1 Rigidity and the registered induction

Take an open chain of N sites with Hamiltonian sum_(i=0)^(N-3) Q_i, so
its end bonds carry only the shares u_0 and v_(N-3); this is the
special open boundary of Suzuki and Takano. With positive increments,
introduce z_0=0 and z_(i+1)=z_i+x_i. In a fixed weight sector write
f(D) for the amplitude of a down-spin set D. The local kernel relation
for a single down-spin or single up-spin on a triple is the zero
discrete second derivative with respect to z,

    x_(i+1) f_i - (x_i+x_(i+1)) f_(i+1) + x_i f_(i+2) = 0 .

Call window i (sites i..i+3) generic when x_i != x_(i+2), and call an
interior weight sector rigid when its kernel is exactly

    f(D) = A + B sum_(j in D) z_j .

That span is two-dimensional: the polarized multiplet and one spin
N/2-1 multiplet, the zero-energy open-chain magnon. For a rigid chain,
restoring the full end couplings of an ordinary open chain adds
positive multiples of P_(0,1) and P_(N-2,N-1); they remove the magnon
and leave only the polarized multiplet.

Base, from the pre-run `PROOF.md`. For N=4 and two down spins, write
the increments as p,q,r. The four constraint rows are independent
exactly when p != r: the coefficients of a dependence satisfy
p c_1 = r c_2 and p c_2 = r c_1, hence (p^2-r^2) c_1 = 0. When p=r the
rank drops to three, and the extra kernel vector is a singlet.
(`PROOF.md` names the increments x,y,z, so there z also names a
coordinate; its pre-run wording is kept.)

Registered induction. If every window is generic, restrict to slices
of fixed first and last spin. The two overlapping (N-1)-site
descriptions must have a common slope, because at least three cells of
the two-by-two endpoint table allow two different middle-coordinate
sums. Their constant terms then give the affine form on the whole
chain. One-down and one-up sectors follow directly from the discrete
slope equation. Full details, including the four-row independence and
induction, are in the pre-run `PROOF.md`.

### 3.2 Closing the ring

Closing the chain gives a wrap equation which reduces to

    -B x_(n-2) sum_i x_i = 0.

Since all increments are positive, B=0. Thus each fixed weight has
just the constant amplitude, and together these vectors form exactly
spin n/2. The hypothesis holds for the (1,2,3) increments, but not
for the uniform or alternating controls. It supplies the reason the
period-three local positivity point lacks the singlet handoff. The
argument never uses the parity of m: odd rings such as n=9 are also
polarized-only at t=1. Parity matters only for which spins can take
the handoff.

### 3.3 One generic window is enough (post hoc)

**Lemma (one-site extension).** Suppose every interior sector of the
open kernel on sites 0..M-1, M>=4, is rigid. Then every interior
sector on sites 0..M is rigid, whatever the new increment x_(M-1)>0 is.

*Proof.* Fix 2<=k<=M-2 and slice by the occupation b of site M. Each
slice is rigid on the left chain, with constants (A_b,B_b). Apply the
one-down equation of the new triangle (M-2,M-1,M), with k-1 spectator
down spins on sites 0..M-3 whose coordinate sum is Z_s. Substituting
the two slices, everything collapses to

    x_(M-2) [ (A_1 - A_0 - B_0 z_M) + (B_1 - B_0) Z_s ] = 0 .

Z_s takes at least two values, so B_1=B_0 and A_1=A_0+B_0 z_M, which
is the rigid form on M+1 sites. The case k=1 is the slope equation,
k=M-1 and k=M follow by spin flip, and extension on the left follows
by reflection. []

**Theorem (dichotomy).** Take any positive increments x_i and positive
weights t_i in the family of Section 2.

1. Open chain. If at least one window is generic, every interior
   sector is rigid. If none is, the kernel is strictly larger: at N=4
   the base rank drops to three, and Suzuki and Takano construct one
   multiplet of every total spin on this open boundary.
2. Ring, n>=5. If some cyclic window is generic, the critical ground
   space is exactly the polarized multiplet. Otherwise the increments
   are 2-periodic, which for odd n means constant. For even n the
   kernel equations are then those of a DKO alternating or uniform
   ring with the same increments, so the kernel contains their exact
   singlet.

*Proof.* For the open chain, start from a generic window, where the
base computation gives rigidity, and extend one site at a time in both
directions. For the ring, cut at a bond outside a generic window,
apply the open statement, and use the wrap equation of Section 3.2. []

The registered argument needed every window to be generic; the lemma
removes that hypothesis.

**Corollary (every period-three ring).** Let n=3m>=6, with couplings
(a_0,a_1,a_2) repeated around the ring and a constant next-nearest
coupling t. Let t_c be the unique root in (0, min a_i) of

    sum_i t_c / (a_i - t_c) = 1 .

With x_i = 1/(a_i - t_c), the couplings are exactly those of Section 2
at the weight t_c, so the polarized floor is exact for 0<=t<=t_c. At
t_c the ground space is exactly the polarized multiplet unless all
three couplings are equal. For (7,4,3), t_c=1 because 1/6+1/3+1/2=1,
and x is proportional to (1,2,3). Rings with exactly two equal
couplings are covered now, although the registered proof excluded
them. The one-magnon trial of Section 4 gives

    t_n <= t_c S / (S - 2 x_0 x_2 (1 - cos(2 pi/m))),
    S = (x_0+x_1)^2 + (x_1+x_2)^2 + (x_2+x_0)^2 ,

which tends to t_c; for (7,4,3) it is the registered bound.

Post-hoc checks, unregistered, in `review-20261222/`. At the critical
point the global shifted matrix has nullity one in every sector checked
for rings with increments (1,1,2), (1,1,3) and (1,2,4), that is
couplings (5,5,3), (6,6,8/3) and (8,9/2,11/4). That covers all sectors
at n=6 and 9 and half magnetization at n=12. The same holds for the
period-four increments (1,2,1,3) at n=8 (all sectors) and n=12 (half
magnetization). Open chains of seven and eight sites whose only generic
window sits at one end are rigid. The fully 2-periodic control has
modular nullity min(k,N-k)+1. These check the theorem; they are not
its proof.

### 3.4 The handoff leaves the boundary at second order (post hoc)

Added December 23, 2026, after the one-site extension was independently
checked.

For window i write p,q,r = x_i, x_(i+1), x_(i+2), and fix every spin
outside sites i..i+3, with exactly two down spins inside. Label the six
inside amplitudes by their down pair in local coordinates 0..3:
A=f(01), B=f(02), C=f(03), D=f(12), E=f(13), F=f(23). The four kernel
rows of Section 3.1 on this slice are

    R1 = p A - (p+q) B + q D,
    R2 = q C - (p+q) E + p F,
    R3 = q D - (q+r) E + r F,
    R4 = r A - (q+r) B + q C .

**Window identity.** For every increment triple, exactly,

    R1 + R2 - R3 - R4 = (p - r) W,    W = A - B - E + F .

On a generic window W therefore vanishes on every kernel vector. On a
degenerate window (p = r) the slice kernel is the affine plane of
Section 3.1 plus the vector (A,B,C,D,E,F) = (1, 0, -p/q, -p/q, 0, 1),
on which W = 2. Affine slices lie in the kernel for every p, q, r, so W
vanishes on them. Hence W = 0 on a degenerate window's slice forces the
slice to be affine.

**Window criterion.** Let n >= 5, take any positive increments, and let
psi be a critical zero mode of the ring. If at one window W vanishes on
every two-down slice of psi, then psi lies in the polarized multiplet.

*Proof.* The slices at that window are affine: by the base computation
if the window is generic, by the paragraph above if it is degenerate.
Cut the ring at a bond outside the window. The extension step of
Section 3.3 uses only the triangle equations and the affine form of the
slices, so it applies to the slices of the single vector psi, with the
one-up equation in place of spin flip for nearly full segments.
Extending site by site in both directions makes psi affine on the cut
chain, and the wrap equation of Section 3.2 removes the slope. []

**Theorem (quadratic displacement).** Let n >= 6 be even, x0 2-periodic
and y not 2-periodic. Take increments x(eps) = x0 + eps y with unit
next-nearest weights, and let t_n(eps) be the first loss of positivity
on the complement of the polarized multiplet. There are c, C > 0 such
that, for all small eps != 0,

    c eps^2 <= t_n(eps) - 1 <= C eps^2 .

*Proof.* Write K(eps) = sum_i Q_i and N_P = sum_i P_(i,i+2). Then
(H - E_F)/4 = K(eps) - (t-1) N_P, and t_n(eps) - 1 is the least value
of <psi,K psi>/<psi,N_P psi> over the complement of the polarized
multiplet. Let Z be the zero modes of K(0) in that complement; it
contains the singlet of Dmitriev, Krivnov and Ovchinnikov. Every z in Z
has <z,N_P z> > 0: if N_P z = 0, then <z,K(0) z> = 0 forces every
nearest-neighbour singlet projection to vanish, and z would be
polarized.

Upper bound: K(eps) >= 0 and K(0) z = 0, so <z,K(eps) z> = O(eps^2) for
a fixed z in Z.

Lower bound: positivity also removes the first-order term on Z. The
small eigenvalues of K(eps) on the complement are therefore eps^2 times
the eigenvalues of the second-order form

    E_2(z) = min_phi lim eps^(-2) <z + eps phi, K(eps)(z + eps phi)>,

up to higher order (Kato's reduction). K(eps) is a positive combination
of the rank-two projectors of Section 2, so E_2(z) = 0 forces every
local row of z + eps phi to be O(eps^2). At a window with
y_i != y_(i+2), the window identity then gives eps (y_i - y_(i+2)) W(z)
= O(eps^2). So W(z) = 0 on every slice there, and the window criterion
makes z polarized. Thus E_2 is positive definite on Z, and with
N_P <= n I, t_n(eps) - 1 >= eps^2 m_2/(2n) for small eps, where m_2 > 0
is the least eigenvalue of E_2 on Z. []

The limit of (t_n(eps)-1)/eps^2 is the least generalized eigenvalue of
E_2 against N_P on Z. This is the pattern of my paper *When the Symmetry
Yields*: positivity removes the first order, and a geometric identity
makes the second-order coupling nonzero. Here the protecting structure
is 2-periodicity, and the identity is the window identity.

Post hoc check, unregistered, in `review-20261222/quad_check.py`. The
six-site ring has increments x(eps) = (1, 1+eps, 1+2eps) repeated:
eps = 0 is the uniform ring, eps = 1 the registered (7,4,3) ring. The
ratio (t_6(eps) - 1)/eps^2 is 0.04938283 at eps = 1/160, 0.04878093 at
1/80 and 0.04546058 at 1/20. Spin zero hands off first at every eps
checked. At eps = 1 the ratio is 0.01621812, so the quadratic law
describes the neighbourhood of the uniform ring, not the registered
point.

## 4. The finite-size threshold

For every finite n, the shifted H at t=1 is positive definite on
the orthogonal complement to the polarized multiplet. Continuity
therefore gives a strictly positive interval beyond one in which the
polarized multiplet is still the only ground spin. Define t_n as the
first t where the restriction loses positive definiteness; monotonicity
of H(t)-E_F(t) in t follows from the negative PSD coefficient of t.
For an upper bound on t_n take the cyclic one-magnon gradient
d_(3r+j)=x_j exp(2 pi i r/m), whose sum is zero. In one cell
sum a_j |d_j|^2=50 and sum |d_j+d_(j+1)|^2=44+6 cos(2 pi/m).
It gives a negative shifted Rayleigh quotient for
t>50/(44+6 cos(2 pi/m)). Consequently the registered all-size bracket
is

    1 < t_n <= 50/(44+6 cos(2 pi/m)),  n=3m.

The upper endpoint tends to 1 as m tends to infinity. The strict
lower bound proves finite-size separation; it does not provide the
length dependence of the lower gap or the exact finite t_n.

Post hoc, the one-magnon end is exact. With c = cos q for cell
momentum q, the one-magnon Bloch matrix has determinant

    4 (c-1) [ (1+c) t^3 - 21 t^2 + 61 t - 42 ] .

For t>0 the cubic increases with c, so its smallest positive root
decreases with c, and the longest wavelength q=2 pi/m loses positivity
first. At q=0 the two optical modes form the triangle Laplacian with
weights 7-t, 4-t and 3-t, positive until t=(14-sqrt(13))/3. The exact
one-magnon threshold of the ring is therefore the smallest root
t_1(m) of

    (1+cos(2 pi/m)) t^3 - 21 t^2 + 61 t - 42 = 0 ,

with t_1(m) = 1 + 2 pi^2/(25 m^2) + O(m^-4), asymptotically three times
closer to one than the trial bound. At m=2 it is
(61-sqrt(193))/42 = 1.1216084764..., the spin-2 factor of Section 6,
whose other factor 3t^2-28t+61 is the q=0 optical pair. So

    1 < t_n <= t_1(m),  t_1(m) -> 1 .

## 5. Reproduced floors and critical-kernel checks

Known cyclic ferromagnet/singlet boundary controls all passed first.

| Model in Pauli convention | n | Exact floor | Ground spins or witnesses |
|---|---:|---:|---|
| Uniform (a=4,t=1) | 6 | -18 | 0,3 |
| Uniform (a=4,t=1) | 8 | -24 | 0,4 |
| Alternating (a=1,2,t=1/3) | 6 | -7 | 0,3 |
| Alternating (a=1,2,t=1/3) | 8 | -28/3 | 0,4 |
| Majumdar--Ghosh (J1=1,J2=1/2) | 6 | -9 | Both dimer states |
| Majumdar--Ghosh (J1=1,J2=1/2) | 8 | -12 | Both dimer states |

For the first four controls exact rational kernel witnesses have
zero local residuals and spin zero, and strictly undercut the polarized
energy above the critical t by the registered increment 1/100.
Below that point their relative energy is strictly positive. For
Majumdar--Ghosh the three-site projector identity is
H+3n I/2=3 sum P_[spin 3/2] on adjacent triples, and both shifted dimer
products annihilate every term. Both have spin zero. The tests do not
claim a new proof that these exhaust the MG ground space.

| New period-three ring at t=1 | Half-magnetization dim | Local rows | Rank mod both primes | Nullity | Spin |
|---|---:|---:|---:|---:|---:|
| n=6 | 20 | 36 | 19 | 1 | 3 |
| n=12 | 924 | 3024 | 923 | 1 | 6 |

Ranks modulo 1000003 and 1000033 are lower bounds for rational rank;
the exact constant null vector supplies the matching upper rank
bound. Both checks agree with the all-size theorem. They are not the
proof of that theorem. An intentionally violated local constraint is
also detected. There is no floating eigensolver or larger ring run.

The independent review recomputed these kernels from the global
shifted matrix instead of the local rows, with ranks modulo
999999937 and 1000000007. The nullity is one in every magnetization at
n=6 and n=9 (n=9 lies outside the registration), and at n=12 in half
magnetization, with rank 923 of 924. Open chains of 4 to 10 sites have
nullity exactly two in every interior sector, certified by the two
explicit null vectors. The uniform and alternating controls show the
extra zero mode at half magnetization only, and modular nullity
min(k,N-k)+1 on open chains.

## 6. Exact six-site threshold and which spin wins

Restrict the operator (H-E_F)/2 to highest-weight spin-S vectors. Its
matrix in an arbitrary full-rank highest-weight basis B is the
congruence pencil C_S - t D_S, with
C_S=B^T sum a_i(I-swap_NN) B and D_S=B^T sum(I-swap_NNN) B.
For every nonpolarized sector C_S is positive definite because the
adjacent-swaps graph is connected; D_S is PSD. Thus the positive real
roots of det(C_S-t D_S) are the exact loss-of-positivity parameters,
and the first across sectors is the ground-spin handoff. Congruence
does not require B orthonormal. Spin 3 is the reference floor.

Primitive determinant factors for n=6 (overall nonzero constants are
irrelevant):

    S=0, dim 5: (3t-14)(3t-7)(21t^2-104t+84).
    S=1, dim 9: (t-7)(9t^3-154t^2+755t-798)
                (189t^4-2424t^3+8323t^2-10676t+4620).
    S=2, dim 5: (3t^2-28t+61)(21t^2-61t+42).

| Spin | Smallest root exact isolating interval | Approximate root |
|---|---|---:|
| 0 | (8647/8509,14349/14120) | 1.0162181222 |
| 1 | (11563/10640,16098/14813) | 1.08674812 |
| 2 | (10376/9251,12691/11315) | 1.12160848 |

These disjoint rational intervals prove the first decisive crossing
belongs to spin zero. The spin-0 polynomial has the smaller quadratic
root t_6 given in Section 1. The corresponding root is simple; at
the exact crossing the symmetric multiplet and a singlet tie. For
t_6<t<=27/25, the singlet ground energy is strictly below E_F while
both other nonpolarized spin-sector energies are above E_F, so the
ground spin is definitively zero throughout that interval. No claim is
made about subsequent phase boundaries or the exact ground energy
function in the singlet sector.

The independent verifier reconstructed the three determinant
polynomials by exact interpolation of determinants in a different,
integer noncrossing highest-weight basis and checked all exact root
intervals. This is a finite pencil certificate, not an eigensolver
trend; the exact all-size kernel proof was frozen before these checks.

The independent review derived the three polynomials a third way,
without any highest-weight basis: magnetization-sector determinants on
the complement of the polarized vector, divided sector by sector. All
three factorizations agree exactly, t_6 is exactly the smaller root of
21t^2-104t+84, and every root is simple. Exact characteristic
polynomials give the inertia directly:

| t | Nonpolarized multiplets below E_F |
|---|---|
| 1.016 | none |
| 1.017 and 27/25 | one, spin 0 |
| 1.09 | spin 0 and spin 1 |
| 1.13 | spins 0, 1 and 2 |

In a ferromagnet without frustration, the Aldous spectral-gap theorem
proved by Caputo, Liggett and Richthammer puts the first excitation
above the polarized multiplet in the one-magnon sector. Here an
octopus-type reduction still certifies the floor, yet the first rival
is a singlet, at about 0.13 of the one-magnon threshold's distance
above the boundary.

## 7. Prior art and limits

- D. V. Dmitriev, V. Ya. Krivnov and A. A. Ovchinnikov, *Exact ground
  states for a class of one-dimensional frustrated quantum spin
  models*, Phys. Rev. B 56 (1997) 5985, Section II, Eqs. (1)--(8),
  https://arxiv.org/abs/cond-mat/9912010 . The exact periodic
  alternating/uniform singlet at the local positivity boundary, the
  open-chain ground sectors and the three-site decomposition appear
  there. These are controls and conceptual antecedents, not new claims.
  Their statement that only spin zero and spin n/2 reach the cyclic
  boundary is asserted ("can be proved") rather than proved there.
- T. Hamada, J. Kane, S. Nakagawa and Y. Natsume, J. Phys. Soc. Jpn.
  57 (1988) 1891,
  https://www.jstage.jst.go.jp/article/jpsj1946/57/6/57_6_1891/_article/-char/en .
  The exact uniform singlet, in resonating-valence-bond form, at
  J2/|J1|=1/4.
- H. Suzuki and K. Takano, J. Phys. Soc. Jpn. 77 (2008) 113701,
  https://arxiv.org/abs/0806.1604 . Period-two alternation of both
  nearest and next-nearest couplings; triangle units with split weights
  (Eqs. (3)--(4)); a transition line on which the harmonic mean of the
  nearest couplings is four times the mean next-nearest coupling; and,
  on the special open boundary, one exact multiplet of every total spin.
  This is the 2-periodic side of the dichotomy, and its open boundary
  is the one used here.
- D. V. Dmitriev, V. Ya. Krivnov and J. Richter, Phys. Rev. B 75 (2007)
  014424, https://arxiv.org/abs/cond-mat/0610103 . For uniform spin
  s>=1 chains, finite-size calculations put the singlet slightly above
  the polarized level at J2/|J1|=1/4, the two becoming equal only as N
  tends to infinity. This is the same absence of an exact handoff,
  reported numerically and driven by the spin magnitude rather than by
  modulation.
- H. Bader and R. Schilling, *Conditions for a ferromagnetic ground
  state of Heisenberg Hamiltonians*, Phys. Rev. B 19 (1979) 3556,
  https://doi.org/10.1103/PhysRevB.19.3556 . Its periodic uniform-model
  necessary bound provides context for distinguishing the finite
  one-magnon bound from a global transition. The public abstract was
  inspected: ferromagnetic nearest and antiferromagnetic next-nearest
  couplings on simple-cubic lattices in one to three dimensions, with a
  necessary condition for periodic boundaries and a sufficient one for
  periodic and open boundaries. The full text has not been obtained,
  so a theorem-by-theorem novelty comparison remains due.
- P. Caputo, T. M. Liggett and T. Richthammer, *Proof of Aldous' spectral
  gap conjecture*, J. Amer. Math. Soc. 23 (2010) 831--851, Theorem 2.3,
  https://arxiv.org/abs/0906.1238 . This is the correct bibliographic
  venue/year/pages (the registration citation was mistaken; no protocol
  or outcome was changed). Its octopus inequality contains the local
  degree-two star reduction used here, and its Lemma 3.1 treats the
  three-vertex case directly.
- C. K. Majumdar and D. Ghosh, *On Next-Nearest-Neighbor Interaction
  in Linear Chain I, II*, J. Math. Phys. 10 (1969) 1388, 1399;
  W. J. Caspers, K. M. Emmett and W. Magnus, J. Phys. A 17 (1984) 2687,
  https://doi.org/10.1088/0305-4470/17/13/020 . The exact dimer modes
  serve as an unrelated established singlet-floor control.

The independent review checked the proofs and searched further: the
period-one and period-two literature, and trimerized and modulated
frustrated ferromagnetic chains. It found no treatment of period three
or longer at the ferromagnetic boundary, and no statement of open-kernel
rigidity, the ring obstruction or the dichotomy. That is a search
result, not a priority claim, and the Bader--Schilling comparison
remains due. The results for possible publication are the dichotomy
with its one-site extension, the period-three corollary, the exact
one-magnon threshold and the exact six-site handoff. There is no claim
of a quantum speedup, improved practical classical solver, or a result
on the inhomogeneous Yang--Mills Hessian. The analogy is the method:
exact mode, structural floor, rival sector, handoff.

## 8. Open questions

1. The winning spin beyond six sites. A registered exact n=12 pencil
   is feasible. The highest-weight sectors have dimensions 132, 297,
   275, 154, 54 and 11, and exact LDL^T inertia bisection would show
   whether spin zero keeps winning and how t_12-1 compares with
   t_1(4)-1 = 0.0472785955.
2. The coefficient of the quadratic law. Section 3.4 proves that
   t_n(eps)-1 is exactly of order eps^2 off a 2-periodic ring. Its
   coefficient is the least generalized eigenvalue of E_2 against N_P
   on the critical kernel. Its exact value and its dependence on n remain
   open. The post hoc check gives 0.04938283 at eps = 1/160 for the
   six-site ring along x = (1, 1+eps, 1+2eps).
3. DKO's uniqueness assertion for 2-periodic increments. A proof that
   only spin zero and spin n/2 reach the boundary there would complete
   both sides of the dichotomy.

## 9. Evidence, revision record and registered stopping point

The recorded validation passed six established controls, two exact
period-three kernel cases and all three finite pencil sectors. Result
SHA-256: `a083320ecd5d522d1d91e8f9242dea0cbc3d776b5cdbf941adc3b4ddd68e6888`.
Files: `REGISTRATION.md`, `PROOF.md`, `exact.py`, `run.py`, `verify.py`,
`controls.json`, `period3-n6.json`, `period3-n12.json`, `n6-handoff.json`,
`results.json`, `verification.json`, and the checksum manifest.
Run `python manifest.py` to verify the archive, then `python verify.py`
on a scratch copy without its existing verification receipt. The
original research calculation is `python run.py`; it refuses to
overwrite recorded files. No additional size or model was tested in the
registered study.

Revision record. The independent review of `6b34cde1` re-derived the
local identity, the four-site rank, the induction and the wrap equation
by hand and found no mathematical correction required. It reproduced
every registered number with independent code, replayed `verify.py` on
a scratch copy to a byte-identical receipt, and verified the checksums.
This revision adds:

- the general family and the exact local eigenvalue (Section 2);
- the one-site extension, the dichotomy and the period-three corollary
  (Section 3.3);
- the exact one-magnon threshold (Section 4);
- the review's reproduction and the inertia table (Sections 5 and 6);
- the expanded prior art (Section 7) and the open questions (Section 8).

The review's scripts, logs and record are in `review-20261222/`, with
their own checksums. Among the pinned files only this note changed;
`SHA256SUMS` was regenerated for it, and the other twelve pinned files
keep the bytes of `6b34cde1`. No registered result, code or receipt was
changed.

Second revision, December 23, 2026. This adds Section 3.4: the window
identity, the window criterion and the quadratic displacement theorem.
It also adds the post hoc check `quad_check.py` and its log to
`review-20261222/`, recorded in its `REVIEW.md`. Among the pinned files
only this note changed again, and `SHA256SUMS` was regenerated for it.

This completes the registered study. Preserve the all-length induction
and the exact six-site threshold. The exact handoff for general finite
period-three length is not yet identified, and no new runs follow
automatically.
