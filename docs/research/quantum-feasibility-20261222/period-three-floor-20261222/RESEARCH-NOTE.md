# When the Critical Floor Does Not Change Hands

## Period-three frustrated spin-1/2 rings

December 22, 2026. Registration `2399da45`, before any computation;
implementation and analytic induction frozen at `6c434b18` before the
registered controls and two new finite-size checks. No cloud work. This
is a proof-first continuation of the exact-floor programme, separate
from the stopped generic Quantum+X screening experiments.

## 1. What was asked and what was found

The period-one and period-two ferromagnetic/antiferromagnetic zigzag
rings studied by Dmitriev, Krivnov and Ovchinnikov have exact competing
polarized and singlet modes at a local positivity boundary. I asked
whether a period-three geometry with ferromagnetic nearest-neighbor
weights (7,4,3) has the same exact handoff at its corresponding local
boundary. It does not. An elementary four-site rank obstruction extends
by induction to every length and proves that at t=1 the ground space
of every finite allowed period-three ring is still exactly the symmetric
spin-n/2 multiplet. The global finite handoff is strictly beyond one,
even though it approaches one as the size grows.

For the smallest six-site ring, the exact first transition occurs at

    t_6 = (52-2 sqrt(235))/21 = 1.0162181222137...,

and the competing sector is spin zero, not one magnon. This proves the
finite-size distinction at all lengths and determines the precise
handoff for the six-site example. The exact threshold and winning spin
for longer finite chains remain open in this study.

## 2. Convention and structural floor

For even n=3m>=6, all indices modulo n, define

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
global one-magnon trial. The sum of all Q_i is (H(1)-E_F(1))/4, so its
kernel is precisely the intersection of local kernels. At 0<=t<1 the
extra term (1-t) sum P_NNN is PSD as well. The polarized floor is exact
through t=1. This elementary triangle inequality is a special case of
the established interchange-process operator bound; no novelty is
claimed for that inequality.

## 3. The open-chain kernel explains the absence of a handoff

For an open chain with positive increments satisfying x_i!=x_(i+2),
introduce z_0=0 and z_(i+1)=z_i+x_i. In an arbitrary fixed weight sector
write f(D) for the amplitude of a down-spin set D. The local kernel
relation for a single down-spin or single up-spin on a triple is the
zero discrete second derivative with respect to z. We prove, for
every interior weight sector and N>=4, that the entire open common
kernel is

    f(D) = A + B sum_(j in D) z_j.

The span is two-dimensional. The base argument is exact: in the
four-site, two-down sector the four constraint rows are independent
when the first and third increments differ. At the next size, restrict
to slices of fixed first and last spin. The two overlapping inductive
descriptions must have a common slope, because at least three cells
of the two-by-two endpoint table allow two different middle-coordinate
sums. Their constant terms then give the displayed affine form on
the whole chain. One-down and one-up sectors follow directly from
the discrete slope equation. Full details, including the four-row
independence and induction, are in the pre-run `PROOF.md`.

Closing the chain gives a wrap equation which reduces to

    -B x_(n-2) sum_i x_i = 0.

Since all increments are positive, B=0. Thus each fixed weight has
just the constant amplitude, and together these vectors form exactly
spin n/2. The hypothesis holds for the (1,2,3) increments, but not
for the uniform or alternating controls. It supplies the reason the
period-three local positivity point lacks the singlet handoff.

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
t>50/(44+6 cos(2 pi/m)). Consequently the exact all-size bracket is

    1 < t_n <= 50/(44+6 cos(2 pi/m)),  n=3m, m even.

The upper endpoint tends to 1 as m tends to infinity. The strict
lower bound proves finite-size separation; it does not provide the
length dependence of the lower gap or the exact finite t_n.

## 4. Reproduced floors and critical-kernel checks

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

## 5. Exact six-site threshold and which spin wins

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

## 6. Prior art and limits

- D. V. Dmitriev, V. Ya. Krivnov and A. A. Ovchinnikov, *Exact ground
  states for a class of one-dimensional frustrated quantum spin
  models*, Phys. Rev. B 56 (1997) 5985, Section II, Eqs. (1)--(8),
  https://arxiv.org/abs/cond-mat/9912010 . The exact periodic
  alternating/uniform singlet at the local positivity boundary, the
  open-chain ground sectors and the three-site decomposition appear
  there. These are controls and conceptual antecedents, not new claims.
- H. Bader and R. Schilling, *Conditions for a ferromagnetic ground
  state of Heisenberg Hamiltonians*, Phys. Rev. B 19 (1979) 3556,
  https://doi.org/10.1103/PhysRevB.19.3556 . Its periodic uniform-model
  necessary bound provides context for distinguishing the finite
  one-magnon bound from a global transition. The public abstract was
  inspected; a full theorem-by-theorem novelty comparison remains due.
- P. Caputo, T. M. Liggett and T. Richthammer, *Proof of Aldous' spectral
  gap conjecture*, J. Amer. Math. Soc. 23 (2010) 831--851, Theorem 2.3,
  https://arxiv.org/abs/0906.1238 . This is the correct bibliographic
  venue/year/pages (the registration citation was mistaken; no protocol
  or outcome was changed). Its octopus inequality contains the local
  degree-two star reduction used here.
- C. K. Majumdar and D. Ghosh, *On Next-Nearest-Neighbor Interaction
  in Linear Chain I, II*, J. Math. Phys. 10 (1969) 1388, 1399;
  W. J. Caspers, K. M. Emmett and W. Magnus, J. Phys. A 17 (1984) 2687,
  https://doi.org/10.1088/0305-4470/17/13/020 . The exact dimer modes
  serve as an unrelated established singlet-floor control.

The result to review for possible publication is the open-kernel
rigidity, its cyclic obstruction for the nonalternating positive
increments, and the exact six-site handoff. Searches of the preceding
and adjacent trimerized/alternating literature did not settle priority
for this precise statement; it should not be called novel until a more
thorough independent literature and proof review. There is no claim
of a quantum speedup, improved practical classical solver, or a result
on the inhomogeneous Yang--Mills Hessian. The analogy is the method:
exact mode, structural floor, rival sector, handoff.

## 7. Evidence and registered stopping point

The recorded validation passed six established controls, two exact
period-three kernel cases and all three finite pencil sectors. Result
SHA-256: `a083320ecd5d522d1d91e8f9242dea0cbc3d776b5cdbf941adc3b4ddd68e6888`.
Files: `REGISTRATION.md`, `PROOF.md`, `exact.py`, `run.py`, `verify.py`,
`controls.json`, `period3-n6.json`, `period3-n12.json`, `n6-handoff.json`,
`results.json`, `verification.json`, and the checksum manifest.
Run `python manifest.py` to verify the archive, then `python verify.py`
on a scratch copy without its existing verification receipt. The
original research calculation is `python run.py`; it refuses to
overwrite recorded files. No additional size or model was tested.

This completes the registered study. Preserve the all-length induction
and the exact six-site threshold. The exact handoff for general finite
period-three length is not yet identified, and no new runs follow
automatically.
