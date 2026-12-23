# Measure only what the geometry cannot tell us

## Quantum+X Phase 1 | research concept

December 23, 2026 | Technical concept for Phase 1. This develops the
initial [research proposal](PROPOSAL-DRAFT.md). The experiment record is
unchanged. [Evidence](EVIDENCE.md) and [analytical resource
addendum](AMPLIFICATION-AND-RESOURCES.md) are the supporting materials.

**December 23 continuation:** see [the matched comparison](MATCHED-COMPARISON.md)
for the classical error and cost model, a finite-shot alternative and a
128-spin sizing example. The [D and E editing passages](D-E-WORKING-PASSAGES.md)
supplement the earlier outline below, including its runtime worksheet,
with the newer conditional estimates. This is not a submitted application.

### Research question

I want to change what we ask a quantum computer to measure.

In an interacting quantum magnet, the geometry can sometimes tell us the
ground state exactly, even when predicting the response to an excitation
remains difficult. That is my starting point. Instead of treating the
mathematical proof as a check performed after a computation, I want the
proof to determine the computation we perform.

The central observation is that an exact ground-state certificate made
from positive local spin projectors can also supply the controlled
reflections in a quantum walk. This changes the way the computer encodes
excitation energies. In the low-energy region of interest, it provides
greater angular separation between nearby energies. Then we can use
known spectral moments and verified bounds to settle portions of the
response classically, reserving quantum measurements for the part that
still needs to be determined.

The material problem I propose to investigate is the reliable screening
of strongly interacting magnetic models. Frustrated magnets matter to
research on low-temperature magnetic refrigeration; identifying an
effective Hamiltonian that reproduces the measured response can help
determine which candidate models deserve further expensive characterization.
I start with an experimentally studied magnet whose spectral response and
classical literature are available, SrCu2(BO3)2. The intended outcome is
a better method for resolving a specific spectral band, not a new claim
that this crystal is already an effective refrigerant.

The proposal is a synthesis of exact geometry, quantum spectral
amplification and adaptive estimation. The exact input-state mathematics
and preliminary local simulations are in hand. The application-specific
integration, stronger material certificate, and demonstration of
end-to-end benefit are the work to develop through the challenge.

## Application fields: title and scope

