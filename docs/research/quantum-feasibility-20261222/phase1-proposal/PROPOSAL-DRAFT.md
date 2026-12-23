# Measure only what the geometry cannot tell us

## NSF Quantum+X | Phase 1 concept development

**Research concept:** Certified adaptive quantum
spectroscopy for correlated magnetic materials. Proposed sector: energy,
through materials modeling and discovery. Research platform: GIGI.

December 22, 2026. Evidence freeze: `e65af2ae` on
`research/quantum-feasibility`. This is a technical concept, not a submitted
application. No new research calculations, hardware runs or cloud spending
were performed for this document.
Existing registrations and all first-run outcomes remain unchanged.
Current experimental claims are sourced in [EVIDENCE.md](EVIDENCE.md);
application criteria and research limitations are in [REVIEW.md](REVIEW.md).

## 1. Concept

Quantum computation should not be spent determining information that the
geometry of a physical system already tells us. Consider a strongly
interacting magnet. Its ground state may sometimes be known exactly, even
when the response to a physical perturbation is difficult to determine.
The ground state in that setting is a useful starting point, not itself
the problem for which a quantum computer is needed.

The proposed hybrid algorithm uses exact geometry and symmetry to prepare
a known ground state whenever justified, to extract spectral moments on a
classical computer and to bound which parts of the response remain
uncertain. It then uses quantum spectral estimation for the remaining
information, with a specified measurement precision and a stopping rule.
The objective is to predict a physical, frequency-resolved observable at
fixed material couplings. The algorithm is not designed to reconstruct
the full eigenspectrum merely to obtain one experimentally relevant number.

The application would test a distinction developed in the existing GIGI
research programme: a numerically plausible answer and a certificate that
determines when that answer can be trusted are different objects. Here the
certificate becomes part of the computational design. The potential
advantage is to reduce quantum measurement work, not to replace one
unnecessary classical diagonalization with a quantum diagonalization.

The evidence is preliminary. Exact preparation bounds, finite symmetry
certificates and local GPU simulation already exist. The proposed
spectroscopy allocation algorithm has not yet been implemented as a
complete pipeline; the present evidence does not demonstrate a quantum
crossover on the materials use case. The purpose of the concept is to
test whether the following mathematical structure changes that outcome.

## 2. Energy-sector question and experimental anchor

Potential application: model discrimination and pre-screening of strongly
correlated magnetic materials for low-temperature magnetic refrigeration.
Cryogenic magnetic cooling is an energy-relevant materials-design problem:
frustration and low-energy excitations can influence the available magnetic
entropy and cooling response. The experimental comparison of four Gd-based
frustrated magnets in PRX Energy 2, 033005 (2023) establishes that the lattice
geometry and spin correlations matter for this design problem [8]. Work
on spin-half antiferromagnets also motivates the connection between
frustrated spin systems and low-temperature magnetocaloric behavior [9].

The initial spectroscopy benchmark is not one of those refrigerants. It
is SrCu2(BO3)2, the extensively measured spin-half Shastry-Sutherland
compound. The reason to use it is that the excitation signal, the lattice
and classical comparison literature already exist. It is a physically
meaningful calibration step towards the broader model-screening workflow,
not a claim that this compound is a commercial refrigerant, or that a
particular energy company uses it. No industry partner is represented as
having endorsed the application.

A prospective user of the algorithm is a materials-modeling group
comparing candidate effective Hamiltonians against fixed experimental
response data. For each candidate, estimate selected longitudinal
frequency-window weights with uncertainties and either identify a model
mismatch, retain a model for more expensive characterization, or report
that the available calculation cannot discriminate. The thresholds,
usable momentum transfers and industrial acceptance criteria must be
agreed with a sector expert rather than fitted after seeing predictions.
Quantify cost per accepted/rejected candidate, time to a decision and
accuracy of the screening decisions, not hypothetical revenue.

The long-term energy link needs an independent validation stage. An
individual zero-temperature spin-response window does not determine
magnetic entropy, heat capacity, adiabatic temperature change or actual
cooling performance. The equilibrium thermodynamic decision requires, for
example, magnetic entropy change over an agreed field and temperature
range, or a specified cooling-cycle model. It would be tested against
finite-temperature classical calculations and measured thermodynamics.
The hypothesis is that reliable low-energy model discrimination can
reduce wasted characterization work before those calculations. If it
does not, the industrial value proposition is not supported. A partner
must confirm this workflow and an economically meaningful bottleneck;
this industrial fit is a proposal-development obligation, not a result.

