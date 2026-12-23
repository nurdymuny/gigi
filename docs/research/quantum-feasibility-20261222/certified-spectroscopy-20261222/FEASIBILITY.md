# Certified spectroscopy: where the crossover case stops

December 22, 2026. Analytic outcome of registration `634ce980`, pushed
before the proof and literature review. No spectrum, simulation, GPU,
benchmark timing, service call to a quantum device or paid computation
was performed. All resource arithmetic below is an analytic illustration,
not a measured result.

## 1. Decision

| Registered gate | Outcome |
|---|---|
| Size-uniform exact floor, fixed couplings and normalized spectral probe | Proved in the stated positive-g domain; see PROOF.md |
| Real material and a matching experimental spectral task | Real candidate and experimental observations established; applicability of the exact floor, fully matched data and industrial decision not established |
| Credible end-to-end quantum/classical resource crossover | Not established |
| Authorization to run | Stop; no numerical follow-up |

Moving from ground energy to excitation spectroscopy removes the previous
problem of an asymptotically trivial energy interval and makes the exact
state a genuine preparation advantage over *generic* interacting-ground-state
preparation. It does not confer an advantage over classical preparation
of the same product state. The real difficulty is the subsequent response.
The mathematical win is a uniform sufficient floor and gap certificate
for active fixed-strength interactions and exact spin-resolved sum rules.
It is not a demonstrated quantum advantage or a competition result.

## 2. Registered material: SrCu2(BO3)2

The spin-1/2 Shastry-Sutherland model is a square-lattice antiferromagnet
with an orthogonal covering of diagonal dimer bonds. A strong diagonal
bond J_D and two source-centered triangles implement the directed terms of
PROOF.md with eta=J. The original dimer solution is due to Shastry and
Sutherland [1]. The exact product is an eigenstate for any isotropic ratio,
and the triangle bound gives a strict gap for J/J_D<1/2. It is not enough
to infer that eigenstate is the ground state outside the bound.

The ambient-pressure ratio inferred for the compound is approximately
J/J_D=0.63 [2]. Fogh et al. use J_D/k_B=81.5 K and J/J_D=0.63 in their
material Hamiltonian [3], about J_D=7.02 meV and J=4.42 meV. Their model
also includes intra-dimer DM magnitude 0.034 J_D and inter-dimer DM
magnitude 0.02 J_D, in addition to the magnetic field appropriate to their
experiment. The notation for their strong bond is J, corresponding here
to J_D. These are fitted/model parameters, not exact rational measurements
or a supplied uncertainty box. In particular, the directed isotropic proof
does not silently absorb the antisymmetric interactions. An intradimer
DM term can mix the singlet and triplet. The strict ground-state proof is
not a proof for a Hamiltonian including those perturbations.

At the material's isotropic ratio,

    g/J_D = 1 - 2(0.63) = -0.26.

The negative number is a failure of this sufficient bound, not a negative
physical gap. The numerical dimer-phase edge is near 0.67 in [2]. There
is a genuine certification gap. Larger-cluster bounds reported by Loew and
Muller-Hartmann [4, Sec. II, Fig. 3] reach 0.5914 using Lanczos energies on
31 spins. A December 2026 public exact-cluster note [5] reports 0.6085 for
even square tori of side at least 12, and 0.6 for side at least 10. The
latter is a prior-art lead with exact-check artifacts linked by the authors;
they were not replayed in this study. Even that reported floor range stops
short of 0.63 and is not in itself a spectral-gap certificate. None of
these sources establishes our required uniform positive-g bound at the
actual material parameters. We should not congratulate ourselves for
reproving the already known 1/2 part of the phase diagram.

### Actual response and data

Aso et al. [6, Figs. 1-3] measured the neutron energy-loss response of
single crystals at 1.5 K in the reciprocal (HK0) plane. Their 4-7 meV
scans around Q=(2,0,0) resolve features near 4.8, 5.5 and 6.2 meV;
the respective fitted intrinsic FWHM values are 0.42, 0.51, 0.77 meV.
The first feature may contain a finer 4.7/4.9 meV doublet. Intensity
changes with Q, and higher temperature washes out structure. Figure 2
marks the energy-dependent instrumental resolution rather than assigning
one numerical value in the text. The paper's roughly 1.5 meV resolution
describes the earlier instrument, not the newer high-resolution scans.
The scan at Q=(2.5,0,0) provides another nonzero physical momentum and
temperature comparisons. A model comparison must map physical momenta
and crystallographic basis positions, not substitute the reduced zone
origin into a uniform spin operator.

