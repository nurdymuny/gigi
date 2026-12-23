# Fixed-coupling dimer spectroscopy

Analytic record, December 22, 2026. Registration `634ce980`. No numerical
experiment was performed. The statements below are finite-system operator
identities and inequalities; the constants are independent of system size
when the stated local coupling bound is uniform. They do not assert that
the measured material lies in that domain.

## 1. Exact floor and gap

Let each of d dimers consist of two spin-1/2 sites. Write s = sigma/2,
T_i = s_(i,0) + s_(i,1), and let P_i be the projector onto the spin-one
subspace of dimer i. The interaction graph is directed, has no self edges,
and an edge (i,j,a) couples the total spin of i to site a of j. Couplings
eta_e are real and J_D > 0. The Hamiltonian is

    H = J_D sum_i s_(i,0) . s_(i,1)
        + sum_e eta_e T_i . s_(j,a).

Let Omega be the product of normalized singlets. Then

    E0 = -3 J_D d/4,
    K = H - E0 I = J_D N_trip + V,
    N_trip = sum_i P_i.

Indeed s_(i,0) . s_(i,1) has eigenvalues -3/4 and 1/4, and T_i kills
the singlet. Thus K Omega = 0 for any real edge couplings, whether or not
Omega is a ground state.

**Proposition 1.** Define

    gamma_e = max(eta_e, -eta_e/2),
    g_i = J_D - sum_(e outgoing i) gamma_e,
    g = min_i g_i.

Then K >= sum_i g_i P_i in the order of Hermitian operators. If g > 0,
Omega is the unique ground state and the gap above E0 is at least g.

Proof. The operator on edge e commutes with its source projector P_i.
It vanishes on its source spin-zero block. On the spin-one source tensored
with the spin-half target, addition of angular momenta gives total spin
1/2 or 3/2. Since

    2 T_i . s_(j,a) = (T_i+s_(j,a))^2 - T_i^2 - s_(j,a)^2,

the eigenvalues are -1 and 1/2, respectively. The unused target site and
all other sites act as identities in this calculation. After multiplying
by eta_e, the smaller eigenvalue is -gamma_e, including negative eta_e.
Consequently every term is bounded below by -gamma_e P_i. Summing these
operator inequalities needs no commutation between different edge terms.

All P_i commute and the common zero space is exactly span(Omega).
On its orthogonal complement N_trip >= I. For g > 0, therefore,

    K >= g N_trip >= g (I - |Omega><Omega|).

This proves uniqueness and the gap, without an overlap approximation or
a small-n diagonalization. If all g_i >= 0 the floor E0 is still exact;
strict positivity is needed for this uniqueness/gap argument. A negative
g_i merely makes the certificate insufficient. It is not an instability
certificate. QED.

For example, a family with at most four outgoing edges per dimer, each
with positive eta_e = J_D/8, has g >= J_D/2 no matter how many dimers are
added. The physical interaction strength does not have to shrink like
1/d. On a periodic spin-1/2 Shastry-Sutherland lattice in the convention
J_D = diagonal dimer bond, J = inter-dimer square bond, each dimer sources
two triangles; g = J_D - 2J. This is the familiar elementary sufficient
dimer-region bound J/J_D < 1/2, not a new phase-boundary theorem.

## 2. Dynamically active sector

The earlier interaction T_i . T_j preserves both local triplet projectors.
The present interaction need not. Set t_+ = |up up>,
t_0 = (|up down>+|down up>)/sqrt(2) and
s = (|up down>-|down up>)/sqrt(2). Direct ladder action gives

    (T_i . s_(j,0)) |t_+>_i |s>_j
      = (|t_+>_i |t_0>_j - |t_0>_i |t_+>_j)/2.

The z term produces the first summand and T_i^- s_(j,0)^+/2 the
second. Thus [P_j,T_i . s_(j,0)] is nonzero: the input has one triplet
and the nonzero output has two. The sign is reversed for target site 1
on this input. If two target terms combine into T_i . T_j their changes
cancel; nonconservation of an individual term is not a proof of
nonconservation for an arbitrary summed graph. It is already familiar
in the Shastry-Sutherland bare triplon Hamiltonian (Knetter and Uhrig,
cond-mat/0309408).

All terms in this isotropic model are rotation scalars. H commutes with
the global spin Casimir and total S^z. A one-triplet M=0 state on a
singlet background is in total spin S=1, M=0; dynamics stays there even
though the number of triplet dimers can change. None of this establishes
classical hardness or a lower bound on quantum speedup.

## 3. Preparation and exact sum rules