### Matched first target

For an agreed physical momentum q, spin component z, and Hamiltonian H
with ground energy E0, define

$$O_q=N^{-1/2}\sum_{a=1}^N e^{iq\cdot r_a}s_a^z,\qquad
  S_q(dE)=\langle\Omega,O_q^\dagger\,\mathbf 1_{dE}(H-E_0I)\,O_q\Omega\rangle.$$

The first scalar target is a normalized filtered band integral

$$F_q=\int f(E)\,\mu_q(dE),\qquad
  \mu_q=S_q/\|O_q\Omega\|^2,$$

provided the denominator is nonzero. The first proposed engineering
tolerance is 0.05 absolute normalized weight at 95% confidence for
sampling error, with systematic errors included in the same total budget.
Use the 4--7 meV response in Aso et al. [1] as physical motivation, with
a provisional trapezoidal filter equal to one on that interval and
linear 0.1 meV shoulders. The filter width and tolerance are proposed
design values, not the instrument resolution or a customer specification.
Experimental Q=(2.5,0,0) is a candidate point to map through the real site
basis and reciprocal-cell convention; the exact model q, polarization,
thermal/instrument kernel and matched uncertainty file are not yet locked.
At T=0 the scalar is a model prediction; the measured 1.5 K spectrum is
not assumed to be identical to that prediction. Test the unnormalized
intensity along with the normalized response when comparing to data.

The model values used for the existing resource illustration are
J_D/k_B=81.5 K, J/J_D=0.63 (approximately 7.02 and 4.42 meV), following
Fogh et al. [2]. Their full material model includes anisotropic terms;
the first mathematical result below applies only to the isotropic
Hamiltonian. Do not confuse fitted couplings with exact measurements.
The lower-coupling theorem-domain controls, the isotropic material point,
and the anisotropic finite-temperature physical target are separate tracks.

## 3. Mathematical foundation already in hand

### 3.1 Exact floor at nonvanishing interaction strength

Use spin operators $s=\sigma/2$, a positive dimer exchange $J_D$, a dimer
total spin $T_i=s_{i0}+s_{i1}$ and the triplet projector $P_i$. On a
directed dimer graph the model is

$$H=J_D\sum_i s_{i0}\cdot s_{i1}
       +\sum_{e=(i,j,a)}\eta_e T_i\cdot s_{ja}.$$

The product $\Omega$ of d singlets satisfies $T_i\Omega=0$, so
$H\Omega=E_0\Omega$ and $E_0=-3J_Dd/4$. Addition of spin one and spin
one-half gives edge eigenvalues -1 and 1/2 on a source triplet and zero on
a source singlet. Hence

$$H-E_0 I\succeq\sum_i g_iP_i,\qquad
  g_i=J_D-\sum_{e:\,\text{source}(e)=i}\max(\eta_e,-\eta_e/2).$$

For $g=\min_i g_i>0$ this proves the unique ground state and a spectral
gap at least $g$, since $\sum_iP_i\succeq I-|\Omega\rangle\langle\Omega|$.
For bounded degree and fixed strengths, g need not decrease with size.
Unlike interactions built exclusively from $T_i\cdot T_j$, a source
triplet coupled to just one site of another dimer can change the latter's
triplet occupation. The result is not restricted to static isolated dimers.
It does not itself prove difficulty of their dynamics. Full proof:
[fixed-coupling proof](../certified-spectroscopy-20261222/PROOF.md).

In the isotropic Shastry-Sutherland geometry each source supplies two
triangles, so $g=J_D-2J$. The standard sufficient proof covers $J/J_D<1/2$;
the exact product remains an eigenstate but this positivity proof no
longer settles it at the inferred material ratio 0.63. The dimer-phase
numerical literature supports pursuing that ratio [3]. We cannot claim
a rigorous floor there, or one for the full anisotropic material, yet.

### 3.2 Exact excitation preparation and moments

Let $|i\rangle$ denote a triplet with magnetic quantum number zero on
dimer i and singlets everywhere else. Then

