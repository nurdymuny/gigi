# Certified quantum spectroscopy at fixed coupling: proof and crossover gate

December 22, 2026. Prospective analytic and literature-based feasibility
study after `a5fe9212`. The previous overlap-preparation experiment passed
its mathematical and GPU accuracy gates but failed its classical runtime
gate; its weak perturbation also made the energy query trivial at fixed
accuracy as size grew. The question changes to a physically measured
spectral response with an exact initial state at fixed couplings. Push this
registration before new proof/literature analysis. No eigenspectrum, GPU
simulation, parameter sweep, paid service, device run, cloud spending or
production-engine changes in this phase. No automatic numerical follow-up.

## 1. Analytic model and fixed-coupling guarantee

Use conventional spin-1/2 operators s=sigma/2. On a graph of dimers i,
T_i=s_(i,0)+s_(i,1), P_i the triplet projector; positive intradimer J_D.
For directed edges e=(i,j,a) with target endpoint a in {0,1}, positive
or signed fixed coupling eta_e, consider

    H = J_D sum_i s_(i,0) dot s_(i,1)
        + sum_e eta_e T_i dot s_(j,a).

No self edges. The exact dimer-singlet product Omega has E0=-3 J_D d/4
for d dimers, since every directed term annihilates it at its source.
Prove the operator lower bound H-E0 I >= sum_i g_i P_i, where
g_i=J_D - sum_(e outgoing i) max(eta_e,-eta_e/2) for real eta_e
(a positive edge contributes eta, a negative edge contributes |eta|/2).
Use the spin-1 by spin-1/2 eigenvalues -1 and +1/2, and spin-0 action
zero. If g=min_i g_i>0, prove unique exact ground state and a uniform
gap >=g, independent of d. Contrast with the formerly used fully
symmetric T_i dot T_j interaction whose local triplet counts commute:
derive an explicit commutator or two-dimer example demonstrating that
the directed interaction can change a neighboring triplet occupation
at fixed coupling. Do not infer dynamical hardness, chaos or advantage
from this fact. For any normalized probe applied to Omega, energy is
conserved; derive the triplet-tail bound from H-E0>=g N_trip and state
whether a fixed-excitation classical truncation could be an important
competitor. Do not claim that a small instantaneous tail bounds an
entire projected-time evolution without a separate argument.

## 2. Real benchmark gate (not a synthetic model substitution)

Candidate material fixed now: SrCu2(BO3)2, the experimental
Shastry-Sutherland magnet. Read primary experimental inelastic neutron
scattering and model papers, plus original exact dimer ground-state
theorem and modern classical dynamics/series-expansion literature.
Identify the actual physical lattice and parameters (including units,
pressure/field, temperature, anisotropy and uncertainty where relevant),
actual measured momentum-resolved spin response, a stated resolution,
available numerical data and a matching classical calculation. Determine
if the same Hamiltonian fits the analytically guaranteed fixed-coupling
domain and whether the exact Omega is a proved ground state at those
actual parameters. If the material parameters fall outside the proved
range, distinguish an exact eigenvector, numerical phase evidence, and
an exact floor. A synthetic deep-dimer control, a couplings change,
or an experimental finite-temperature spectrum mislabeled as T=0 is
not a substitute. Do not silently expand to unrelated materials after
discovering a mismatch. Identify a concrete energy-sector decision or
use case supported by primary sources or competition materials; a
well-known quantum magnet alone is not automatically an industrial
problem. Retain negative findings and unresolved data access.

## 3. Spectral observable and resource gate

For fixed exact ground Omega, define the normalized inelastic probe
state psi=O Omega/||O Omega|| for a local Pauli spin or momentum-resolved
spin sum, and mu(B)=<psi,1_B(H-E0)psi>. For a momentum sum derive its
normalization and an actual efficient state preparation on the product
dimers (coherent one-triplet superposition with phases); refuse vanishing
weight. Identify symmetry sector(s), nonnegative normalized spectral
measure, and reconstruct physical unnormalized weights and spin/unit
conventions. Derive exact first moment and triplet tail for at least
the local probe; for coherent momentum sum do not assume edge terms
vanish without checking. Choose an experimental window or broadened
response f(omega) in [0,1] when the benchmark is established. Define
additive accuracy and spectral resolution in its measured units, avoid
an unsupported sharp cutoff without a spectral margin. Either derive a
matched filter approximation resource expression or use a recognized
quantum spectral measurement algorithm from primary literature with
all assumptions, including state preparation, Hamiltonian access,
normalization, simulation precision, readout and error probability.
Account for exact ground preparation and any probe normalization cost;
no borrowing a ground-overlap guarantee from the weak-coupling study.

Make a quantitative *credible crossover* criterion before any code
execution: compare end-to-end logical/physical resource or defensible
time estimates at the same Hamiltonian, momentum, temperature, spectral
resolution, output (scalar band weight vs full spectrum) and accuracy
against strong classical methods. At minimum investigate series
expansions/triplon methods specialized to this material, dynamical
DMRG/MPS or tensor networks, and sparse Krylov/Chebyshev. Report the
actual published system sizes/accuracy/timings/limitations; do not use
full Hilbert-space diagonalization as the sole baseline. Include local
truncation and finite propagation bounds as relevant. Access to an
ideal quantum state or a block-encoding oracle is not free. A
quadratic improvement relative to classical Monte Carlo sampling alone
is not a crossover vs deterministic classical solvers. A projected
hardware estimate must name logical qubit count, query/gate model,
fault-tolerance assumptions and plausible throughput from published
or explicitly labeled illustrative sources. Show whether a crossover
is supported, contradicted, or unknown; do not manufacture a classical
scaling exponent from a few small finite systems.

Primary literature leads: Shastry-Sutherland exact dimer model;
https://arxiv.org/abs/1802.09428 (dynamics and instabilities),
https://arxiv.org/abs/1910.14213 (quantum spectral sampling),
NSF Quantum+X official criteria at
https://www.nsf.gov/funding/initiatives/grand-research-challenges/quantum-x/phases .
Search beyond these sources and check exact scope. Distinguish original
proofs from standard identities and known quantum algorithms, and
identify any actual proposed innovation rather than repackaging QPE.

## 4. Stop/go and deliverables

All three are necessary to move beyond this analytic study: exact
fixed-coupling theorem with correct probe/normalization, a supported
real materials benchmark with applicable floor and clear sector utility,
and a credible end-to-end resource crossover under stated assumptions.
No new numerical research runs if any is false or unestablished. Even
if all three pass, produce the analytic package and an explicit proposed
matched numerical protocol for separate registration and user review
before any GPU calculations. The previously stopped ground-energy line
remains stopped. Record primary source links, derivations, exact
arithmetic (by hand), decision table and missing evidence. A well-proved
generic theorem alone is not a Quantum+X pass. No claim of competition
readiness, prize or quantum advantage without the actual criteria.