These figures supply a physically meaningful frequency window. They do
not supply a machine-readable calibrated longitudinal spectral probability
with error bars for our proposed normalized functional. The 1.5 K
experiment is not literally zero temperature. A newer high-field study
[3] has a linked public dataset [7], but covers a different field/model
regime. The record is discoverable; the data contents were not retrieved
or independently verified here. Access to a matched zero-field dataset,
instrument kernel, intensity normalization, polarization and a model
error/parameter budget remains open. Do not replace them by synthetic data.

For sizing only, choose a proposed smoothed longitudinal band response
over 4-7 meV with 0.1 meV linear edge transitions and additive error 0.05
in normalized weight at T=0. The edge scale is an engineering target to
resolve structure separated by tenths of a meV, not a quoted instrumental
resolution or a tolerance requested by an experimentalist. The scalar
quantity is not the whole spectrum or the full neutron cross-section.
Neither a unique physical Q nor an industrial decision has been locked
from the available data; this sizing calculation is not a benchmark result.

## 3. The classical baseline is not diagonalization

| Method | Primary evidence and limitation |
|---|---|
| Perturbative continuous unitary transformation (CUT) | Knetter and Uhrig [8, p. 2] form a triplon-conserving effective Hamiltonian. Their two-particle description uses a 15th-order single-particle contribution and a 14th-order interaction on an 84-by-84 relative-coordinate block, with the hopping part semi-infinite. It treats extended two-triplon excitations and neutron matrix elements directly; convergence near the phase edge or errors from truncating the expansion need independent control. |
| Dynamical DMRG | Wang et al. [2, Fig. 1] compute zero-temperature spectral functions on a 16-by-6 cylinder (96 spins). Their 2024 arXiv version reports a nearly flat triplet band and gap near 0.458 J_D. This is neither a full torus simulation nor a certified 0.05-error band integral. |
| Finite-temperature MPS/METTS | [2, Figs. 1-3] include complex-time 16-by-6 and real-time 16-by-4 calculations. The latter study resolves even secondary peaks; its cumulative comparison uses a fixed-momentum calculation versus momentum-integrated powder data. The companion [9, Secs. III-IV] reports a 2000 maximal bond dimension in the 16-by-4 real-time examples and convergence difficulty for width 6 at finite T. A 16-site ED check uses cutoff 1e-6 without a bond-dimension cap. Complex-time continuation is a different accuracy problem, not a T=0 quantum speedup baseline. |
| Field-dependent MPS | [3, Methods, MPS Calculations] uses 20-by-4 cylinders and two-site TDVP, max bond dimension 600, step 0.16/J_D, with width-6 checks at selected fields. Explicitly includes DM and field; not interchangeable with the isotropic zero-temperature benchmark. |
| Matrix-free Krylov, Chebyshev, linked-cluster and excitation truncation | Exact product and exact local moments make these serious competitors. See the bound and commutator identity in PROOF.md. A finite number of triplons has polynomial-sized representation at fixed excitation count, but there is no certified truncation order for the proposed response error here. The generic 2^N sparse-vector method is a small-system control, not the strongest large-system baseline. |

No matched end-to-end classical wall time at this exact output, error,
momentum, boundary and Hamiltonian was established in these sources.
There is no basis for extrapolating an exponential classical cost from
vector size, or claiming a crossover because ED runs out of memory.
The useful future benchmark would compare a single filtered spectral
weight against the best direct classical evaluation of that same weight,
including measured errors and, where appropriate, reuse of intermediate
moments. Comparing against reconstruction of an entire classical spectrum
would change the question.

## 4. A costed ideal quantum route, not a hardware result

The exact preparation from PROOF.md removes generic ground preparation
from a zero-temperature calculation in the proved domain. For the
material parameters below it is *conditional* on a floor proof that we
do not have, and the actual anisotropic Hamiltonian is not block-encoded.
Being able to prepare an exact excited eigenstate of the Hamiltonian would
not fix that problem. The following cost is for the ideal isotropic model.