$$O_q\Omega=\frac{1}{2\sqrt N}\sum_i
 (e^{iq\cdot r_{i0}}-e^{iq\cdot r_{i1}})|i\rangle,$$

$$W_q=\|O_q\Omega\|^2=\frac{1}{4N}\sum_i
 |e^{iq\cdot r_{i0}}-e^{iq\cdot r_{i1}}|^2.$$

The normalized probe $\psi_q=O_q\Omega/\sqrt{W_q}$ is prepared by a
one-hot amplitude circuit and a two-spin basis change on each dimer,
using O(d) logical two-qubit operations with addressable connectivity
and arbitrary rotations, before routing and rotation-synthesis costs.
A local Pauli probe requires only a single triplet in this background.
In the rotation-invariant case the state is in total spin S=1, M=0.
There is no need to infer its symmetry by reading the spectrum.

Let $K=H-E_0I$, and let V denote the directed inter-dimer interactions.
In the one-triplet subspace, $P_{(1)}VP_{(1)}=0$: a term annihilates its
source singlet or creates a second triplet. From the archived proof,

$$\int d\mu_q=1,\qquad \int E\,d\mu_q=J_D,\qquad
  \int(E-J_D)^2\,d\mu_q=\|V\psi_q\|^2.$$

For a local probe on i, only outgoing terms can act on its initial state.
The same edge norm used in the floor proof is at most one. Thus a directly
available variance upper bound is $v_i=(\sum_{e:\,\text{source}=i}|\eta_e|)^2$.
For that local probe Chebyshev's inequality gives

$$\mu_i\{|E-J_D|\ge L\}\le v_i/L^2.$$

This is an analytic consequence of the exact residual identity, not an
experimental estimate. At fixed strength and bounded outgoing degree the
effective window needed to retain at least $1-\zeta$ of this probability
has $L=\sqrt{v_i/\zeta}$ independent of d. It is a probability window, not
a bound on the entire operator spectrum. For a momentum sum use an
independently bounded variance including interference between different
source locations, or do not use this local-probe value. This type of
moment-informed bandwidth reduction is related to existing spectral
estimation methods [5,6]; the proposed work is a constructive exact-state
and moment input for such methods, not a claim to have invented the idea.

Additional relevant identities from the archive: for a local observable O,
$K^k O\Omega=\operatorname{ad}_H^k(O)\Omega$, so at fixed moment order the
support expands only a finite number of interaction steps; and, when
$g>0$, the probability of more than r triplets is bounded by
$J_D/[g(r+1)]$ for this probe under exact time evolution. Consequently
there are meaningful deterministic classical local-moment and truncated
excitation baselines. An instantaneous tail is not a proof that truncated
dynamics reproduces the spectral response.

## 4. Specific proposed quantum algorithm

**Certificate-directed spectral acquisition (CDSA), working name.** The
design extends established qubitization, spectral filters and quantum
estimation instead of claiming those primitives as new. The distinct
proposal is to couple their resource allocation to verified spectral
information available from the particular physical probe, with a certified
answer-or-continue rule. Implementation, novelty assessment and benefit
of this coupling are forthcoming, not accomplished milestones.

1. **Prepare.** Derive the ground and probe state from a known symmetry
   sector. Record exact preparation or an independently bounded error in
   the input state and excitation-energy reference. When the sufficient
   certificate does not apply, the algorithm may make a separately
   labeled numerical model prediction using an independently tested state;
   it may not present that state as exact. A narrow preparation proof is
   not an application-eligibility requirement.
2. **Acquire classical information first.** Compute probe-weighted local
   moments (with interval errors if needed), using the local commutator
   structure and adapting the GIGI exact-walk infrastructure. Existing
   GIGI trace-count code must not be mistaken for an implemented weighted
   probe-moment service. Bound probability outside an effective frequency
   window and construct lower/upper polynomial envelopes for the requested
   response. Verify their signs on spectral support, without a hidden
   eigenspectrum.
