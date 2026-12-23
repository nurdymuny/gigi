# A Certified Start Is Not Yet a Quantum Advantage

## Local GPU feasibility of symmetry-guided phase estimation

December 22, 2026. Registration `41152df9`, after incorporating the
independent period-three review already pushed to this branch. Exact
proof and executable comparators frozen at `efd0f0bb`, before any new
instance calculation. Local CPU and RTX 5070 laptop GPU only. This
study addresses preparation and energy estimation, not another generic
moment/RDM spectral survey.

### 1. Question, problem and competition criteria

The near-term goal is a defensible hybrid quantum algorithm concept
for a hard problem rather than a classical solver with quantum
terminology. The NSF Quantum+X Phase 1 requirements include a novel
quantum algorithm, a practical industry application, a meaningful
quantified performance improvement against strong classical alternatives,
and a hardware-resource roadmap. The present test is controlled
feasibility on synthetic exchange Hamiltonians, not a material-specific
industry application or a quantum hardware benchmark. Effective spin
Hamiltonians have applications to correlated materials and catalysis;
the current parameters are not fitted material data.

The exact-floor programme suggests starting from a structurally known
eigenstate and perturbing it, rather than asking a quantum routine to
discover a useful starting state by chance. Here I ask whether a
product of dimer singlets gives a proved overlap with the ground state
of a perturbed, interacting lattice, and whether its phase-estimation
signal delivers a measurable advantage against matched competitors.

### 2. What is proved before simulation

On an open two-by-L grid of dimer sites, take Pauli-dot coupling one
inside each dimer and beta=1/8 on each of the four spin bonds between
adjacent dimers. The product Omega of intra-dimer singlets is an exact
unique ground state of the reference H0, with energy E0=-3d for d
dimers. The total dimer spin operator T_i vanishes on a singlet. The
cross exchange is 4 beta T_i dot T_j, so the number of triplet dimers
is conserved. A sector with r triplets and graph maximum degree z
obeys the operator lower bound

    H0-E0 >= (4-4 beta z) r = g r.

In the total spin zero sector one isolated triplet is impossible, so
the second singlet energy is at least E0+2g.

Perturb one cross bond per grid edge with signed coefficient epsilon_e.
Each bond acting on Omega creates the two-triplet location sector of
its endpoints. Different edge terms generate orthogonal sectors, and
O_e^2=3I-2O_e with zero initial mean, giving the exact residual

    <Omega,H Omega> = E0,
    ||(H-E0)Omega||^2 = r2 = 3 sum_e epsilon_e^2.

With b=3 sum_e |epsilon_e|, if b<g then the ground remains a unique
global singlet, and D=2g-b is a lower bound on the distance of all
other singlet eigenvalues above E0. Expanding Omega in the singlet
spectral basis establishes

    |<Omega,psi_ground>|^2 >= 1-r2/D^2,
    E0-r2/D <= E_ground <= E0.

The last statement is Temple's inequality with an explicit spectral
separation bound. The full derivation, including the conditional and
refusal cases, is in `PROOF.md`. No numerical ground value enters these
sentences. Qubitization and perturbation identities themselves are
established methods; the exact overlap budget in this geometry is the
constructive mathematical preparation test.

### 3. A limitation of the proved preparation regime

The weak registration chooses epsilon magnitude g/(4e), where e is
the number of dimer-graph edges. Therefore b=3g/4, D=5g/4 and
r2=3g^2/(16e), which simplify the overlap and Temple width exactly:

    p >= 1-3/(25e),
    E0-E_ground <= 3g/(20e).

This is good preparation evidence but also exposes the scaling trap.
Increasing size in the certified weak regime drives the perturbation
per edge to zero, and for any fixed absolute energy tolerance the
classical Temple interval alone eventually answers the energy query.
The high-overlap formula cannot by itself establish a scalable quantum
ground-energy advantage. Conversely, for fixed nonvanishing epsilon,
the norm bound grows with edge count and need not certify anything.
This is why the registered stress cases keep epsilon=1/4 and explicitly
test the certificate's refusal rather than silently retuning the model.