Spectral sampling is prior art: Sels and Demler [10] measure response
frequencies through phase estimation, including a zero-temperature
extension. We use the one-state zero-temperature version here, with an
explicit block encoding of K=H-E0 I. Low and Chuang [11] give the
qubitization construction. For spin 1/2, s_a . s_b = Swap_ab/2-I/4.
For positive bonds let W_b=sum_b J_b and write

    K = sum_b (J_b/2) Swap_b - (W_b/4 + E0) I,
    alpha = W_b/2 + |W_b/4+E0|.

Prepare an address register with amplitudes proportional to square roots
of the absolute coefficients, and implement the addressed signed swap or
signed identity. Then <0|PREPARE^dagger SELECT PREPARE|0>=K/alpha.
The signed SELECT is a Hermitian involution. Reflecting about the prepared
address state makes a walk with eigenphases +/- arccos(E/alpha) on each
energy eigenspace; taking the cosine maps both phases back to E. QPE
therefore samples the spectral measure of the probe in the perfect
preparation and infinite-resolution limit. This does not require two
system copies because the initial energy E0 is given.

### Transparent example at the 96-spin scale

Take a complete orthogonal-dimer 16-by-6 *periodic torus*, so there are
48 diagonal dimer bonds and 192 inter-dimer square bonds. This is not the
published open-longitudinal cylinder. Round the Fogh model scale to 7.02
meV and use exactly 0.63 of it for the weaker bond only for sizing. Then

    J_D=7.02 meV, J=4.4226 meV,
    W_b=48(7.02)+192(4.4226)=1186.0992 meV,
    E0=-252.72 meV, W_b/4+E0=43.8048 meV,
    alpha=636.8544 meV.

With 240 bond terms and one identity address, a direct binary LCU uses
8 address qubits. Even the simple SELECT must route and control these
operations; an unspecialized implementation can enumerate addresses and
perform a controlled swap for each bond per SELECT. The two preparations,
reflection, selection, their controls and scratch registers are not
elementary gates and are not free. Geometry-aware indexing could reduce
the lookup overhead. No compilation or resource savings from such indexing
have been established.

For M=2^m phase bins, if an eigenphase is theta (in turns) and output is
k, the ideal QPE distribution is

    p(k|theta) = |sum_(l=0)^(M-1) exp(2 pi i l(theta-k/M))/M|^2.

Let D be the circular distance between k and M theta in bin units,
0<=D<=M/2. The geometric-series formula and sin(pi D/M)>=2D/M give
p(k|theta)<=1/(4D^2) for D>0. At most two bins occur in each unit distance
interval. For integer r>=2, summing the tail and bounding by an integral
gives P(D>=r)<=1/[2(r-1)]. The cos map gives energy error <=2 pi alpha D/M.

Thus M=131072 (17 phase qubits) suffices for energy error <=0.1 meV with
probability at least 3/4 in one ideal sample, since 6 pi alpha/M<0.1 meV.
This entails M-1=131071 controlled walk applications for the standard
powers-of-two circuit. The register count for this circuit is 96+8+17=121
logical qubits before preparation/routing scratch. This is not a precision
guarantee for a band weight: phase tails and repeated sampling matter.

### An explicit complete ideal error budget for a smooth band

Let f(E) be zero outside [3.9,7.1] meV, one on [4,7] meV, and linear
on each 0.1 meV shoulder. It has 0<=f<=1 and Lipschitz constant 10/meV.
The desired result is F=<psi,f(K)psi>. It avoids an unproved spectral
margin at the band edges. Summing the preceding QPE tail probabilities
also gives expectation D <= 2.5+0.5 log(M/2) for integer M>=4. To see
this, integrate the tail probability up to M/2, use the trivial bound of
one up to 2, then the harmonic-series bound on successive unit intervals.
The resulting uniform bias is

    |E[f(alpha cos(2 pi k/M))] - F|
      <= (10/meV)(2 pi alpha/M)(2.5 + 0.5 log(M/2)).