3. **Decide whether measurement is needed.** For $X=K/\alpha$ with
   $\|X\|\le1$, let $\nu$ be its probe spectral probability, and write
   $f_\alpha(x)=f(\alpha x)$. If $p_-\le f_\alpha\le p_+$ on the
   certified support, the measured or exact moments $m_k=\int x^k d\nu$
   give an interval $\sum_k (p_-)_k m_k\le F_q\le\sum_k(p_+)_k m_k$.
   Use outward error for all coefficient/moment uncertainties. Return the
   interval if it answers the user's question; otherwise retain it to
   constrain the remaining quantum computation. A band-decision threshold
   falls on one side of the interval or remains unresolved. A short
   moment sequence is not assumed to identify the entire measure.
4. **Estimate the residual quantum mechanically.** One candidate design
   is a polynomial control variate: compute $C=\langle p(X)\rangle$
   classically and certify $R\ge\sup_{x\in[-1,1]}|f_\alpha(x)-p(x)|$.
   For $R>0$ the residual function $r=(f_\alpha-p)/R$ has magnitude at most
   one, and $F_q=C+R\langle r(X)\rangle$. Approximate r by a certifiably
   bounded polynomial q_r and implement a block encoding via quantum
   singular-value transformation (QSVT) or quantum signal processing with
   appropriate parity decomposition, scaling, and ancillas. A Hadamard
   test on the prepared probe gives a Bernoulli probability of the form
   $(1+\operatorname{Re}\langle q_r(X)\rangle/a)/2$ for a known block
   normalization a. Coherent amplitude estimation can estimate this
   probability, including inverse preparations and reflections. If C
   has error at most e_C, $\|q_r-r\|_\infty\le e_r$, and the inferred
   residual expectation has error at most e_Q, then

   $$|\widehat F_q-F_q|\le e_C+R(e_r+e_Q)+e_{\rm impl}.$$

   The implementation term includes state, reference energy, signal
   synthesis, quantum noise and any numerical post-processing error in
   the final functional. For a local effective-window construction, one
   can instead use a bounded periodic response matching the desired
   function on the window and charge at most the certified outside mass
   to an additional error term. A narrower probability window is not a
   smaller block-encoding normalization for H; aliasing, window tails and
   Hamiltonian evolution remain charged. Compare this variant directly to
   the published moment-informed Fourier spectral method of Hartse and
   Roggero [5] before asserting any advantage.
5. **Allocate and validate.** Select among acquiring another exact moment,
   using a better polynomial, or calling the quantum routine according to
   projected reduction in the remaining output interval per unit cost.
   Predeclare the finite policy, tolerances, allocation decisions and
   uncertainty budget on any future holdout. Stop or refuse when the
   budget ends. A physically wrong Hamiltonian cannot be repaired by a
   smaller algorithmic error bound.

The control-variate identity gives a concrete conditional resource
hypothesis. With a compiled residual oracle and confidence held fixed,
ideal coherent amplitude-estimation query count scales as
$O(aR/\epsilon_Q)$ for absolute contribution tolerance $\epsilon_Q$,
while unit-range amplitude estimation has $O(1/\epsilon_Q)$ dependence
on that tolerance. Query counts are to their respective oracles, not
elementary gates or demonstrated runtimes. The residual might require a
higher-degree polynomial, costly coefficient synthesis, or expensive
GIGI execution. If R is already below the tolerance, classical evaluation
alone wins. If no useful R is found, no improvement follows. A classical
solver also gets the identical moments and exact preparation information.
The quantum policy must beat strong classical evaluation of the same
functional, not just naive independent sampling.

Constant centering of a unit-range observable and optimized moment-aware
filters are direct quantum controls too; the residual must improve on
those, not just an artificially uncentered amplitude-estimation circuit.

## 5. What the existing experiments establish

All are archived under earlier registrations, not newly run for this
application. The systems tested are finite synthetic spin models unless
stated otherwise. Pauli-dot energies in the previous GPU study use a
different convention from the spin-half material energy scale.

- The integrated spin allocation study reduced its hypothetical matrix
  measurement-work proxy from 19,200 to 6,768 (64.75%), on 24 fresh
  primary problems, retaining the numerical answer within 0.05 for all
  24. In the corrected lower-spin-only accounting the saving was 56.22%
  (14,400 to 6,304); 46 strict lower-spin exclusion witnesses. These are
  not demonstrated quantum executions saved. The local tested hybrid
  workflow cost about 127.3 times the ten-spin direct comparator.