### 4. Actual quantum-algorithm simulation

The algorithm is standard linear combination of unitaries block
encoding and qubitization followed by phase estimation, with the
certified dimer preparation supplied as input. For K=H-E0 I,

    K=2 sum_e J_e Swap_e - (sum_e J_e+E0) I,
    alpha=2 sum_e |J_e|+|sum_e J_e+E0|.

A signed SELECT and prepared ancilla state produce a Hermitian
block encoding K/alpha. The reflection times SELECT has eigenphases
whose cosine is the normalized shifted energy. Its projected k-step
signal is T_k(K/alpha), the Chebyshev polynomial, so the GPU computes
that signal by its exact mathematical sparse recurrence in the
magnetization sector. The QPE probabilities follow from the Fejer
Fourier identity on the recorded moments. The study explicitly
simulates the ancilla-index SELECT and reflection for the first small
case as an independent signal check. There is no time-step/Trotter
truncation. The GPU arithmetic is numerical, independently audited;
the mathematical ideal circuit is not a quantum device execution.

For grid register M and squared ground overlap p, the ideal probability
of energy within absolute delta is at least 3p/4 when M>=6 pi alpha/delta.
For the 101 independent shots a binomial lower-tail gives an ideal
median failure upper bound. Both seed arms use the same Hamiltonian,
register and number of shots. An unsuccessful computational seed is
not used to infer absence of a lower eigenvalue. The repeated-sample
success calculation relative to known truth is a diagnostic; it is not
an oracle a practical quantum algorithm has access to. No amplitude
amplification or separate ground-state filtration mechanism is claimed
as implemented in this study.

### 5. Frozen results

Six synthetic cases, 8,12,16 physical spins each at weak and fixed
stress strength. The weak preparation theorem passes on all three
before any new solver call. The fixed stress inputs violate b<g: there
is a conditional singlet overlap bound 11/12 for the 8-spin case, but
the global claim is withheld there; at the other two even the stated
conditional bound is unavailable. All six ultimately have a numerical
ground singlet and a high observed dimer-seed overlap. These stress
observations do not turn into an extrapolated guarantee.

| Case | Certified global squared overlap lower | Observed dimer p | Observed Neel p | QPE median error (dimer) |
|---|---:|---:|---:|---:|
| 8 weak | 0.970000 | 0.990376 | 0.061682 | 0.0009413 |
| 8 stress | refused | 0.982207 | 0.060982 | 0.0008802 |
| 12 weak | 0.982857 | 0.996611 | 0.015139 | 0.0024495 |
| 12 stress | refused | 0.973923 | 0.013878 | 0.0006019 |
| 16 weak | 0.988000 | 0.997630 | 0.003755 | 0.0025334 |
| 16 stress | refused | 0.963869 | 0.003201 | 0.0025601 |

All six dimer medians are within the registered absolute 0.025 energy
tolerance. None of the Neel medians is within tolerance. The exact
rational bound on median failure probability for the three weak cases
is <=6.096e-7, <=1.829e-7 and <=1.106e-7 respectively (rounded upward).
This bound is for ideal independently sampled QPE, not noisy hardware.
The explicit selected-unitary/reflection check of the first 16 moments
on the 8-spin weak input agrees to maximum absolute error 1.8874e-15.

Diagnostic probability of one energy readout within tolerance:

| Case | Dimer probability | Neel probability | Shot count Dimer / Neel for at least one hit with 99% probability |
|---|---:|---:|---:|
| 8 weak | 0.981260 | 0.061115 | 2 / 74 |
| 8 stress | 0.974445 | 0.060501 | 2 / 74 |
| 12 weak | 0.956807 | 0.014534 | 2 / 315 |
| 12 stress | 0.969141 | 0.013810 | 2 / 332 |
| 16 weak | 0.950412 | 0.003577 | 2 / 1285 |
| 16 stress | 0.914523 | 0.003037 | 2 / 1515 |

