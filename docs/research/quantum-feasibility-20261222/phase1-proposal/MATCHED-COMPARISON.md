# What would the quantum calculation have to beat?

December 23, 2026. Phase 1 comparative resource analysis.
No new experiments, timings, fitting, simulations, paid
computations, or amendments to registered outcomes. The arithmetic below
is a sensitivity analysis, not a benchmark observation. Read with
[the encoding derivation](AMPLIFICATION-AND-RESOURCES.md) and
[the original evidence](EVIDENCE.md).

## 1. Compare the answer, not the size of a matrix

Let K=H-E0 I, and psi be the normalized, nonzero longitudinal momentum
probe prepared from the dimer eigenstate. For the isotropic control,
the output is the single number

$$F=\langle\psi,f(K)\psi\rangle,$$

where f has plateau one from 4 to 7 meV, linear shoulders of width
w=0.1 meV, and is zero elsewhere. Preserve the absolute probe intensity
as separate information. The proposed absolute error is 0.05 in this
normalized response, with at least 95% confidence for any randomized
estimation. A provisional allocation is 0.02 filter approximation,
0.02 statistical error and 0.01 for all remaining numerical, preparation,
known-moment and implementation errors. A deterministic method need not
spend a statistical budget. Material-model and finite-temperature
errors are distinct and must be accounted for before comparing to data.

Start with identical periodic 24-, 96- and 128-spin controls, at
J_D=7.02 meV and J/J_D=0.45, on lattices 6x4, 16x6 and 16x8.
The 384-spin, 32x12 example is retained only to illustrate scaling.
Specify the actual sites, momentum, phase convention and probe norm
before a future benchmark; no momentum has been selected by this note.
The material ratio 0.63 is a separate objective. There must be no direct
comparison of a .45 torus to a .63 cylinder or of a T=0 band estimate to
a finite-temperature reconstruction. If a shared classical certificate
settles the answer, the result is classical, including in the hybrid arm.

## 2. The classical methods that matter