- The earlier perturbation-overlap theorem establishes precise seed
  guarantees for a weak perturbation family. In the six-case local GPU
  phase-estimation simulation, the prepared dimer seed reached the 0.025
  ground-energy tolerance in 6/6 cases; the Neel comparison reached it in
  0/6. Only three of those six have the certified global-overlap bound.
  The fixed-strength stress certificates correctly withheld that claim.
  The direct classical solvers were faster on every case; a sufficiently
  small certified weak perturbation also makes the energy query easy
  classically. This is why spectroscopy at fixed strengths is the target.
- The period-three ring study supplies a separate example of the
  power of geometry to settle competing spin sectors exactly rather than
  numerically: at the local positivity boundary t=1 the polarized multiplet
  is the entire ground space, while at six sites the first handoff to a
  singlet is at $(52-2\sqrt{235})/21$. That is evidence for the method of
  structural floor identification, not a spectrum or a model of the
  proposed material.
- The final large-window spin-relaxation study tightened all 11 tested
  lower bounds but certified only one of four formerly unresolved ground
  spins. Zero of four met the energy tolerance and the combined pipeline
  cost roughly 385 times the fresh direct solve. That branch is stopped.
- The fixed-coupling spectroscopy proof and resource analysis are
  analytic results only. No material-scale spectrum or full CDSA spectral
  band measurement has been produced by this project.

See [EVIDENCE.md](EVIDENCE.md) for the exact case table, source pins,
limitations, verification and links. The evidence establishes components
and a meaningful hypothesis, not an end-to-end quantum advantage.

## 6. Resource estimate and expected improvement

The current baseline illustration is an ideal isotropic 96-spin periodic
torus with 48 dimer and 192 weak exchange bonds (not the published
96-spin cylinder). The rounded model couplings produce a swap-LCU
normalization $\alpha=636.8544$ meV for $K$, with a 241-term SELECT
including the identity, hence eight binary address qubits. The existing
resource note estimates that conventional one-shot QPE with 17 phase
qubits uses 131,071 controlled qubitized walks for 0.1 meV error with at
least 3/4 ideal success. There are 121 system/address/phase logical
register qubits before scratch. A separate, deliberately conservative
smooth-band QPE recipe, including a 0.05 error budget at 95% confidence,
uses 129 logical register qubits and 68,786,583,550 walk calls. It is a
sufficient illustrative recipe, not an optimized direct quantum baseline.

No physical quantum runtime follows from these numbers. A walk is not a
single gate or correction cycle. This resource estimate applies to the
isotropic model conditional on the dimer ground-state assumption there,
not the actual material including DM interactions. No code-distance,
distillation, logical-gate compilation or actual hardware throughput has
been established. The estimate in the archived
[feasibility analysis](../certified-spectroscopy-20261222/FEASIBILITY.md)
exposes the major optimization problem; it does not solve it.

For a residual polynomial of degree D, define $C_{\rm enc}(N,b)$ as the
compiled cost of one Hamiltonian block encoding with b bits of
coefficient/rotation precision, and $C_{\rm prep}$ the probe-preparation
cost. A proposed end-to-end accounting model is

$$C_{\rm hybrid}=C_{\rm moments}+C_{\rm certificates}+C_{\rm synthesis}
 + n_{\rm AE}(D\,C_{\rm enc}+C_{\rm prep}+C_{\rm reflect}+C_{\rm ancilla})
 + C_{\rm readout}+C_{\rm verify}+C_{\rm other},$$

where multiplicative constants include controls, inverse circuits,
confidence amplification and any block-normalization overhead, and the
hardware mapping must include fault tolerance or the chosen noise model.
This is a cost model, not a measured estimate. Direct quantum QPE,
optimized spectral Fourier methods, direct polynomial/amplitude
estimators and the same estimator without the certificate controller
must all get fair resource budgets. The benefit from a lower quantum
measurement count could disappear when all other costs are accounted for.