This is a useful seed comparison. It does not say that one can
recognize the accurate outcome without a reference, that two shots
replace the registered 101-shot median, that the competitor must use
a Neel seed, or that this seed beats classical ground-energy algorithms.
The classical solvers also receive the dimer seed (and sparse solvers
also receive the Neel seed). No information is withheld from them.

### 6. Strong classical comparison and resource implications

Times in seconds, one observed pass on this laptop; no scale extrapolation.
Hybrid totals charge the exact case-level analytic check, CSR assembly,
device transfer/setup, dimer recurrence and phase readout. CPU and GPU
Lanczos timings charge CSR assembly, and GPU transfer is included. DMRG
totals include its subprocess startup, MPO and local sweeps; first-call
library/JIT cold start is included. Archive writes are separately timed.
The first GPU simulation includes approximately 14.4 seconds of setup;
subtracting even this entire cold/setup part would not beat the
millisecond classical solve. No need to dispute the comparison on that
basis.

| Case | Hybrid GPU seconds | Fastest successful local classical, including setup | DMRG seconds | DMRG error |
|---|---:|---:|---:|---:|
| 8 weak | 28.808 | 0.00317 (CPU dimer) | 59.04 | 1.60e-14 |
| 8 stress | 10.429 | 0.00162 (CPU dimer) | 6.06 | 8.88e-15 |
| 12 weak | 27.670 | 0.00552 (CPU Neel) | 6.98 | 1.07e-14 |
| 12 stress | 25.406 | 0.00662 (CPU dimer) | 8.67 | 6.39e-14 |
| 16 weak | 27.456 | 0.09017 (CPU dimer) | 4.64 | 0.00657 |
| 16 stress | 19.870 | 0.05192 (GPU dimer) | 12.39 | 9.89e-7 |

The six quimb DMRG2 calls used the same exact Pauli MPO (dense MPO
comparison at n=8 has zero entrywise error) and the dimer MPS, with
the frozen sweep cap and bond-dimension schedule. Each was within the
registered application tolerance. Five reported convergence; the
16-spin stress run did not reach its solver stopping tolerance in eight
sweeps. The 16-spin weak run did report convergence but stopped at
a variational local plateau about 0.00657 above the reference, still
within 0.025 and explicitly not claimed equal to the ground state.
Sparse CPU/GPU comparators were much faster and matched the ground
reference to numerical residual tolerances. Complete per-seed costs
and statuses are retained. These are strong local finite-model controls,
not a proof that no better classical technique exists at larger scales.

On the three weak cases the combined hybrid time is 83.934 seconds
versus 0.09887 seconds summed across each case's fastest successful
classical solver. The individual hybrid/classical ratios are about
9081, 5010, and 304. No weak case reached the runtime gate. Moreover
on the 16-spin weak case the analytically certified Temple midpoint
already gives absolute error at most 0.01875<0.025, without any phase
estimation or diagonalization. Its observed error is 0.002075.

Quantum logical resource description (not an estimated hardware
runtime or fault-tolerant gate budget): the three sizes use 21,35,49
LCU terms, respectively, and phase registers of 14,15,15 bits. The
system, LCU index, and phase register alone total 27,33,37 logical
qubits excluding work ancillas. Controlled walk applications per
shot are 16383,32767,32767, hence 1,654,683; 3,309,467; 3,309,467
for the registered 101 shots. PREPARE/SELECT synthesis and fault
tolerance would add costs not included here. The exact-state seed is
low-depth (one singlet per pair), and phase estimation is an established
algorithm, so this experiment has not identified a new quantum algorithm
with an end-to-end advantage. Simulating on classical CUDA cannot
certify a future hardware performance advantage or impossibility.

### 7. Gates, verification and stop rule