At M=2^25 this is less than 0.015: the parenthesis is <11, alpha<637 meV
and 20 pi alpha (11)/2^25 <0.015. The bound holds eigenstate by eigenstate
and hence for a spectral mixture. For independent bounded samples,
Hoeffding with 2050 samples gives sampling error 0.03 at failure probability
at most 2 exp(-2(2050)(0.03)^2)<0.05. Allocate the remaining 0.005 to
implementation bias, e.g. by requiring total variation error per sample
<=0.005 including initial state, lookup/rotation precision, walk errors,
readout and the classical evaluation of f. A sufficient implementation
condition from telescoping is to bound the initial preparation and QFT
error plus (M-1) times the controlled-walk error and readout errors within
that budget (using compatible trace/operator-norm bounds). This is a
specification, not compiled or verified fidelity. In this illustrative
recipe there are

    96+8+25 = 129 logical register qubits, before workspace,
    2050(2^25-1) = 68,786,583,550 controlled walk calls.

State preparation is repeated per shot, QFT uses O(m^2) elementary
logical gates, and loss of independence or correlated device error would
need its own analysis. This is one conservative sufficient QPE recipe,
not a lower bound, optimum algorithm or prediction of actual hardware.
It is intentionally reported to expose rather than conceal the precision
and readout workload. Optimized bounded polynomial filtering, direct
Fourier kernels and amplitude estimation may materially reduce it. A
coherent amplitude-estimation approach would need an actual approximate
filter oracle, its inverse, reflections, control costs and a new error
budget; merely writing O(1/epsilon) for its query count is not a resource
estimate for the whole task.

### Crossover test

For this direct circuit, even the deliberately optimistic illustrative
rate of a million *complete controlled walk applications* per second
would yield about 19.1 hours for that conservative band-weight recipe.
This is a hypothetical rate, not a demonstrated or predicted machine
throughput. A full walk is many operations, not one surface-code cycle.
For context, resource analyses such as [12] assume physical parameters
including a microsecond surface-code cycle and distillation resources;
the quoted times for chemistry circuits do not transfer to this walk.
No error-correction code distance, routing, logical synthesis count,
factory count, physical footprint or gate schedule has been established
for this example. There is no claim these resources will be available
by Phase 3. More efficient algorithms may improve the cost radically;
these figures do not exclude them or establish a quantum lower bound.

For an actual crossover, let Q be the count in a *validated* quantum
estimator and nu its realized full-call throughput. Including all other
overheads T_other on the same allocated hardware, require

    T_quantum = Q/nu + T_other < T_classical

at matched tolerance, confidence, spatial geometry, temperature and
output, across a useful size range. If T_classical<=T_other no positive
nu suffices; otherwise nu>Q/(T_classical-T_other). Neither the required
matched classical time nor achievable nu is established. A hypothetical
rate, query complexity or a small CPU/GPU result would not by itself
meet the registered gate. No credible crossover is established, and no
GPU replay is justified on that basis.

## 5. Industry relevance and a narrowly defensible next question

NSF's official Phase 1 rubric [13] concerns a consequential problem in
energy, biotechnology or finance and a benchmarked algorithm with a
hardware implementation plan. The challenge describes materials design
among possible applications and requires actual workflow overheads to be
accounted for [14]. I found no supported BP/SLB or other energy-industry
decision depending on the 4-7 meV response of this specific magnet. It is
a useful condensed-matter research system, not yet a justified industrial
deliverable. Phase 1 does not require a quantum hardware run; that does
not waive the benchmark and applicability requirements.

If this direction is revisited, the mathematical requirement before any
test is substantially sharper than adopting QPE: establish a finite-cluster
operator decomposition reaching an actual parameter interval around 0.63
with a uniform positive spectral bound, or otherwise certify a correct
ground-state preparation for the matched model including relevant DM.
This has clear prior art in [4,5] and is not assumed feasible. Then identify
an industry-supported observable whose uncertainty affects an actual
decision. Finally derive a compact, certified low-energy response filter
that improves resource estimates against classical CUT, MPS and linked
moments. The same structure that improves a quantum filter can improve
those classical methods; fair comparison must give both sides access to it.

At present I would not spend time on another spectrum, larger ring, or
GPU run. Nor would I change the material or weaken its couplings inside
this registration after seeing the gate failure. A later follow-up would
require a new prospective registration and review. The three registered
preconditions are conjunctive; one proof pass is not a study-wide pass.

## Primary sources and access record

