# Certified-overlap hybrid quantum energy estimation: bounded local feasibility study

December 22, 2026. Prospective new direction after the exact-floor study
`6b34cde1`, not a reopening of the stopped generic screening experiments.
Goal: assess a provable preparation guarantee for a real quantum
eigenvalue algorithm and test its local GPU simulation against strong
classical ground-energy alternatives. Hardware inventory only before
registration: laptop RTX 5070, 8151 MiB, CuPy 13.6.0 reports CUDA device.
No cloud, paid services, quantum hardware or new Helike physics run.
No outcomes or threshold tuning before registration and source freeze.

NSF Quantum+X Phase 1 requires a novel quantum algorithm, a practical
industry application, meaningful quantified improvement against best
classical alternatives, and an eventual quantum hardware roadmap
(https://www.nsf.gov/funding/initiatives/grand-research-challenges/quantum-x/phases).
This is a finite controlled model study, not a qualified application
or claim of novelty/quantum advantage. Effective spin models of strongly
correlated materials and polynuclear catalysts are a real motivation
(https://www.nature.com/articles/s41567-024-02738-z), but these instances
are synthetic, not identified industrial material parameters. A local
GPU simulator is classical; its runtime is not quantum hardware time.

## Model and analytic overlap gate (before any new benchmarks)

Take an open 2-by-L square grid of dimer sites (L=2,3,4), with two
spin-1/2 sites per dimer, hence n=8,12,16. Let O_ab=sigma_a dot sigma_b
and T_i=(sigma_(2i)+sigma_(2i+1))/2. The reference Hamiltonian is

    H0=sum_i O_(2i,2i+1) + beta sum_(i,j) sum_(a in i,b in j) O_ab,
    beta=1/8.

The sum is over horizontal and vertical nearest-neighbor dimer-grid edges.
All four cross-dimer bonds are present. This is H0=sum intra +4 beta
sum T_i dot T_j. Let d be number of dimers, E0=-3d, Omega the product
of two-spin singlets, and z the maximum degree of the dimer graph.
Each T_i^2 is conserved by H0; a triplet costs 4 in the intra term and an
edge connecting active triplets has 4 beta T_i dot T_j>=-8 beta I.
Counting at most z r/2 active edges for r triplets yields

    H0-E0 >= g N_trip,   g=4-4 beta z>0.

Hence Omega is the unique ground state, all orthogonal states are at
least E0+g, and within global total spin 0 orthogonal states are at
least E0+2g (one triplet has spin 1). This is an all-size operator
proof, not an eigenspectrum or a claim of new general perturbation theory.

Deform H=H0+V with one signed cross bond epsilon_e O_ab per dimer edge.
Each different edge acting on Omega creates orthogonal two-triplet
location sectors; prove exact mean <Omega,V Omega>=0 and squared
residual r2=3 sum_e epsilon_e^2. The elementary norm bound is
b=3 sum_e |epsilon_e|. The full symmetry is still SU(2). If b<g,
the global ground state lies uniquely in total spin 0: residual mean
E0 provides an upper, and all non-singlets have floor >=E0+g-b>E0;
the second singlet floor >=E0+2g-b by min-max. Set D=2g-b>0.
Resolve Omega in the spectral decomposition of H restricted to S=0;
all excited squared energy differences from E0 are at least D^2. Thus

    p=|<Omega,psi_ground>|^2 >= 1-r2/D^2.

Use the exact Temple inequality (or direct spectral proof)
E0-r2/D <= E_ground <= E0, valid under the above separation. Record
fractions, refuse the global claim if b>=g, and do not claim a useful
overlap when the bound is nonpositive. A positive conditional singlet
bound for b<2g alone does not certify global spin. The bound is derived
without ground-state diagonalization, and its conservatism for fixed
perturbations as the norm budget grows must be explicitly reported.
Reference for the underlying quantum-filter overlap dependency:
Lin and Tong, https://arxiv.org/abs/2002.12508 and
https://arxiv.org/abs/1910.14596 . No novelty claim for these results.

## Frozen instances and controls

For each L use row-major dimer indices and lexicographically sorted
undirected grid edges. From one `random.Random(2026122219)` stream, draw
one endpoint bit (0 or 1) in each dimer and sign from [-1,+1] for each
edge (three calls in that order). Reuse this template at two strengths:
certifiable weak epsilon magnitude g/(4 e) where e is edge count,
so b=3g/4, and fixed stress magnitude 1/4. Total 6 new cases; no redraw.
No truth access in choosing geometry, preparation, alpha, phase bits or
analytical flags. First archive the exact proof, assumptions and rational
bound receipts. Controls: exact dimer seed norm/action at H0, exact
residual squared from rational swap arithmetic on all six cases, a
planted change to epsilon detected by the residual check, refusal at
b>=g, and a no-overlap seed with an unseen lower eigenvalue (do not
turn failure to observe it into an exclusion). Independent verifier
checks math and stored data. No benchmarks may proceed unless controls
and proof-level gates pass.

## Quantum algorithm and GPU implementation

Let W=sum all final bond weights, E0=-3d and K=H-E0 I.
Use a standard linear-combination-of-unitaries block encoding:

    K=2 sum_ab J_ab Swap_ab -(W+E0) I,
    alpha=2 sum_ab |J_ab|+|W+E0|,
    SELECT applies signed swaps or signed identity,
    PREPARE amplitudes sqrt(|coefficient|/alpha).

For the qubiterate U=(2|G><G|-I) SELECT, the signal-block eigenphases
encode cos(theta)=K/alpha. Its projected k-th moment on Omega equals
<Omega,T_k(K/alpha) Omega> by the two-dimensional qubitization invariant
subspace (Chebyshev polynomial T_k); treat endpoints by continuity.
Primary GPU simulation uses this exact signal-space recurrence in
fixed magnetization, not exact diagonalization or a fictitious quantum
hardware execution. Independently implement explicit ancilla-select/
reflection walk at the first n=8 weak case, first 16 moments, compare to
the recurrence in double precision. Simulate ideal standard phase
estimation (QPE) probability distribution by the exact Fejer-kernel
Fourier identity from g_k=<seed,T_k(K/alpha)seed>, k=0..M-1:

    p_j = FFT_j(w)/M^2,
    w_0=M g_0, w_k=(M-k)g_k+k g_(M-k), 1<=k<M.

Both phase signs encode the same energy E_j=E0+alpha cos(2 pi j/M).
For a true eigenphase the probability of grid-distance >=3 is at most
1/4, by |sin(pi distance/M)|>=2 distance/M for circular distance<=M/2
and summing 1/(4 distance^2). Thus single-shot probability of energy
within delta is at least 3p/4 for a seed with squared ground overlap p,
provided M>=6 pi alpha/delta. Declare delta=0.025 in Pauli energy units
(absolute, not per site); choose M as the next power of two with this
property, cap M at 65536 and refuse an over-budget case. Use 101 QPE
shots, fixed random seed 2026122220 + case index per arm, median energy
as the estimate. For certifiable p>2/3, bound median failure by the exact
binomial tail for i.i.d. draws with per-shot success >=3p/4. Record
actual distribution, probabilities and median before truth inspection,
validate normalization/nonnegativity to numerical tolerance, and
report numerical errors rather than calling ideal theory a GPU proof.

Compare geometrically prepared Omega vs deterministic Neel bit seed
(one down at the first site of each dimer) with identical Hamiltonian,
phase bits and 101 shots. Give both seeds to classical comparators too.
Report observed ground overlap squared, measured probability of meeting
delta against independent numerical truth, hypothetical QPE shot counts
for at least one in-tolerance result with 99% probability (diagnostic,
not an operational estimator), and actual quantum block-encoding calls
(M-1 per coherent QPE shot), signal qubits n, ancilla ceil(log2 LCU
terms), phase-register log2 M. SELECT, PREPARE and reflection cost counts
are a logical description, not a hardware fault-tolerant estimate.
No claim that a smaller simulated shot count beats classical methods.

## Matched classical baselines and stop

Same Hamiltonian, ground energy target and delta. Direct sparse
Lanczos/ARPACK SciPy on exact M_z=0 sector, both standard seeded random
and same dimer seed; CuPy GPU sparse Lanczos for same sector, including
transfer/setup and synchronize. Independent tensor-network competitor:
local open-source quimb 1.16.0 DMRG2 with the exact Pauli MPO, same dimer
initial MPS and bond dimensions 16,32,64,128, convergence target 1e-8,
max 8 sweeps. Allow free package download into isolated local target,
not paid/cloud services. Verify MPO against independently assembled
matrix at n=8, use actual converged variational energy, record refusal
or unavailable dependency rather than silently omit. Also report no-iteration
exact seed/Temple interval (if wide, not a solution). Use strongest
successful local baseline for runtime comparison, exact same problem
and accuracy. Numerical ground references use converged full M_z=0
sparse solve with residual check (even n includes all spin sectors),
independently dense at n=8; record solver agreement and spin residual.
No claim of strongest possible classical methods at industrial scales.

Each GPU simulation up to 120 seconds (synchronize every 256 moments),
no retry; six cases max, DMRG per case up to 60 seconds via subprocess,
no redraw or extensive sweeps; stop at 20 minutes combined execution,
write partial/refusal receipts. No new research after this bounded run.
If unavailable CUDA, fail GPU gate and do not relabel CPU as GPU.

Primary mathematical gate: all 3 weak inputs have exact global ground
spin and p>=0.9, independently verified, measured overlap >= lower bound
and 101-shot theorem failure probability <=0.01; all 3 stress cases
correctly refuse or report conditional-only global guarantees when
b>=g. Primary GPU gate: explicit walk/Fejer checks, all 3 weak estimates
within delta, and matched comparator success. Secondary seed effect:
quantify p and QPE shot reduction, errors on stress, no adaptive tuning.
Runtime gate: measured GPU hybrid simulator wall time INCLUDING analytic
check, setup, recurrence and readout must beat the fastest successful
classical comparator on at least two of three weak cases. Report failures
plainly. Even passing cannot establish quantum hardware advantage.
Quantum+X submission gate remains unmet absent a practical industry
instance, credible logical/physical resource comparison against strong
classical methods at the relevant scale, and verified novel algorithmic
mechanism. This study can identify or reject a preparation route; no
automatic application or new research. Archive all data, source, proofs,
timings, raw distributions/moments, validation and checksums.
