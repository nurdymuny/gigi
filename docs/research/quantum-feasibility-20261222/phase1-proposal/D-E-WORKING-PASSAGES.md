# Phase 1 | Comparison and expected gains

December 23, 2026. Proposed classical comparison and conditional resource
estimates, supplementing Sections D and E of [the research outline](PHASE1-ENTRY.md).
The mathematical support and assumptions are in
[MATCHED-COMPARISON.md](MATCHED-COMPARISON.md). This is a preliminary
research concept, not a submitted application.

## D. Comparison (limit 3,000 characters in preview)

I don't need a classical computer to produce an entire spectrum if I'm
only asking the quantum computer for one number. I want both to tell
me how much response lies in the same energy band, at the same momentum,
with the same error budget.

Knetter and Uhrig have already modeled the 4-7 meV region of this
compound through effective triplon interactions. Their two-triplon
calculation uses a small relative-coordinate interaction matrix rather
than the full many-spin space. If that approach can give me the band
weight to the required accuracy, it should win. Wang et al. have also
calculated zero-temperature spectra on 96-spin cylinders with dynamical
DMRG. I will compare direct band estimates using those methods, including
triplon-series and higher-excitation errors, tensor bond dimension and
time-step convergence. On small cases I will use sparse Krylov and exact
moments as controls. Each method gets the same starting state and
certificates, and the same opportunity to reuse previous computations.

My preliminary simulations tested two parts of the design on other
spin problems. A prepared dimer state reached the specified 0.025
ground-energy tolerance in six of six cases; the Neel preparation did
not reach it in any. Only three weak-coupling cases had the global
overlap guarantee. In a separate registered 24-case study, the adaptive
method reduced the projected matrix-element workload from 19,200 to
6,768 with all 24 answers within 0.05 of the reference energy. Excluding
the easy high-spin blocks retrospectively, the reduction was 56.22%.
The direct classical ground-energy solver was nevertheless faster.
Those results are the reason I changed the question from the ground
energy to the response of a specific excitation, not evidence that I
have already beaten classical spectroscopy.

## E. Expected gains (limit 4,500 characters in preview)

The first saving comes from the way I encode the energy. An exact
positive decomposition of the shifted Hamiltonian supplies the quantum
walk's local reflections. The energy sensitivity improves by
sqrt(1+Lambda/E) compared with the centered signed-swap encoding. At
96 spins, coupling ratio .45 and J_D=7.02 meV, that is a factor of 8.4
to 11.1 across the 4-7 meV band. It grows with the square root of spin
count at fixed excitation energy. This compares two quantum signals,
not two computers. It is established in the positive-decomposition
domain, not yet at the material's .63 coupling.

For the actual band weight, a conservative uniform polynomial filter
gives sufficient degrees of 38,000, 76,000 and 88,000 at 24, 96 and
128 spins for approximation error .02. Classical Chebyshev recursion
can use the same rescaled operator and obtain the expectation with half
as many matrix applications. My advantage has to come from the complete
cost of obtaining the answer, not simply from having a better polynomial.

Here is the region I want to investigate. For coherent estimation at
statistical tolerance .02, assume ten times the degree-over-tolerance
query scale and a full controlled walk taking 10 microseconds. The
projected walk costs are 190, 380 and 440 seconds at the three sizes.
A tenfold slower walk raises each time tenfold. Against a classical MPS
model of 500 time steps, effective contraction factor 100 and sustained
10 TFLOP/s, the modeled work at effective bond dimension 1,000 is
120, 480 and 640 seconds, respectively. At effective bond dimension
2,000 it is 960, 3,840 and 5,120 seconds. Wang et al. report calculations
with bond caps up to 2,000 at .63, not our required effective dimension
or execution time. These are sensitivity estimates. A tenfold MPS-only
saving is possible at 96 or 128 spins under the fast/high-bond assumptions;
a cheaper triplon calculation or a lower bond dimension may defeat it.
The additional costs of both workflows remain to be established. I
have not measured a matched classical crossover or compiled a
10-microsecond walk.

The second opportunity is to stop calculating a known contribution.
For an independent-shot estimator at .02 error and 95% confidence,
4,988 shots suffice under a simple bound with a centered filter.
If my certificates reduce the uniform residual to .10, 266 shots
suffice under the same bound, with a .02 polynomial approximation error.
For 96 spins these correspond to 3,791 and 202 walk-only seconds in a
unit-normalization model at 10 microseconds per walk, before overhead.
That conditional residual is not established: I need to obtain its
expectation classically at lower cost than the quantum work it displaces.
If I can resolve the band completely with classical certificates, I
won't ask the quantum computer to measure it at all. The intended total
normalized-weight error is .05, with .01 left for other errors.

My target is a tenfold reduction in total cost per accurate band decision
in the regime where inexpensive classical triplon models and low-rank
approximations cannot settle it. I will test that against the fastest
qualified classical methods and prior moment-informed quantum algorithms,
including state preparation, certification, synthesis, fault tolerance
and readout, not just walk counts. The comparison can fail, even if
the signal-amplification theorem is correct. That is the practical
question this project is designed to answer.

## Remaining research questions

- The industrial use case: what specific model is retained or
  excluded based on the band observable, and why does that improve the
  energy-sector workflow? No customer requirement, commercial savings
  or refrigerant performance has been validated.
- Neither a measured scalar crossover nor a hardware-ready circuit
  is on record. A uniform R=.10 needs
  degree at least 777 in the 96-spin case, a real constraint on the
  additional certificate work.
- The original first-run and stopped-study records remain unchanged:
  [evidence](EVIDENCE.md), [primary sources](MATCHED-COMPARISON.md)
  and [mathematics](AMPLIFICATION-AND-RESOURCES.md).

No new research run or paid computation was performed for these passages.
