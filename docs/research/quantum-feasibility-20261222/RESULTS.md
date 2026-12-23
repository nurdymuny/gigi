# Which Quantum Measurements Are Enough? -- local feasibility result

December 22, 2026. **STOP under the registered rule.** The certificate works; the proposed quantum job reduction does not meet the required feasibility signal. No cloud, quantum device, paid API, or published outcome. Registration was committed and verified remotely before the first computation at `2d647a62375c63ccdb48e74c038fc7aa052828a0` on `research/quantum-feasibility`.

## What I asked

Can a classical symmetry-resolved certificate decide that some quantum calculations are unnecessary? The question was about a finite, half-magnetization spin-model space, not a catalyst, the full quantum Yang-Mills theory, or the unrestricted ground state of the material Hamiltonian. I first reproduced three existing reference calculations, independently replayed Helike's finite matrices, and then scored one fixed 24-case panel (six or eight spins, signed exchange couplings, two spin-flip parity blocks per case). All comparisons use the exact same models, seed choice, evolution settings, tolerances and Krylov basis cap, as registered.

## Published baselines and Helike

| Gate | Result | Reference |
|---|---:|---:|
| Reduced hydrogen molecule, local Ry VQE and diagonalization, total Hartree | -1.1459768547627318 | -1.1459768547627318 |
| IBM 12-site one-excitation exact floor | 3.136296694843727 (rounding) | 3.136296694843727 |
| IBM first-row S,H max difference from three-decimal prints | 0.000680266 | within 0.002 |
| IBM Krylov dimensions 1--5 max energy difference | 5.525e-9 | within 2e-4 |
| Four-site Heisenberg ring | spectrum and multiplicities reproduced | -2 (1), -1 (3), 0 (7), +1 (5) |

The IBM late, ill-conditioned dimension-10 Toeplitz estimate is 3.2236633310 versus the published 3.2236475159; same rank 8, difference about 1.58e-5. Both are approximate, not exact floors. All three reproduction gates pass. The source comparison is local ideal circuit evaluation (Ry and exact two-spin gates in a statevector, using the ancilla expectation identities), not a device replay. The separate directly projected Gram and exact-time Gram sequences are in `baseline-receipt.json`.

The independently diagonalized N=12 Helike matrices and recomputed vacuum-subtracted first-level weights agree with the pinned archive through every registered tolerance. At g^2=2 the five tensor components carry `0.9915399533021529` of the finite-basis excited response into the first excited level. The scalar weights at g^2=0.5 and 1 are `0.30321470315260063` and `0.36578825677111465`. Tiny opposite-channel weights are kept in `helike-replay.json`. The archive's original status remains UNRESOLVED; this is a saved-matrix replay, not continuum convergence, newly assembled physical operators, or an independent laboratory result.

## Frozen outcome (one panel, 48 blocks)

| Policy | Hypothetical r=10 sector jobs | Problem floors within 0.05 (of 24) | Worst absolute error | Matrix-element budget proxy |
|---|---:|---:|---:|---:|
| No screen | 48 | 22 | 0.6609793 | 9600 |
| Gershgorin | 48 | 22 | 0.6609793 | 9600 |
| Gershgorin + power sums | 48 | 22 | 0.6609793 | 9600 |
| Plus full atom-removal | 46 | 22 | 0.6609793 | 9200 |

The full test eliminates two additional sector jobs (4.17%), with no incorrect exclusions and no reduction in the identical numerical baseline's accuracy. The required reduction was 12 jobs (25%); the primary feasibility signal therefore fails. The 400 difference is only a projected real matrix-element budget proxy, not shots, circuit executions or measured hardware time. All 48 sectors were simulated in order to compare methods on the same data.

### Two exact witnesses

| Case | Excluded parity | Incumbent upper bound U | Excluded floor (numeric diagnostic) | First maximum power |
|---|---:|---:|---:|---:|
| n6-08 | -1 | -21 | -20.86748302446 | 12 |
| n8-06 | -1 | -27 | -25.66435327786 | 8 |