1. B. S. Shastry and B. Sutherland, *Exact ground state of a quantum
   mechanical antiferromagnet*, Physica B+C 108 (1981), 1069-1070,
   [author PDF](https://physics.ucsc.edu/~sriram/papers/paper_19.pdf).
   Original triangle construction; the signed-edge inequality is derived
   independently above.
2. Z. Wang, P. McClarty, D. Dankova, A. Honecker, A. Wietek,
   *Anomalous thermal broadening in the Shastry-Sutherland model and
   SrCu2(BO3)2*, [arXiv:2405.18475v1](https://arxiv.org/abs/2405.18475v1),
   Eq. (1), Figs. 1-3, material and METTS sections. Numerical statements
   in this note pin the accessible arXiv version, not an assumed identical
   publisher revision.
3. E. Fogh et al., *Field-induced bound-state condensation and spin-nematic
   phase in SrCu2(BO3)2 revealed by neutron scattering up to 25.9 T*,
   Nature Communications 15, 442 (2024), [full publisher PDF in institutional
   repository](https://juser.fz-juelich.de/record/1033676/files/2024-Fogh-NatureComm.15.442.pdf),
   Methods p. 8 and data availability.
4. U. Loew and E. Mueller-Hartmann, *Exact bounds on the critical frustration
   in the Shastry-Sutherland Model*, [arXiv:cond-mat/0104385](https://arxiv.org/abs/cond-mat/0104385),
   Sec. II, Eq. (3), Fig. 3. Numerical cluster estimates distinguished
   from the exact local decomposition.
5. Public exact-cluster certificate record, [Certify Part R](https://doi.org/10.5281/zenodo.24807564),
   Dec. 4, 2026; [repository overview](https://github.com/05oz/certify/tree/main/ssm).
   Reported bound only; implementation/certificates not replayed.
6. N. Aso et al., *High Energy-Resolution Inelastic Neutron Scattering
   Experiments on Triplet Bound State Excitations in SrCu2(BO3)2*,
   JPSJ 74 (2005), 2189-2192, [DOI](https://doi.org/10.1143/JPSJ.74.2189),
   [full article](https://www.ehcc.kyoto-u.ac.jp/eh10/wp/wp-content/uploads/2023/02/094SCBOneutronAso_JPSJ.pdf).
   Figs. 1-3 and instrument description.
7. Fogh et al., [experimental/numerical data record](https://zenodo.org/records/8434526).
   Record indexed and cited in [3]; files not downloaded or verified.
8. C. Knetter and G. S. Uhrig, *Dynamic Structure Factor of the Two-Dimensional
   Shastry-Sutherland Model*, Phys. Rev. Lett. 92 (2004), 027204,
   [arXiv:cond-mat/0309408v2](https://arxiv.org/abs/cond-mat/0309408v2), p. 2.
9. Z. Wang et al., *Spectroscopy and complex-time correlations using
   minimally entangled typical thermal states*,
   [arXiv:2405.18484](https://arxiv.org/abs/2405.18484), Secs. III-IV,
   Figs. 4 and 6, Appendix B.
10. D. Sels and E. Demler, *Quantum generative model for sampling many-body
    spectral functions*, [arXiv:1910.14213](https://arxiv.org/abs/1910.14213),
    Eqs. (5)-(10) and final temperature discussion.
11. G. H. Low and I. L. Chuang, *Hamiltonian Simulation by Qubitization*,
    [arXiv:1610.06546](https://arxiv.org/abs/1610.06546). The walk and
    resource sizing here specialize established methods.
12. J. J. Goings et al.,
    *Reliably assessing the electronic structure of cytochrome P450 on
    today's classical computers and tomorrow's quantum computers*,
    [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9499570/), resource
    estimation section. Cited for fault-tolerant accounting assumptions,
    not for a transferable throughput prediction.
13. NSF, [Quantum+X How It Works](https://www.nsf.gov/funding/initiatives/grand-research-challenges/quantum-x/how-it-works),
    Phase 1 evaluation criteria.
14. NSF, [Challenge Phases](https://www.nsf.gov/funding/initiatives/grand-research-challenges/quantum-x/phases)
    and [About the Challenge](https://www.nsf.gov/funding/initiatives/grand-research-challenges/quantum-x/about).
