# Certified preparation bound and ideal phase-readout guarantee

All statements here precede the registered GPU and classical benchmarks.
Use the Pauli-dot convention of `REGISTRATION.md`.

## Reference floor and isolated spin sector

For a dimer (a,b), O_ab=2 Swap_ab-I has eigenvalues -3 (singlet)
and +1 (triplet). Write P_i for the triplet projector of dimer i,
T_i=(sigma_a+sigma_b)/2, N_trip=sum_i P_i, and E0=-3d. The local
singlets give Omega, on which T_i=0 at every dimer. The reference
operator is

    H0-E0 I=4 N_trip+4 beta sum_(i,j) T_i dot T_j.

All P_i commute with H0. On a sector with r active spin-one triplets,
only edges with both endpoints active contribute. Their number is
at most zr/2. For two spin-one objects T_i dot T_j has eigenvalues
-2,-1,+1 by angular momentum addition. Hence the cross term has
lower bound -8 beta per active edge. Summing gives the operator order

    H0-E0 I >= (4-4 beta z) N_trip = g N_trip.

Since g>0 and the common kernel N_trip=0 has dimension one, Omega is
the unique ground state. Orthogonal states lie above E0+g. Within
global singlet spin the r=1 sector is absent, since the other dimers
are spin zero. Orthogonal singlet states lie above E0+2g. This is an
explicit consequence of the dimer geometry, and holds for any graph
with the stated degree and beta bound.

## Perturbation and actual preparation certificate

An individual single-spin Pauli matrix maps a singlet to an orthogonal
triplet, since its mean in the maximally mixed one-spin marginal is
zero. Thus a cross-bond operator acts on Omega into the subspace
with precisely its two endpoint dimers active. Different edge terms
give mutually orthogonal active sets. For each Pauli dot O,
O^2=3I-2O, and <Omega,O Omega>=0 on different dimers. Its action has
norm squared three. Therefore the actual residual, not an estimate
of an unobserved ground vector, satisfies

    <Omega,H Omega>=E0,
    ||(H-E0)Omega||^2 = ||V Omega||^2 = r2 = 3 sum_e epsilon_e^2.

The elementary norm bound is b=3 sum_e |epsilon_e|. The perturbation
preserves global SU(2). If b<g, min-max or the operator inequality
H>=H0-bI puts every non-singlet above E0, and the second eigenvalue
in the singlet sector is at least E0+2g-b. The trial energy E0 implies
there is a ground singlet at or below E0. It is unique because the
second singlet is strictly above E0. Define D=2g-b>0.

Expand the normalized Omega in the singlet eigenbasis. Its ground
squared overlap p satisfies

    r2=sum_j p_j (E_j-E0)^2 >= (1-p) D^2,
    p >= 1-r2/D^2.

Moreover if E_* is the lowest eigenvalue, then
<Omega,(H-E0)(H-E_*)Omega>=r2. The ground term is zero, and every
excited summand obeys (E_j-E0)(E_j-E_*)>=D(E_j-E_*). Summing yields
r2>=D(E0-E_*), since the expectation of H is E0. Thus

    E0-r2/D <= E_* <= E0.

Both are deterministic inequalities, with exact rational inputs.
If b>=g we do not certify the global spin; if b<2g a conditional
singlet-sector statement still holds, but no global ground claim
follows. If D<=0 or the overlap lower is not positive, withhold that
overlap guarantee. The weak family sets b=3g/4 so p can be checked
symbolically before any numerical ground truth. The bound is
deliberately norm-conservative; fixed perturbations can violate its
premises as graph size grows. An exact seed is not free evidence of
overlap outside the certified regime.

## Qubitization, readout and resource accounting

Let K=H-E0 I and alpha as in the registration. The real signed
Hermitian unitaries U_l are swap or identity with sign of the LCU
coefficient. With |G> amplitudes sqrt(|c_l|/alpha), SELECT^2=I and
<G| SELECT |G>=K/alpha. For a normalized eigenvector phi of K/alpha
with eigenvalue x in [-1,1], consider |a>=|G> phi and, when |x|<1,
|b>=(SELECT|a>-x|a>)/sqrt(1-x^2). The vector b is orthogonal to
the prepared ancilla subspace. In this plane SELECT is the reflection
matrix [[x,s],[s,-x]], where s=sqrt(1-x^2), and (2|G><G|-I)SELECT
is [[x,s],[-s,x]], a rotation with conjugate eigenphases. Therefore
<a|U^k|a>=cos(k arccos x)=T_k(x), also at x=+-1 by continuity.
Linearity on the spectral components proves the signal-space
Chebyshev recurrence used in the GPU simulator. This simulates the
ideal quantum walk signal exactly in arithmetic, but is itself a
classical sparse-matrix computation. The explicit ancilla check is
independent and only performed on the registered small instance.

Standard QPE preparing M phase-index amplitudes, applying controlled
U^r and inverse Fourier transform, has probability at bin j given by

    (1/M^2) sum_(r,s=0..M-1) exp(-2 pi i j(r-s)/M) <U^(r-s)>.

The real conjugate phase signal g_k=T_k moment makes <U^(-k)>=g_k.
There are M-|k| pairs of indices of each difference k. Folding these
differences modulo M gives the Fejer FFT expression in the registration.
Normalization follows from the norm of the unitary quantum state,
not from renormalizing a badly computed distribution.

For a single eigenphase phi (in turns), distance d of bin j in grid
units is taken circularly in [0,M/2]. Its probability for d>0 is
sin^2(pi d)/(M^2 sin^2(pi d/M)) <= 1/(4d^2). There are at most two
bins with distance in [l,l+1). Thus probability d>=3 is at most
(1/2) sum_(l>=3) 1/l^2 <=1/4. Decoding E=E0+alpha cos(2 pi j/M)
is Lipschitz in circular phase angle with constant alpha. For
M>=6 pi alpha/delta, either phase sign gives a delta-accurate energy
whenever d<3. A ground overlap p therefore implies a per-shot
probability at least 3p/4 of energy within delta, and if that exceeds
1/2 the median of 101 independent draws fails with probability no more
than the binomial lower tail through 50 for success probability 3p/4.
These are ideal circuit statements. Finite precision simulator errors,
physical gate synthesis, noise, fault tolerance and real hardware costs
are separate matters. Block-encoding, QPE and perturbation bounds are
established tools; the model-specific overlap budget is the tested
hybrid route, not a claim of novel generic QPE or a hardware advantage.