The two Christoffel polynomials strictly separate all atoms of A=M I-H from T=M-U. In an independent exact Sturm check the variations at the shifted threshold and positive infinity are respectively (2,2) and (3,3). There are zero roots beyond the threshold and the polynomial is strictly positive there. Independent Sylvester tests on the integer shifted matrices have all 10 and 35 leading principal minors positive, respectively. These are genuine strict exclusions, not guesses made using a probe.

An important further diagnostic was already recorded for all 48 sectors: the exact positivity test H_s-U I succeeds in **exactly two**. Thus, on this panel and with this fixed incumbent, no sound method for that strict exclusion predicate could have excluded any additional sector. Longer walk budgets alone would not repair the shortfall. The limiting factor here is the available upper-energy bound, not the strength of this particular moment certificate. This is specific to the fixed panel and U, not a general statement about quantum spectral exclusion.

## Probe and accuracy diagnosis

The MATCH weighted pairing seed raises the mean lowest-level weight relative to CAT (0.30445 versus 0.22407), but it reaches the sector floor within the registered numerical tolerance on only 35/48 sectors, versus 38/48 for CAT and 38/48 for the fixed nearest-neighbor pairing. The selected seed is CAT 17 times, FIXED 11 and MATCH 20. This is neither a geometry advantage nor a validated state-preparation improvement. The conventional weighted-pairing procedure is identical to MATCH.

The two problem-floor misses occur at n8-03 and n8-11. In n8-03, the lowest sector has a selected CAT state with squared ground overlap about 0.005513; even the separate exact-time r=10 quantum Krylov diagnostic misses that sector's floor by about 2.34119. The different parity sector supplies the less-bad minimum, with total problem error 0.66098. The failure persists without Trotter error; a lower Rayleigh value is not a guarantee of enough low-level spectral weight. The second miss has error 0.08270 and also persists with exact-time evolution. No seed or threshold was retuned after viewing results.

## Verification and cost

- Pinned GIGI `WeightedWalkGraph` source unchanged, SHA256 `d3468783468fab600f2e524a6681eea941d2d673e3e3ca5d3672465342a4b824`. Local Rust adapter takes two exact graph counts per signed-lift vertex. 2160 native walk-method calls, all 624 moments (13 per block) agree with independent Python matrix powers; independent audit also recovers all moments from characteristic-polynomial Newton sums. The audit uses independent permutation-operator matrix assembly, and SVD Ritz calculations on all 288 saved statevector sets. Max replay Ritz error 2.433e-9 and independent floor error 1.244e-13. Symmetry leakage below 2.67e-16, largest statevector difference from ideal exact time 0.007012.
- Planted missing-mode, signed triangle, threshold equality, singular moment matrix and positive/negative atom-rule controls pass. Replacing the signed triangle with its entrywise absolute value changes the registered third moment, so that sign-removal control is genuinely discriminating.
- Sum of observed times for 48 blocks: native moment calls including local process overhead 1.275 s; independent Python moment recurrence 0.885 s; direct dense eigensolves 0.0117 s; direct sparse eigensolves 0.0636 s. The full screen's 3.892 s includes its validation and both moment implementations. Timings are illustrative local measurements, not matched asymptotic performance claims. Even native moments alone cost far more than direct dense eigensolving on these tiny matrices. Trace enumeration over all vertices is not a scalable quantum-access assumption.
- All calculations ran locally; the Rust build used `--offline`. No cloud expenditure, no real quantum hardware, no new Helike physics run. No competitor submissions or result publication. Nothing here supports the high quantified end-to-end improvement required for Quantum+X Phase 1.

## Decision for the competition

Do not scale this implementation or put it forward as a quantum-advantage candidate. The reliable result is a narrow proof-of-concept of exact symmetry screening with a real GIGI primitive. The failed reduction and the difference between trial energy and low-state overlap identify where a different algorithm would have to improve. An eventual independently registered follow-up could study a cheap, non-enumerative way to tighten the incumbent and select complementary state-preparation probes, with matched conventional quantum baselines and resource estimates. That is a recommendation only, not a newly executed or approved experiment. Do not spend on that work without a credible analytic cost case and further author approval.