Use N=2d for the number of spins and site positions r_(i,a). Define the
momentum probe and intensity with this fixed normalization:

    O_q = N^(-1/2) sum_(i,a) exp(i q . r_(i,a)) s_(i,a)^z,
    W(q) = ||O_q Omega||^2
         = (1/(4N)) sum_i |exp(i q . r_(i,0))
                           - exp(i q . r_(i,1))|^2.

This follows because s_(i,0)^z s = t_0/2 and
s_(i,1)^z s = -t_0/2, and distinct single-triplet locations are
orthonormal. The uniform zero-momentum total-spin operator has W=0;
there is no normalized probe in that case. In a multi-site crystallographic
unit cell, reduced momentum zero does not by itself make the physical
scattering operator the uniform spin sum: basis phases matter.

If W>0, let |i> denote the product with a t_0 at dimer i and singlets
elsewhere. Then psi = O_q Omega/sqrt(W) = sum_i c_i |i>, with

    c_i = (exp(i q . r_(i,0)) - exp(i q . r_(i,1))) / (2 sqrt(N W)).

It can be prepared directly rather than applying a nonunitary operator
and postselecting. Create a one-hot register on the first spin of each
dimer using a sequence of at most d-1 excitation-preserving two-qubit
rotations and local phase rotations to set the amplitudes c_i. In each
pair, use a two-qubit basis change mapping |00> to s and |10> to t_0.
This is an O(d) logical gate construction with arbitrary rotations and
addressable connectivity; rotation synthesis and routing are additional
costs. A local Pauli sigma^z probe simply prepares one t_0 with unit norm.

Let P_(1) project onto exactly one triplet dimer. Every edge either
annihilates a state in this subspace (source singlet) or maps it to the
two-triplet subspace (source triplet, target singlet). Hence

    P_(1) V P_(1) = 0,
    <psi,K psi> = J_D,
    <psi,K^2 psi> - J_D^2 = ||V psi||^2.

This works for the entire coherent momentum sum, including cross terms.
When the floor proposition applies, the probability measure

    mu(B) = <psi, 1_B(K) psi>

is supported on positive excitation energies, has unit mass and exact
mean J_D. In this convention the unnormalized longitudinal zero-temperature
spectral measure is W(q) mu(dE); no extra 2*pi factor is included in its
definition. Neutron counts require additional form factors, polarization,
instrument resolution and thermal modeling before comparison. For a
Pauli-spin momentum sum in place of the spin-half probe W changes by 4.

## 4. A classical competitor that the same proof exposes

For g>0 and any normalized state of K-expectation E, let Q_(>r) be the
projector onto more than r triplets, with r a nonnegative integer. Then

    g(r+1) ||Q_(>r) psi||^2 <= <psi,K psi> = E.

This follows from N_trip >= (r+1) Q_(>r). Under exact unitary time
evolution generated by K the right side is conserved. For either probe
of Section 3, it is J_D. For any normalized vector in the spectral
subspace K<=Emax the right side is instead bounded by Emax. The dimension
of the <=r-triplet space is sum_(k=0)^r binom(d,k) 3^k. It is polynomial
in d for fixed r. A fixed error or positive gap alone does not make r
practically small: the estimate may be very conservative, and proximity
to the boundary worsens it. Nor does an instantaneous tail estimate bound
all errors from replacing K by its compression. For example, Duhamel's
identity bounds projected evolution error by a time integral of the
coupling from the omitted component back into the retained space, not
just its instantaneous norm. No truncation accuracy is claimed here.

Another exact observation applies to local probes. Since K Omega=0,

    K^k O Omega = ad_H^k(O) Omega,  ad_H(O)=[H,O].

Induction uses H Omega=E0 Omega at each step. Each nested commutator
enlarges local support by at most one interaction-graph step; commutators
with disjoint terms vanish. For bounded degree and fixed k the exact
local moments therefore depend on a finite radius, with size independent
of the total sample once the radius fits. A momentum sum can be assembled
from corresponding cross-correlations: disjoint singlet-product supports
factor and the remote one-spin expectation vanishes. This is an opportunity
for deterministic moment and linked-cluster methods as well as for a
spectral certificate. It is not a bound on the number of moments needed
for fine frequency resolution or on real-time classical complexity.

## 5. What is and is not new

The operator bound is a straightforward signed, directed generalization
of the standard triangle ground-state argument; its local representation
theory and the dimer solution are classical. The probe normalizations and
tail inequality are elementary consequences, and spectral sampling by
phase estimation is established prior art. The proposed contribution of
this line would be a certified fixed-coupling preparation and spectral
certificate that demonstrably reduces end-to-end work on a real task.
That contribution has not been demonstrated. See FEASIBILITY.md for the
registered material and resource gates.