- Mathematical preparation gate: PASS, with exact rational proof and all
  six planted/model input checks. Weak ground overlaps exceed the proved
  lower bounds; stress global claims are all withheld.
- GPU algorithm gate: PASS on the registered accuracy and explicit-walk
  checks. Dimer QPE meets delta in all six cases (three weak are the
  primary gate). The proof-based failure bounds are ideal-circuit only.
- Classical runtime gate: FAIL, zero of the three weak cases beat the
  strongest successful local comparator.
- Quantum+X competition readiness: FAIL. There is no real industry
  instance, verified novel quantum algorithm, or credible end-to-end
  resource advantage over the matched classical alternatives. Neither
  the mathematical proof nor the observed seed improvement is a
  substitute for those obligations.

Independent `verify.py` reconstructs the frozen draw and Pauli matrices
by a separate scatter implementation, checks exact rational preparation
budgets and actual H0/residual action, reruns numerical ground reference
independently, and reconstructs phase distributions from the raw stored
moments. It checks dense eigenphase probabilities at both 8-spin cases,
first 16 moments at every instance, fixed-seed 101 draws and aggregate
ledgers. It completed successfully for six cases and six certificates,
with six successful DMRG energy comparisons. The independent numerical
checks are not exact spectral proof; the preparation theorem is analytic.
Result SHA-256:
`0689c0512cef42754d6076fb33b3f514dffde43dc2fe6b681e5f69bb898578c3`.

The controlled execution phase completed in 348.37 seconds with no
proposal retries or cloud spending. The source, case inputs, proof,
pretruth outputs, exact rational preparation receipts, raw GPU
moment/probability/sample arrays, classical solver outputs, evidence
checks and verification receipt are pinned by `SHA256SUMS`. The
pretruth ledgers demonstrate that the reference ground energy was not
consulted in the phase readout. The quimb package was downloaded and
installed locally in an isolated dependency directory, not a paid or
remote compute service. The run used quimb 1.16.0 and CuPy 13.6.0 with
the local RTX 5070 device. `python manifest.py` checks the archived bytes;
`python verify.py` runs the independent replay on a scratch checkout.
`python run.py` launches the experiment and must not overwrite original
records; a `QUIMB_TARGET` environment variable points to the isolated
quimb dependency directory. No new runs follow automatically.

**Recommendation:** stop this specific approach as an entry candidate.
The proved overlap is real and useful, but its weak-coupling scaling
makes the same energy query asymptotically trivial at fixed tolerance;
the fixed-strength controls lack the promised global guarantee. Overlap
guarantees at fixed physical couplings with a nontrivial scalable state
preparation, a material-specific benchmark and a resource advantage
over contemporary tensor-network methods would amount to a different
algorithmic hypothesis, not a minor extension of this run. Do not
commit more time or promise a prize based on these results.

### 8. Primary references

- NSF Quantum+X, Phase 1 criteria:
  https://www.nsf.gov/funding/initiatives/grand-research-challenges/quantum-x/phases
- Lin and Tong, *Near-optimal ground state preparation*,
  https://arxiv.org/abs/2002.12508; *Optimal polynomial based quantum
  eigenstate filtering*, https://arxiv.org/abs/1910.14596.
- Low and Chuang, *Hamiltonian Simulation by Qubitization*,
  https://arxiv.org/abs/1610.06546.
- *Programmable simulations of molecules and materials with
  reconfigurable quantum processors*, Nature Physics (2025),
  https://www.nature.com/articles/s41567-024-02738-z. Motivation for
  effective spin Hamiltonians, not a prior benchmark reproduction here.
- *Evaluating the evidence for exponential quantum advantage in
  ground-state quantum chemistry*, Nat. Commun. (2023),
  https://www.nature.com/articles/s41467-023-37587-6. Importance of
  comparing competitive classical methods and preparation assumptions.
- quimb tensor network methods, https://quimb.readthedocs.io/en/latest/tensor/tensor-1d.html .