Classical comparators: direct sparse Lanczos / Chebyshev for tractable
models; linked local moments and triplon continuous-unitary-transform
methods specialized to this material [4]; dynamical MPS/DMRG and
finite-temperature methods for their appropriate temperature regimes [3];
and classical use of the exact same moments, envelopes, filtering and
decision rule. At each geometry compare one scalar to that same scalar,
or decision to decision, rather than one scalar to construction of an
entire classical spectrum. Published zero-temperature DMRG already reaches
96 sites, so full statevector memory is not a credible proxy for the best
classical runtime. Numerical uncertainties are part of each baseline.

For an illustrative future fixed-error allocation goal, reducing the
certified residual range to aR<=0.1 would reduce the range factor in
ideal amplitude-estimation query scaling by ten relative to an otherwise
unit-normalized oracle. No such residual range, oracle parity overhead,
or advantage has been observed. The actual target for a worthwhile
competition entry would be a tenfold end-to-end resource or time benefit
on a useful parameter-and-size range against the strongest matched
baseline, with the required response error held constant. This is a
proposed goal, not a projection supported by fitted data. The final
proposal needs quantified resource comparisons at a practical scale;
do not extrapolate a speedup from the six small synthetic GPU cases.

## 7. Open mathematical and computational objectives

1. **Floor at material coupling.** Can a local positive operator
   decomposition extend the rigorous dimer range to some r_* > 0.63 in
   the isotropic geometry? Published bounds close part of the gap, but
   the archived review has not established this. A sufficient analytic
   route at fixed intradimer scale is positivity $K(r_*)\succeq0$ for the
   same family and boundary convention. Linearity gives
   $K(r)=(1-r/r_*)K(0)+(r/r_*)K(r_*)$, so at r=0.63 the gap lower bound
   would be at least $J_D(1-r/r_*)$ provided the positivity statement is
   uniform in size. This is a conditional implication, not a proof of the
   required premise. Even a successful isotropic proof would leave the
   anisotropic ground-state preparation problem. Numerical ground-state
   evidence with explicit error qualifications is allowed in the concept.
2. **Measurement reduction.** Hypothesis: low-order exact probe moments
   and moment-informed spectral windows substantially reduce the expensive
   acquisition needed for a material-relevant filter at fixed resolution.
   In particular, can shared moments and verified envelopes adapt the
   choice between quantum and classical work better than direct filtering,
   established moment-informed Fourier estimation and ordinary classical
   moment continuation? Reject if the certificate overhead erases the gain.
3. **Approximate preparation robustness.** Extend the spectral error
   accounting to a perturbed, possibly non-SU(2)-invariant ground state.
   Bound or estimate ground overlap, state preparation error after the
   normalized excitation and errors in the excitation-energy reference.
   A small ground-state energy residual is not sufficient without
   separation or additional information; weak probe norm can amplify
   preparation error. Report uncertainty or refuse where justified.
4. **Energy utility.** Validate whether model screening based on the
   selected frequency windows informs an actual refrigerant modeling
   decision, rather than just producing an accurate academic spectrum.
   Agreement with measured finite-temperature thermodynamics and with
   classical models that directly predict the industrial quantity must
   be assessed before claiming application impact.

These are tractable research questions with falsifiable outcomes, but
their solutions are not promised or prerequisites for filing an idea.
In particular, a negative answer to (1) does not automatically rule out
every numerical preparation route; a positive answer does not establish
quantum advantage. The novelty and resource case of (2), not merely a
new ground-state certificate, is central to the competition.

## 8. Proposed development and validation plan

The plan describes prospective registered studies. No numerical work
is initiated by this draft. No existing stop rule is retrospectively
relaxed, and no archived registration is changed.

| Stage | Deliverable / evaluation |
|---|---|
| Phase 1 application preparation | Independent review of the exact proof; matched spectral objective and experimental-data limitations; literature and closest-algorithm comparison; bounded resource model and a prospective evaluation protocol. Existing evidence is sufficient to describe the concept, not to declare the comparative benefit demonstrated. |
| Phase 2a, if selected | Co-design use case with an energy-sector materials expert. Implement probe moments, periodic-window or polynomial filter, quantum residual estimation and independent comparator; freeze design and thresholds. Establish finite-system correctness and a practical compiled hardware budget. Develop candidate-model discrimination task using uncertainty. |
| Phase 2b, if selected | Validate on available simulator, emulator or quantum hardware under actual constraints, with an independent matched classical solver. Use multiple held-out models, same observables, tolerances and confidence, and all input/measurement overheads. Preserve failures and planted negative controls. |
| Phase 3, if selected | Test scale and practical materials decision value with a sector collaborator, including finite-temperature and full material modeling as scientifically needed. Compare time, cost and prediction quality with mature methods; publish scope and resource limits. |