The [December 17 NSF application preview](https://nsf-gov-resources.nsf.gov/files/Quantum-X-Phase1-Application-Guide.pdf)
was retrieved December 23 (SHA-256 of the 248,418-byte PDF:
`90b68f79d9ef8dfb6bcf76d0a18f2b4e421aff540809dd457b7353342107ff6c`).
It is guidance, not the authoritative live form. The following headings
and limits follow pp. 4--5. Live portal instructions and eligibility terms
govern any submission. This is a research outline, not a submission.

| Field | Proposed scope | Limit in preview |
|---|---|---:|
| Project title | Geometry-Guided Spectroscopy | 30 characters |
| Single-sentence description | Use certified geometry to focus quantum spectral measurements on magnetic materials discovery. | 120 characters |
| Primary sector | Energy | -- |
| Secondary sector | NA | -- |
| Algorithm topical area | Multi-Physics Modeling and Simulation (verify live option) | -- |
| Public summary focus | Proof-driven quantum signal, magnetic model screening, analytical and measured evidence, and the objective of reducing work. | 1,625 characters |

## A. Summary of claims (3,000 characters)

The proposed claims and their scope:

- **Algorithm:** certificate-directed spectral acquisition. From a known
  ground state and a positive local decomposition, construct an amplified
  quantum-walk representation of the excitation spectrum. Use exact moments
  and enclosures to stop or allocate quantum estimation to the unresolved
  portion. The proposed integration and its practical application are the
  contribution; the individual quantum primitives are established methods.
- **Classical comparison:** dynamical DMRG/MPS and triplon continuous-unitary
  transformation methods specialized to the Shastry-Sutherland model;
  linked moments and sparse Krylov/Chebyshev on tractable controls. Compare
  the same scalar response, not a full classical eigenspectrum.
- **Sector problem/output:** screening effective Hamiltonian models for
  candidate low-temperature magnetic materials; a normalized, uncertainty-
  qualified spectral-window weight and its associated absolute intensity
  used to retain or reject a model for further characterization. The
  proposed tolerance and industrial decision threshold need field input.
- **Quantified objective:** at a 96-spin theorem-domain control, the
  positive-projector signal gives 8.4--11.1 times finer local energy
  resolution at equal angular precision than a centered signed-swap
  signal, with a square-root-in-size factor at fixed energy. The goal
  is to turn this and adaptive measurement savings into an order-of-
  magnitude end-to-end benefit over the best classical band estimator.
  The proven resolution ratio is distinct from the unverified performance
  target. It is not an observed 10x classical speedup.

The proof gives us a reason to believe a different measurement design
can make progress; the point of the project is to test that expected
workflow benefit at a relevant problem scale.

## B. Novelty and practicality (4,500 characters)

For the isotropic dimer Hamiltonian, use spin operators s=sigma/2.
For each dimer i, the triplet projector P_i and total spin T_i express
the two-body and directed triangle interactions. The all-singlet product
Omega is an exact eigenstate. Splitting each source triangle into its
local spin sectors yields

$$K=H-E_0I=(J_D-2J)\sum_i P_i+\tfrac{3J}{2}\sum_\Delta Q_\Delta,$$

where Q_Delta is the three-spin total-spin-3/2 projector. For
0<=J/J_D<=1/2 the terms are positive. At strict inequality this proves
both the ground state and a gap lower bound J_D-2J, independently of d.
There is no inter-dimer coupling scaled away as system size grows.

The certificate also defines the weighted local reflections used in the
walk. With Lambda=d(J_D+J) on the periodic lattice, the walk has energy
map E=Lambda(1-cos(theta))/2, giving a square-root phase expansion near
zero. The established principle is due to Somma and Boixo and standard
qubitization; the constructive application and coupling to certificate-
driven allocation are the project. Relevant comparators include
[Hartse and Roggero](https://doi.org/10.1140/epja/s10050-023-00952-6),
who already reduce spectral reconstruction work using known moments, and
[Sobczyk and Roggero](https://arxiv.org/abs/2110.02108), who reconstruct
spectral density with controlled Chebyshev approximation. The novel
combination claim is conditional on this direct comparison, not priority
over their separate ingredients.

One local excitation of Omega produces an exactly normalized triplet
probe. A coherent momentum probe can be prepared in O(d) logical
two-qubit operations before synthesis/routing using a one-hot state and
pairwise basis changes. If its norm W is zero, the normalized query is
undefined. For either normalized one-triplet probe the first excitation
moment is J_D and the variance is ||V psi||^2. A local probe supplies
size-independent moment bounds through bounded-degree outgoing
interactions. A local commutator expansion gives a constructive route
to further classical moments.

Let p approximate the desired filter in the signal coordinate and let
C=<p> be obtained classically. The verified error interval determines
whether additional estimation is necessary. Otherwise a bounded quantum
polynomial for the signed residual yields an estimator for F-C. Its
estimation range can shrink with the certified residual, but all filter
and moment costs must be counted. The policy is practical only when
the preparation, weights, address control, moment evaluation and
filter synthesis are cheap enough. This conditional design is specific
and testable; the combined algorithm has not yet been executed.

## C. Real world problem and impact (4,500 characters)

The intended user is a materials-modeling group comparing candidate
spin Hamiltonians for correlated magnetic solids. The proposed output
is a selected response-band weight with an error interval and a
decision to retain, reject, or request more information on a model.
This is a concrete computational task: spend high-cost simulation,
characterization or synthesis effort on models that reproduce observed
low-energy excitation structure, rather than on those already ruled out.

The energy connection is supported by material-design work on magnetic
refrigeration. The 2023 PRX Energy comparison of four Gd-based frustrated
magnetic systems ([primary paper](https://doi.org/10.1103/PRXEnergy.2.033005))
studies how geometry and correlations affect magnetic entropy change.
It provides a real domain motivation, not a benchmark already reproduced
by GIGI. The prospective decision is model triage before expensive
finite-temperature or experimental characterization. An industrial
specialist should confirm that this saves meaningful work and benchmark
the accuracy/utility of that triage against direct thermodynamic methods.
Low-temperature magnetic entropy and refrigeration performance do not
follow from a single zero-temperature spectral weight. The proposal
does not claim SrCu2(BO3)2 is a refrigerant or that hydrogen liquefaction,
helium-free cooling or a commercial device has been validated by this
model. A specific end-user use case remains to be established in
collaboration with a sector expert.

First calibration material: SrCu2(BO3)2. Aso et al. (2005), Fig. 1(a),
[primary measured data figure](https://doi.org/10.1143/JPSJ.74.2189),
shows excitation features around 4.8, 5.5 and 6.2 meV at Q=(2,0,0),
1.5 K. The proposed initial zero-temperature computational target is a
4--7 meV normalized longitudinal band with 0.1 meV filter shoulders and
0.05 absolute response-weight error (design values, not measured instrument
resolution or customer tolerance). Normalize the probe, retain its absolute
intensity, and match site phases, polarization, temperature, anisotropy,
boundary effects and experiment before drawing a materials conclusion.
Use a withheld parameter/model and report a refused decision if uncertainty
overlaps the agreed threshold. Fogh et al. provide fitted J_D/k_B=81.5 K
and J/J_D=0.63, with anisotropic terms in their full model.

The impact metric is cost and accuracy per candidate decision, including
false exclusions and unnecessary characterization, evaluated against a
strong alternative using the same input and decision tolerance. This is
an achievable definition of an impact experiment; the tolerance and
value of the end-user decision are to be confirmed. No industrial
collaboration or letter of interest is asserted.

## D. Comparison (3,000 characters)

Relevant classical methods:

- [Wang et al.](https://arxiv.org/abs/2405.18475v1) report
  zero-temperature dynamical DMRG on 16x6 (96 site) cylinders and related
  finite-temperature MPS/METTS. This is the large-system reference for
  the physical model, not a known runtime for our scalar. Width, real-time
  entanglement growth, numerical convergence and finite temperature
  are material constraints.
- [Knetter and Uhrig](https://arxiv.org/abs/cond-mat/0309408v2) exploit
  triplon structure via perturbative continuous unitary transformations,
  which can be dramatically cheaper than brute-force statevectors. Their
  series order, applicability to the chosen ratio, and approximation
  errors must be matched to the proposed filtered output.
- The comparison with conventional sparse Krylov, Chebyshev,
  linked-cluster/probe moments and tensor-network methods uses the same
  exact starting state, support certificates, error budget and scalar band
  observable, with the same cost-accounting and amortization rules.

Existing controlled evidence for our approach is deliberately not a claim
of beating these spectral methods. In the archived six-case GPU simulation
the prepared dimer seed reached the 0.025 ground-energy tolerance in
6/6 versus 0/6 with a Neel seed; only three weak cases had the global
overlap guarantee. In a separate 24-case registered spin allocation
study, the projected matrix workload fell 19,200 to 6,768 (64.75%), and
all 24 answers retained the numerical 0.05 energy tolerance. The post-hoc
lower-spin-only breakdown was 56.22%. These results support preparation
and resource allocation as design ideas. The strongest local classical
ground-energy methods were faster on the tested synthetic problems;
full timings, independent verifications, and the stopped negative panels
are in [EVIDENCE.md](EVIDENCE.md). None of those comparisons was a quantum
device run or the proposed materials spectroscopy benchmark. The separate
exact period-three spin handoff supports the geometry-first methodology,
not a speed claim.

## E. Expected gains (4,500 characters)

The positive floor certificate supplies the
encoding instead of only the state. The new resource analysis gives exact
signal sensitivity sqrt(1+Lambda/E) relative to the direct encoding
cos(phi)=E/Lambda. At fixed excitation energy it
grows like sqrt(N). With J_D=7.02 meV, J/J_D=.45, on theorem-domain
periodic controls, the sufficient 0.1-meV, >=75%-success one-shot phase
estimation comparison in the band is:

| N | Direct phase bins | Projector phase bins | Relative walk-count scale |
|---:|---:|---:|---:|
| 24 | 32,768 | 8,192 | 4x |
| 96 | 131,072 | 16,384 | 8x |
| 384 | 524,288 | 32,768 | 16x |

This compares two ideal quantum encodings on the same Hamiltonian;
it is not a classical crossover. For the actual smooth-band mean we
derive a conservative uniform piecewise-linear filter approximation with
degree bound D=8L/(pi e_f) rounded up, where L is the maximum phase-domain
slope. At e_f=.02 the 96-spin direct/filter and projector degrees can be
624,000 and 76,000. The corresponding ideal D/.02 unit query scales are
31.2 and 3.8 million. These are not the actual completed query counts:
phase synthesis, normalization, confidence amplification and inverses
remain charged. The comparable projector scales at 24 and 384 spins
are 1.9 and 7.6 million. Optimization of a smoother or bounded minimax
filter, and use of the best existing moment-informed quantum method,
are essential controls. We do not assume the rough logarithmic-precision
degree estimate is already proved for the trapezoid.

If known moments yield a residual bound R=.10 with approximation error
e_f=.02, the residual contribution range relative to the unit direct
filter would be .12/1.02. This is an illustrative conditional objective;
we have not obtained R=.10 for the real materials band. The quantum and
classical sides share the same certificate and candidate polynomial.
If the interval already determines the answer, no quantum computation
is needed. If the overhead of certification exceeds the saving, there
is no advantage. This is the cost-aware decision the algorithm will test.

**Remaining inputs for Section E:** The application
preview asks where the method overtakes the best classical approach and
for total runtime estimates at several sizes. A plausible projected
comparison is sufficient in concept development provided assumptions are
explicit; our archived timings are not for this same spectral task.
Let Q be kappa times the D/.02 query scale, with kappa
capturing coherent oracle/normalization and confidence overhead, and let
tau denote one full controlled-walk time. Let T_other(N) be the total
non-walk cost including all preparation, data, certificates, synthesis,
repetitions/control, readout and verification not included in Q*tau.

| N | Illustrative T_Q(N) (seconds, if kappa=10 and tau=10 microseconds) | Classical cost required for a 10x end-to-end improvement |
|---:|---|---|
| 24 | T_other(24) + 190 | >=10[T_other(24)+190] |
| 96 | T_other(96) + 380 | >=10[T_other(96)+380] |
| 384 | T_other(384) + 760 | >=10[T_other(384)+760] |

These explicit sensitivity assumptions are **not measured, not a
hardware forecast, and not yet a credible matched runtime estimate**.
The 384-spin illustration may require hardware beyond the target
architecture. Establishing T_Q<T_C requires defensible or measured
matched estimates of kappa, tau, T_other and classical comparator cost.
The crossover location is still unknown.
No complete comparative claim is warranted from Hilbert-space growth,
query-count ratio, or a previously failed synthetic ground-energy timing.
In a final application the expected-gains argument must quantify its
actual uncertainty and any conditional crossover; this is the highest
priority remaining proposal-development question, not a prerequisite to
another full research programme. See the rigorous conventions and exact
arithmetic in [AMPLIFICATION-AND-RESOURCES.md](AMPLIFICATION-AND-RESOURCES.md).

## F. Previous quantum algorithm (3,000 characters)

Relevant quantum comparators:

- [Sels and Demler](https://arxiv.org/abs/1910.14213), spectral sampling
  via energy differences and QPE. For an exact zero-temperature starting
  energy we can prepare a single probe state and recover excitation
  energy, rather than paying a generic preparation or two-copy cost.
- [Somma and Boixo](https://arxiv.org/abs/1110.2494), frustration-free
  square-root spectral gap amplification; [Low and Chuang](https://arxiv.org/abs/1610.06546),
  qubitization. The proof yields the positive local reflections for an
  efficient representation to investigate. The original mechanisms are
  known, including the possibility that an optimized comparison uses them.
- [Hartse and Roggero](https://doi.org/10.1140/epja/s10050-023-00952-6)
  is particularly close: using available energy moments to reduce
  Fourier spectral reconstruction costs. [Sobczyk and Roggero](https://arxiv.org/abs/2110.02108)
  give rigorous Chebyshev reconstruction. Compare their optimized
  methods on the same observable, state, interval and tolerance. Include
  an identical positive-encoding arm without our adaptive controller and
  an ordinary centered polynomial estimator with the same exact moments.

The proposed benefit relative to well-implemented previous methods is
specific: exploit a constructive floor certificate as an oracle design,
then allow provable partial answers to control whether and how residuals
are measured. Exact preparation, amplification and residual estimation
are not three independent multiplicative speedups by default. Fair
comparison decides whether our joint policy is a substantively different,
useful contribution. No result yet establishes superiority to the closest
previous spectral algorithms.

## G. Hardware plan (3,000 characters)

Target a logical gate-based architecture with controlled two- and
three-spin projectors, address register and coherent filter/estimator.
Regular lattice geometry makes SELECT a tractable circuit-design problem;
the particular decomposition may have 144 positive-addressed terms at
96 spins. The analytical 14-phase-bit single-shot example uses 96 spin
qubits + 8 address + 14 phase = 118 logical registers before scratch.
A bounded-polynomial route may use different ancillas. Compile and
budget the exact state and probe preparation, address/reflection controls,
inverses, arbitrary-rotation precision, repetitions, readout, logical
errors/fault tolerance and routing; no single walk is one logical gate.

IBM's [roadmap](https://www.ibm.com/roadmaps/quantum/2030/) targets a
200-logical-qubit system capable of 100 million gates in 2029. This
provides a tangible architecture class to target in the competition's
time window, not a reservation or guarantee. Aim for no more than 200
logical qubits including workspace and roughly 10^8 hard/logical
operations per circuit, with exact accounting across all circuits and
logical error budget. No compiled fit or achievable operation count yet
exists. We will map to available devices or emulators if selected and
measure the full workflow against identical classical and quantum controls.

Phase 2a milestone: improve the isotropic floor certificate via local
positive cluster terms at slightly beyond 0.63 (aim at 0.64). By the
operator interpolation formula, success at 0.64 would imply an isotropic
gap at 0.63 of at least 0.1096875 meV for J_D=7.02 meV. This is a
conditional funding milestone, not an already solved problem. Constructive
terms must be resource-efficient enough for amplified encoding. Verify the
model with materials expertise, obtain the measured response data and
appropriate parameters, and implement/test the adaptive filter. A separate
error-qualified numerical preparation route is legitimate if the exact
certificate is not available; account for DM, temperature and field as
required by the matched observable. Phase 2b: run the bounded comparison
and holdout on available quantum resources. Phase 3: validate the sector
screening decision and comparative resource/accuracy impact.

## Assumptions and risks

- The 8--11-fold number is a proved local angular-resolution comparison
  within the .45 isotropic control, not a measured gain over best-in-class
  classical or quantum algorithms. The 0.63 floor remains open and real
  anisotropy is outside that result. No guaranteed material spin gap.
- The degree estimate is conservative and the actual compiled kernel,
  residual range and realistic total runtime remain to be established.
  The closest literature already uses spectral information and
  amplification; novelty needs a focused comparison of the combination.
- The earlier finite simulation and workload proxy are persuasive support
  for the *components*, not evidence of a physical quantum speedup. All
  failed classical timing and accuracy gates remain accessible in the
  evidence ledger; no change to those conclusions.
- Calibration with a real experimental magnet is not industrial
  refrigeration validation. The partner's accepted response/error scale,
  the decision's value and the finite-temperature extension are open.
  Neither an industrial collaboration nor access to 2029 hardware is
  represented as already secured.

The remaining conjectures define research goals, not established results.

## Supplemental figures and references (preview p. 6)

Up to four optional original figures, JPG/PNG each <=5 MB, readable on a
letter-size print, with a separate caption of at most 50 words and numbered
references in the text. The preview excludes PDFs, code/data attachments,
videos, letters of support, embedded links, paragraphs and logos within figures.
Proposed research figures:

1. B: Geometry to signal. Orthogonal dimers and triangle terms, exact
   positive decomposition and two encodings of a close energy pair.
2. D: Pilot evidence. 6/6 vs 0/6 seed result, and 19,200 to 6,768
   proxy table with lower-spin correction, labeled local simulation/proxy.
3. E: The theorem-domain analytical scaling. Direct vs amplified phase
   bins and conservative filter degrees at 24, 96, 384, with caption
   specifying .45, same tolerance and no measured device performance.
4. C/G: Physical model to proposed decision. Three measured peak
   positions, proposed filter separately, model fit/exclusion/refusal
   workflow with industrial follow-on. No invented measured intensities.

The preview limits references to 50 entries, citations only. The primary
references linked above, the [initial proposal's reference list](PROPOSAL-DRAFT.md#9-selected-references)
and the amplification/resource sources establish the research context.

## Finalization status

The technical concept and preliminary analysis do not constitute a
competitive-performance demonstration. Section E still needs a validated
matched crossover estimate, and Section C needs a confirmed useful sector
decision. The application deadline remains April 9, 2027, 11:59 p.m. ET.
No new research run or expenditure was made in producing this revision.