| Primary source (checked December 23) | What it establishes; what it does not |
|---|---|
| [Knetter and Uhrig, PRL 92, 027204 (2004)](https://arxiv.org/pdf/cond-mat/0309408v2), pp. 2-4, Eqs. (2)-(8), Fig. 2 | Directly treats the same compound, momentum-dependent neutron response and 4-7 meV region. The effective two-body interaction is order 14 on an 84x84 relative-coordinate block; the order-15 one-body part is semi-infinite. The small-matrix approximation is a real rival, not exact diagonalization of all spins. Their figure uses ratios .603 and .635 and different J_D, with estimated extrapolation uncertainty about 2.5% in peak positions. Their integrated weight at .603 also leaves roughly a quarter outside the one- and two-triplon channels. Neither fact bounds the error in our particular band functional. |
| [Wang, McClarty, Dankova, Honecker and Wietek, arXiv:2405.18475v1](https://arxiv.org/html/2405.18475v1), Fig. 1(b) | Zero-temperature spectral results on a 16x6 cylinder at .63: same spin count as our 16x6 periodic example, different boundaries and coupling. This is evidence of a feasible large classical calculation, not a reported time for our scalar. |
| [Same authors, arXiv:2405.18484v2](https://arxiv.org/html/2405.18484v2), Secs. III.3-5, IV and V; Appendix A | On 16x4 at .63 their dynamical method compares bond caps 1,000, 1,500 and 2,000; the zero-temperature spectrum uses one time evolution. Some finite-temperature width-six traces are not converged at 2,000. Complex-time methods reduce cost at the price of reconstruction uncertainty. Sec. V states the TDVP contraction scaling in MPS and MPO dimensions. Appendix A explicitly identifies projection bias near a product ground state. Neither a finite-temperature sample count nor the bond cap is the cost of a single zero-temperature band query. |
| [Fogh et al., Nature Communications 15, 442 (2024)](https://www.nature.com/articles/s41467-023-44115-z), Methods, MPS calculations | Uses a 20x4 geometry, maximum bond dimension 600 and time increment 0.16/J_D; includes field and anisotropy. It illustrates the range of classical settings, not a matched zero-field timing. |

Give all methods the same ground-state and moment information. Compare
the best available of the following, at equal output accuracy:

1. Triplon effective models, with higher-excitation contributions and
   series/truncation errors included. Precomputed series may be reused
   for scanning many momenta or couplings. For a sparse projected dimer
   calculation retaining at most r triplet dimers, the unsymmetrized
   dimension is sum_{j=0}^r binomial(d,j) 3^j, polynomial in d for fixed r.
   There is no guarantee that fixed r suffices. Do not underestimate this
   baseline or overstate its error just because it is approximate.
2. Dynamical DMRG/TDVP or TEBD, MPS Chebyshev/Lanczos and other relevant
   tensor-network methods. Charge only the work needed for the scalar;
   allow compressed and reused correlators, symmetry, excited-state
   targeting and GPU/CPU acceleration. Confirm convergence as the bond
   dimension, evolution step, basis order and boundaries change.
3. Exact sparse Krylov and linked-cluster moments on small controls.
   Treat certified partial answers and moment-only exclusions as shared
   methods rather than quantum wins.

In particular, a first-principles classical calculation producing the
same accurate band in seconds defeats a minutes-long quantum routine.
If a small effective triplon model suffices, that is a success for the
materials modeling task and a negative result for the quantum claim.

### Matching the error of a classical correlator

There is a direct check for time-domain comparisons. In units with
hbar=1, let c(t)=<psi, exp(i t K) psi> and
hat f(t)=integral f(E) exp(-itE) dE. The trapezoid is the convolution of
the indicator of [4-w/2,7+w/2] with the unit-integral box of width w.
Writing a=4, b=7, one obtains

$$\widehat f(t)=e^{-it(a+b)/2}\frac{4\sin((b-a+w)t/2)\sin(wt/2)}{w t^2}.$$

At t=0 take the continuous limit b-a+w. Fourier inversion gives
F=(1/(2 pi)) integral hat f(t)c(t) dt. Since |c(t)|<=1,

$$|F-\widehat F_{T}|\leq\frac{4}{\pi w T}+\frac{1}{2\pi}\int_{-T}^T
 |\widehat f(t)|\,|c(t)-\widetilde c(t)|\,dt+e_{\rm quad}.$$

Here the approximate integral uses the approximate correlator
$\widetilde c$ on [-T,T] and e_quad bounds its quadrature error.
The first term is a deliberately conservative tail bound (for .02 it
alone is <=.02 at T>=636.62 inverse meV). It is a sufficient horizon,
not a lower limit on a classical algorithm. A sharper estimate using
the actual spectral measure, direct resolvents or a different bounded
filter may require far less work. Conversely, a plotted spectrum with a
small truncation cutoff is not by itself a 0.05-error estimate of F.
If an MPS or reduced-space evolution is differentiable, a useful
independent residual check is

$$\|v(t)-e^{itK}\psi\|\leq\|v(0)-\psi\|+
\int_0^t\|v'(s)-iKv(s)\|\,ds,\qquad t\geq0.$$

This follows by differentiating e^{-itK}v(t) and using unitarity.
It can qualify a correlator error without trusting nominal bond dimension
or agreement between two approximate spectra. Computing a sufficiently
sharp residual integral is itself work and is not demonstrated here.

## 3. Same polynomial, two different computational costs

The amplified walk in [the prior derivation](AMPLIFICATION-AND-RESOURCES.md)
has signal X=I-2K/Lambda and supports a bounded polynomial in X. A
classical Chebyshev recurrence can use this very same affine variable,
so the improved polynomial degree must not be credited exclusively to
the quantum arm. In exact arithmetic set v_j=T_j(X)psi. With
mu_j=<psi,T_j(X)psi>, the product formulas for Chebyshev polynomials give

$$\mu_{2j}=2\|v_j\|^2-1,\qquad
\mu_{2j+1}=2\operatorname{Re}\langle v_j,v_{j+1}\rangle-\mu_1.$$

Thus a degree-D polynomial expectation needs at most ceil(D/2) applications
of X and corresponding inner products, not D diagonalizations. This
is an exact-arithmetic count. In a truncated tensor representation,
errors in the recurrence and moments need a separate check. Optimized
classical filters or triplon bases may need far fewer steps.

The following degree choices round the existing uniform approximation
bound 8 sqrt(7.1 Lambda)/(pi w e_f) upwards, with e_f=.02. The new
128-spin row replaces the need to rely solely on a point beyond a
200-logical-qubit architecture. It has 192 positive addresses (8 bits),
but the full workspace, synthesis and hardware fit remain to be established.

| N | Lambda (meV) | Sufficient D | Same classical polynomial applications | Quantum D/.02 unit scale |
|---:|---:|---:|---:|---:|
| 24 | 122.148 | 38,000 | 19,000 | 1,900,000 |
| 96 | 488.592 | 76,000 | 38,000 | 3,800,000 |
| 128 | 651.456 | 88,000 | 44,000 | 4,400,000 |
| 384 (scaling only) | 1,954.368 | 152,000 | 76,000 | 7,600,000 |

Let kappa denote overhead in the coherent estimation query count, and
tau the time for one full controlled walk including its implementation.
For the unit-scale model Q=kappa D/.02 the walk-only break-even against
the *same* classical polynomial is

$$\tau_C>100\kappa\tau,$$

where tau_C is the mean time per classical application with the inner
products included. Tenfold improvement requires tau_C>1000 kappa tau,
even before other quantum overhead. With kappa=10 and tau=10 microseconds,
these are 10 ms and 100 ms per application. If the best classical method
uses only 1/10 as many applications (at the same per-application cost),
the thresholds instead become 100 ms and 1 s. The more general test is
T_Q<min_j T_C,j, where each T_C,j includes its own overhead, with equal
accuracy and reuse rules. These inequalities are resource targets, not
predictions of the minimum classical cost.

## 4. Quantitative runtime sensitivity against MPS

The observed physics literature supports a TDVP cost proportional to
chi^3 D_MPO + chi^2 D_MPO^2 per local operation (Wang et al., Sec. V).
For a screening estimate, use

$$T_{\rm MPS}=T_{C,0}+\frac{S N c\chi_{\rm eff}^3}{P_{\rm eff}}.$$

S is the number of time steps of one evolution, chi_eff a cubic-average
effective bond dimension over updates, c an effective contraction factor
incorporating MPO width, local Krylov steps, sweeps and the remaining
terms, P_eff sustained floating-point throughput. This is not a universal
TDVP operation count or a lower bound. No values of these parameters have
been measured for our filtered task. Symmetry blocks, changing MPO width,
GPU communication and truncation can substantially change them.

For the sensitivity table choose S=500 (a horizon J_D t=50 with a
hypothetical increment 0.1), c=100, and P_eff=10^13 real FLOP/s. The time
horizon and bond dimensions are motivated by the cited examples, not a
claim of the setting needed for the matched 0.05 error. Throughput is an
assumed sustained fraction of a high-end classical GPU: [NVIDIA H100
datasheet](https://resources.nvidia.com/en-us-gpu-resources/h100-datasheet-24306?download=1),
p. 2, lists 34 TFLOP/s peak FP64 for H100 SXM. One modern GPU and no
cost for CPU, parallel acceleration or other methods is not the definition
of best attainable classical performance. Use optimized CPU/GPU and
cluster alternatives in the actual evaluation. Neither the classical
nor quantum equipment is reserved or purchased here.

| N | MPS work seconds at chi_eff=250 | 500 | 1,000 | 2,000 | Quantum walk seconds, fast case | Slower case |
|---:|---:|---:|---:|---:|---:|---:|
| 24 | 1.875 | 15 | 120 | 960 | 190 | 1,900 |
| 96 | 7.5 | 60 | 480 | 3,840 | 380 | 3,800 |
| 128 | 10 | 80 | 640 | 5,120 | 440 | 4,400 |
| 384 (scaling only) | 30 | 240 | 1,920 | 15,360 | 760 | 7,600 |

The quantum columns use kappa=10, tau=10 or 100 microseconds,
respectively, with the degree scale in Sec. 3. These are assumption-based
component times, not end-to-end measurements. Add T_C,0 and T_Q,0,
respectively, including model preparation, data, certification, synthesis,
verification, control, routing, repetitions and readout not already
charged. A controlled walk lasting 10 microseconds might be infeasible;
it is a design target, not an IBM timing. Increasing tau or kappa by a
factor of ten increases the corresponding quantum time tenfold. A smaller
S, c, or chi_eff can make the classical answer much cheaper. The 500-step
assumption has not been established to meet the band accuracy. If it
does not, replace S and the other parameters by an error-qualified schedule.

Under these explicit assumptions and with zero extra costs, the fast
case at N=96 breaks even with this single MPS model at chi_eff~925;
the tenfold target requires chi_eff~1,993. At 128 spins the corresponding
targets are ~883 and ~1,901. At 96 spins with chi_eff=500, the quantum
arm loses even under the fast scenario (380 vs 60 s); at chi_eff=2,000,
it only just achieves 10x (3,840 vs 380 s). In the slower scenario at
that same chi it is essentially tied. Any cheaper triplon estimate,
lower effective dimension, stronger classical hardware or additional
quantum overhead can eliminate the modeled gain. For nonzero extras
the necessary MPS threshold, for speed ratio s, is

$$\chi_{\rm eff}^3\geq\frac{P_{\rm eff}}{SNc}
\left[s(T_{Q,0}+\kappa D\tau/.02)-T_{C,0}\right]$$

when the right side is positive. This is the prospective region to
investigate, not an established crossing at 96 or 128 spins. The
small effective Hamiltonians of Sec. 2 can make every row irrelevant.

## 5. An explicit finite-shot alternative, and a demanding residual target

The coherent D/epsilon estimate alone does not specify an executable
confidence budget. Consider a second, simpler route when coherent
amplitude estimation is too deep. Suppose a controlled polynomial
unitary is implemented with a signal block for (p_D-p)/B, where
B=R+e_f and R uniformly bounds |f-p|. A Hadamard test including the
signal and probe returns X_i in {-1,+1} with mean <(p_D-p)/B>.
For exact state and signal implementation, the estimator C+B mean X_i
has statistical error <=epsilon_s except with probability delta if

$$m\geq\left\lceil\frac{2B^2}{\epsilon_s^2}\log\frac{2}{\delta}\right\rceil.$$

This is Hoeffding's bound for independent bounded shots; add the
polynomial approximation and other errors from Sec. 1. For a fair
default use p=.5, C=.5 and R=.5, since f is between zero and one.
At epsilon_s=.02 and delta=.05, B=.52 requires 4,988 shots. If an actual
certificate achieves R=.10 with e_f=.02, B=.12 requires 266 shots,
an 18.75-fold reduction in this sufficient shot count versus centering.
Both alternatives need an implementable unitary. A block encoding
with additional normalization b multiplies B by b in the bound; other
control/parity overhead must also be charged. The hypothetical R=.10
has not been obtained. These numbers are not simulation outcomes or
improvements over an optimized prior quantum algorithm.

If each shot costs D controlled walks (unit-normalization sizing only),
the walk count and corresponding time at 10 microseconds are:

| N | Centered walks | Centered seconds | Residual walks (conditional) | Residual seconds (conditional) |
|---:|---:|---:|---:|---:|
| 24 | 189,544,000 | 1,895.44 | 10,108,000 | 101.08 |
| 96 | 379,088,000 | 3,790.88 | 20,216,000 | 202.16 |
| 128 | 438,944,000 | 4,389.44 | 23,408,000 | 234.08 |
| 384 | 758,176,000 | 7,581.76 | 40,432,000 | 404.32 |

There is an important mathematical restriction on that residual goal.
For a real polynomial p of degree m approximating f to R uniformly, the
centered trigonometric polynomial p(cos(theta))-.5 has supremum at most
.5+R. The classical Bernstein inequality (e.g. [Totik,
*Bernstein-type inequalities*, Eq. (1.1)](https://publicatio.bibl.u-szeged.hu/3240/1/2150364.pdf))
bounds its phase derivative by m(.5+R).
Across the upper shoulder (energy 7 to 7.1 meV) it has to change by at
least 1-2R. Hence for R<1/2,

$$m\geq\frac{1-2R}{(.5+R)\,[2\arcsin\sqrt{7.1/\Lambda}-2\arcsin\sqrt{7/\Lambda}]}.$$

At the 96-spin control, the angular width is about 0.00171629 rad;
R=.10 implies m>=777. This is a necessary degree, not a sufficient one.
It rules out claiming that the first few moments alone produce that
uniform polynomial certificate. A probe-specific support or tail
bound could change the estimator design, but one cannot use a smaller
support-only range to normalize a globally unbounded signal polynomial
without addressing leakage or constructing a valid global block.

The concrete design objective is either to find a workable residual
certificate **and** efficiently obtain its expectation, or use the
ordinary centered filter. If certification is expensive or no useful
residual is found, shared classical methods or conventional quantum
spectroscopy may win. Multi-million walk calls are not a resource win
without compilation.

## 6. Hardware budget, next decision, and claims

[IBM's roadmap](https://www.ibm.com/roadmaps/quantum/2030/) is a target,
not a gate clock or guaranteed access. With D=76,000 on the 96-spin
control, even an assumed 200 logical operations per walk costs 15.2
million operations for one filter call. An amplitude-amplification
iterate needs the preparation/filter unitary and its inverse at least;
under that scenario 3 such iterations already use 91.2 million
operations before other costs. A 100-million-gate circuit target cannot
be treated as unlimited coherent depth. A shallow independent-shot
route may fit per circuit while taking many more total gates and wall
time. These are arithmetic diagnostics for assumed gate cost, not a
compiled SELECT or an architecture estimate. A winning design needs
both gate synthesis and error/confidence accounting under realistic
depth restrictions, possibly a much smaller certified filter degree.

The defensible projected case is now explicit: spectral amplification
of the low-energy signal gives a proven local differential advantage
over one standard encoding; a shared adaptive certificate can then
enable a lower-range residual estimator. The classically difficult regime
to target is one where inexpensive triplon and moment models cannot meet
the same tolerance, and the best verified tensor method needs sufficiently
costly evolution. That is a falsifiable crossover hypothesis rather than
a claim of demonstrated or guaranteed quantum advantage. Prior work
by [Hartse and Roggero](https://doi.org/10.1140/epja/s10050-023-00952-6),
Sec. 2 and Eq. (46), already derives strong moment-dependent savings
for Fourier spectral recovery; their nuclear illustration reduces the
number of moments from 42,372 to 339 under its assumptions. Give that
method and standard positive-walk polynomial estimation the same input
state, exact moments and target. No priority or speed claim over them.

Prospective comparison protocol:

- First determine whether effective triplon/CUT, moment-only or small
  projected models already meet the response tolerance. Account for
  missing spectral weight and all truncation error. If so, stop the
  quantum request for that case.
- At 24, 96 and 128 spins obtain a measured, error-qualified classical
  reference for the same scalar; include direct band integration from MPS,
  not only a reconstructed full spectrum. Report wall time, CPU/GPU
  memory, actual step count, bond profile and accuracy. Use the same
  shared preprocessing and amortization on both arms.
- Compile a bounded quantum kernel and the best available quantum
  comparator; measure or estimate logical resources from an explicit
  circuit, not from a query being called a gate. Include controlled-unitary
  oracles, address states, repetitions and confidence. Compare totals
  across a fixed held-out set of couplings/momenta and different applicable
  lattice geometries. Record incorrect outputs and refusals separately.
- Extend the inexpensive positive certificate toward the material
  ratio and compare measured response only after matching physical
  assumptions. Confirm the proposed model-screening decision, and its
  value for magnetic materials design, with sector expertise. A poor
  economic or algorithmic result is grounds to stop, not to increase
  system size indefinitely.

No simulation is needed to state these design requirements in Phase 1.
The tenfold target here is a project goal, not a numeric NSF eligibility
threshold. NSF's
[Phase 1 rubric](https://www.nsf.gov/funding/initiatives/grand-research-challenges/quantum-x/how-it-works)
and [FAQ](https://www.nsf.gov/funding/initiatives/grand-research-challenges/quantum-x/faq)
ask for early evidence, a significant quantified improvement case,
and credible hardware mapping. The present projection does not solve
the remaining material certificate, specify a compiled device, establish
the best classical runtime, or verify a real industrial decision. It is
more informative than extrapolating the earlier ground-energy timings.

Arithmetic checks: table values were recomputed from the stated scalar
formulas (including independent degree rounding, logarithmic shot counts
and cubic break-even arithmetic). These are document checks, not a new
research run. Existing registered outcomes remain at their original pins.