Controls for any future registered evaluation: a product-dimer limit with
known exact response, known zero probe, a case outside the floor domain,
noncommuting dimer-excitation case, equal-budget classical control,
disabled-certificate and residual-oracle ablations, and planted material
parameter changes. Fix candidate moment orders and quantum-shot/query
caps in advance; no threshold tuning on holdout. Record numerical error
and resource measures separately, including what remains unresolved.
Do not use ground-truth energies in the acquisition process. All
development and experimental records belong with their first results.

The Phase 1 prize would enable the next stage of the work, not certify that
the requested advantage has already been proved. Subject to the prize
terms, proposed resource priorities are research
time, independent mathematical and condensed-matter review, benchmark
data access/normalization, compilation and resource engineering, and
partner engagement. No paid cloud use is proposed now; later eligible
teams can request shared quantum compute resources through NSF's Phase 2
mechanisms. No prize award, collaboration, hardware access, or industry
contract is represented as secured.

## 9. Selected references

1. N. Aso et al., JPSJ 74 (2005), 2189--2192,
   [neutron spectroscopy](https://doi.org/10.1143/JPSJ.74.2189), Figs. 1--3.
2. E. Fogh et al., Nature Communications 15, 442 (2024),
   [paper and Methods](https://juser.fz-juelich.de/record/1033676/files/2024-Fogh-NatureComm.15.442.pdf),
   [linked data](https://zenodo.org/records/8434526). Dataset files not
   independently retrieved here.
3. Z. Wang et al., [Shastry-Sutherland thermal-broadening study](https://arxiv.org/abs/2405.18475v1),
   Fig. 1, and [MPS/METTS methodology](https://arxiv.org/abs/2405.18484).
4. C. Knetter and G. S. Uhrig, PRL 92, 027204 (2004),
   [effective triplon dynamics](https://arxiv.org/abs/cond-mat/0309408v2).
5. J. Hartse and A. Roggero, EPJ A 59, 41 (2023),
   [Faster spectral density calculation using energy moments](https://doi.org/10.1140/epja/s10050-023-00952-6),
   Sections 1--3. Particularly close prior art for moment-informed
   spectral acquisition; compare directly rather than claiming priority.
6. J. E. Sobczyk and A. Roggero, [Spectral density reconstruction with
   Chebyshev polynomials](https://arxiv.org/abs/2110.02108), Phys. Rev. E
   105, 055310 (2022); D. Sels and E. Demler,
   [Quantum generative model for sampling many-body spectral functions](https://arxiv.org/abs/1910.14213).
7. G. H. Low and I. L. Chuang, [Hamiltonian Simulation by
   Qubitization](https://arxiv.org/abs/1610.06546); Gilyen et al.,
   [quantum singular value transformation](https://arxiv.org/abs/1806.01838);
   Brassard et al., [Quantum Amplitude Amplification and Estimation](https://arxiv.org/abs/quant-ph/0005055).
   Established primitives, not claimed inventions of this proposal.
8. [Comparative study of magnetocaloric properties for Gd compounds with
   different frustrated lattice geometries](https://doi.org/10.1103/PRXEnergy.2.033005),
   PRX Energy 2, 033005 (2023). Energy-sector motivation, not a reproduction
   or a claim that SrCu2(BO3)2 is the studied refrigerant.
9. M. E. Zhitomirsky and A. Honecker, [Magnetocaloric effect in one-dimensional
   antiferromagnets](https://arxiv.org/abs/cond-mat/0404683) (2004).
10. A. Summer et al., [Calculating the many-body density of states on a
    digital quantum computer](https://arxiv.org/abs/2303.13476), PR Research
    6, 013106 (2024). Closely related quantum kernel-polynomial work for
    thermodynamics; compare before extending the spectroscopy design to
    finite-temperature entropy.

The full primary-source list and existing exact-cluster precedents are in
the [certified spectroscopy feasibility note](../certified-spectroscopy-20261222/FEASIBILITY.md).
