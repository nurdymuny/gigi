# Exact floor and finite-size handoff on a period-three frustrated spin ring

December 22, 2026. Proof-first new question after the stopped generic
Quantum+X feasibility line (`2b3f1edd`). No rerun of that line, no cloud,
hardware, paid services or large spectral panel. The model and exact
handoff question precede any new computed outcomes. Push registration
and freeze source before executing the checks.

## Convention and known controls (first)

For a periodic ring of n>=6 even spin-1/2 sites, write

    H(t) = -sum_i a_i sigma_i dot sigma_(i+1)
           + t sum_i sigma_i dot sigma_(i+2),

with positive a_i repeated around the ring and indices modulo n.
The polarized spin n/2 has exact E_F(t) = -sum a_i + n t.
P_ij=(I-swap_ij)/2 is the singlet projector, so
(H-E_F)/4 = sum a_i P_(i,i+1) - t sum P_(i,i+2).

Reproduce before the new chain:

1. Uniform F-AF a=4,t=1 (equivalently J2/|J1|=1/4). Known exact
   polarized and singlet floors E_F; for even cyclic rings the common
   spin-0 floor is degenerate with the polarized multiplet at this
   parameter. Below the boundary the polarized sector is the unique
   ground spin; immediately above it a singlet trial undercuts.
2. Alternating a=(1,2),t=1/3, the period-two boundary
   ab/[2(a+b)]; same exact floor coexistence. Reference: D. V. Dmitriev,
   V. Ya. Krivnov, A. A. Ovchinnikov, Phys. Rev. B 56, 5985 (1997),
   Section II, Eqs. (1)--(8), cyclic case;
   https://arxiv.org/abs/cond-mat/9912010 . Check normalization including
   their spin operators sigma/2 and shifted energies.
3. Majumdar--Ghosh A-AF chain H=sum O_(i,i+1)+(1/2)sum O_(i,i+2),
   O=Pauli dot. Show exact E=-3n/2 by sum of three-site spin-3/2
   projectors and both translated dimer witness states. Reference:
   Majumdar and Ghosh, J. Math. Phys. 10 (1969) 1388; Caspers,
   Emmett and Magnus, J. Phys. A 17 (1984) 2687,
   https://doi.org/10.1088/0305-4470/17/13/020 .

Exact finite algebra checks at n=6 and 8 uniformly and alternately,
and at n=6 and 8 for the dimer control. Use local tensor constraints and
exact rational or modular linear rank, not floating eigensolves. For
uniform/alternating verify a nonzero singlet witness with exact local
residuals and a fully polarized state. For dimers independently compute
their exact energy and zero local projector residuals. If any control
fails, stop before computing the new-period outcomes and record it.

## Candidate family and analytic route

Now a=(7,4,3) repeated, n=3m with even m>=2. Let x=(1,2,3) repeated.
At t=1 split a_i=u_i+v_(i-1) with

    u_i=1+x_(i+1)/x_i,  v_i=1+x_i/x_(i+1).

Then u_i v_i/(u_i+v_i)=1 on every triangle. By the degree-two
star--triangle interchange inequality (Caputo, Liggett, Richthammer,
Ann. Math. 174 (2011) 1639--1666, Theorem 2.3,
https://arxiv.org/abs/0906.1238), or directly by the two-dimensional
spin-1/2 multiplicity block, the operators

    Q_i = u_i P_(i,i+1) + v_i P_(i+1,i+2) - P_(i,i+2)

are PSD. Their sum is (H(1)-E_F(1))/4. More generally t<=1 adds
(1-t)sum P_(i,i+2), so the exact polarized floor holds for 0<=t<=1.
For t<1 any common zero vector must be polarized: first all NNN
projectors annihilate it, then sum a_i P_NN has zero expectation and
all adjacent swaps fix it. At t=1 the entire ground-state space equals
the intersection of the triangle kernels. The one-down local condition
on three amplitudes f_i,f_(i+1),f_(i+2) is

    x_(i+1) f_i - (x_i+x_(i+1)) f_(i+1) + x_i f_(i+2)=0.

The one-up condition is the same by spin flip; fully aligned local
configurations impose no condition. These equations remain valid with
all spectator spins fixed. Prove the equivalence rather than assuming
classical one-magnon positivity suffices on the full tensor space.

Main question: does this cyclic intersection contain a state outside
the symmetric multiplet, particularly a singlet, for every even m?
If yes, prove an all-size construction and exact finite handoff at t=1:
any nonpolarized common zero state must have positive expectation of
sum P_NNN (otherwise it would be polarized), so its Rayleigh energy
undercuts E_F immediately for t>1. If no tie for a size, prove that
size's polarized floor persists strictly beyond 1 by the finite gap and
give explicit certified brackets rather than inventing a crossing.
Loss of the polarized floor does not by itself prove the next ground
spin is zero. Distinguish finite-size and limiting transition.

Independent upper bound on the finite handoff: in the one-magnon
sector, nonzero cyclic gradients d_i have sum zero. The energy relative
to E_F has sign of sum a_i |d_i|^2 - t sum |d_i+d_(i+1)|^2.
Use d_(3r+j)=x_j exp(2 pi i r/m), j=0,1,2, r=0,...,m-1. This gives
the sufficient instability threshold t>50/(44+6 cos(2 pi/m)),
approaching 1. This is a bracket, not the exact finite handoff unless
a matching all-sector certificate is found.

## Bounded computation and validation

Only new finite sizes n=6 and n=12 at t=1 (two and four period-three
cells, respectively). In half-magnetization enumerate the
explicit integer local linear constraints. Test rank over at least two
fixed primes (1000003,1000033) by deterministic row reduction; exact
rational rank/kernel reconstruction or explicit witness where needed.
Full rank minus structural polarized dimension 1 proves no extra zero
in this magnetization if the modular rank reaches d-1. For lower modular
rank do not equate it to rational rank without rational independent
null vectors attaining the deficiency. Resolve spin by exact raising or
Casimir on the null space. Independently act with the shifted Hamiltonian
by swaps, and use the physical local rank-one tensor constraints for
each claimed vector. Include a planted violated triangle and an
incorrect-equality/threshold control. All accepted claims exact.

If a singlet occurs, seek an analytic all-m family via the triangle
relations, not extrapolation. If not, calculate a finite n=6 exact
handoff candidate with rational characteristic/inertia or a certified
interval, distinguishing sectors; at n=12 only critical kernel and
analytic brackets. No n>=18 or new models, no floating spectral sweep,
no repeated trial panels. Analysis of the known articles and bounded
symbolic derivation allowed. Stop after the two cases and proof attempt;
report proved general statements versus finite checks and any gap.

Record source pins, exact control receipts, nullspace dimensions, ranks,
witnesses, proofs, negative controls, actual timing and limitations.
Only a proof of the finite handoff or an independently demonstrated
counterexample/failure of the candidate strengthens the mathematics;
neither alone establishes a quantum or classical performance advantage.
Do not claim priority for known period-one or period-two results. Keep
new results local for author review, no publication or cloud expenditure.
