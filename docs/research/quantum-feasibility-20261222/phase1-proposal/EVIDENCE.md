# Evidence ledger for the Phase 1 concept

Evidence selected from the public GIGI branch `research/quantum-feasibility`,
with last research record `e65af2ae`. Review of existing files only. No
executables, verification scripts, GPU kernels or new solver runs launched
for the application work. No claim of a new independent numerical replay.
The previous independent verification receipts are the evidence cited here.
The existing proof/preregistration records supersede this digest.

## 1. Result hierarchy and provenance

| Source and pin | Evidence relevant to concept | Scope |
|---|---|---|
| [First feasibility panel](../RESULTS.md), registration `2d647a62375c63ccdb48e74c038fc7aa052828a0`, result note archive `49cf4fd8` | Independent published-reference numerical controls and GIGI exact walk moments; deliberate test of sector screening and seed choice | 24 finite problems, 48 parity blocks; failed initial 25% saving target |
| [Integrated adaptive study](../integrated-adaptive-20261222/RESEARCH-NOTE.md), registration `40dbf2b3`, worker `7e60ac53`, reviewed accounting `b8d6a0cc` | Exact strict exclusions, staged acquisition, smaller projected workload | 24 fresh primary synthetic cases; no win against direct classical ground solve |
| [Eight-site stop experiment](../large-window-stop-20261222/RESEARCH-NOTE.md), registration `07f0e678`, implementation freeze `24757d62`, results `2b3f1edd` | Independently verified rational dual certificates and overlap-consistency compression | Four previously unresolved cases, not new holdout; failed accuracy/performance gate; stopped |
| [Period-three ring](../period-three-floor-20261222/RESEARCH-NOTE.md), registration `2399da45`, implementation `6c434b18`, result `6b34cde1`, independent review `562bfbda` | Exact local PSD and kernel proof; six-site exact handoff; post-hoc analytical stronger extension reviewed | Frustrated synthetic chain, not the registered material; not a quantum algorithm benchmark |
| [Overlap GPU study](../hybrid-overlap-gpu-20261222/RESEARCH-NOTE.md), registration `41152df9`, proof/implementation `efd0f0bb`, results `a5fe9212` | Certified seed and accurate phase-estimation simulation; matched classical ground solvers | Six synthetic cases; only weak family has unconditional global preparation guarantee; runtime gate failed |
| [Fixed-coupling spectroscopy](../certified-spectroscopy-20261222/PROOF.md), registration `634ce980`, outcomes `e65af2ae` | Exact fixed-coupling floor/gap in a stated domain, O(d) probe prep, exact sum rules, triplet-energy bound | Analytical; known isotropic dimer mechanism; material 0.63 not certified |
| [Resource analysis](../certified-spectroscopy-20261222/FEASIBILITY.md), `e65af2ae` | Physical candidate and strong literature baselines; ideal logical register/query sizing | No full new spectral response, hardware results or demonstrated crossover |

The prose conclusion for every earlier failed gate is kept intact. This
proposal is not another registered attempt at the random signed spin
ground-energy problem. It synthesizes evidence to motivate a concept
for a different observable.

## 2. Baselines and exact native evidence

The first archived panel reproduced three published controls locally:

| Published-reference control | Saved result | Qualification |
|---|---:|---|
| Reduced H2 VQE total energy | -1.145976854762731 Hartree | Reduced synthetic chemistry control, local statevector circuit, not material-scale calculation |
| IBM 12-site one-excitation floor | 3.1362966948437285 | Numerical vs analytical 3.1362966948437268 |
| IBM Krylov prefixes 1--5 | Max error 5.525e-9 vs printed energies | Ideal model recreation, not IBM device data |
| Four-site Heisenberg ring | -2 (1), -1 (3), 0 (7), +1 (5) | Spectrum and multiplicities recovered at numerical tolerance |

Source: [baseline-receipt.json](../baseline-receipt.json). Published
references and precise model conventions are in the registered protocol
and [research note](../RESEARCH-NOTE.md). The independently replayed
Helike N=12 finite matrices carry a separate status: the archived
vacuum-subtracted first-level response was reproduced, including the
0.9915399533021529 tensor weight at g^2=2. Its own scientific status
remains unresolved; it is neither a new Helike experiment nor a material
ground-state/continuum certificate. See [helike-replay.json](../helike-replay.json).

GIGI's original native `WeightedWalkGraph` source was byte-compared to the
arithmetic-spectrum archive; a study-specific Rust signed-lift adapter
used it to obtain 624 trace moments on 48 parity blocks (13 per block).
Independent Python matrix powers and characteristic-polynomial Newton
sums agreed. The checker also audited 288 saved statevector sets, with
maximum Ritz replay error 2.433e-9 and independent floor error 1.244e-13.
Native source SHA-256 as recorded:
`d3468783468fab600f2e524a6681eea941d2d673e3e3ca5d3672465342a4b824`.
Evidence: [original native source](../engine/src/walks_original.rs),
[independent audit](../independent-audit.json), [panel outcome](../results.json).
The original 48-sector screen excluded only two, preserving 46 jobs vs
the target of at most 36. No genuine quantum shots were saved; all sectors
were simulated for matched comparison. That shortfall and exact
impossibility of further strict exclusions at the fixed incumbent are
important negative controls, not deleted numbers.

## 3. Demonstrated adaptive measurement-work reduction (proxy)

The registered integrated panel had 24 primary fresh problems, plus two
12-spin diagnostics outside the primary gate. At identical 0.05 absolute
energy tolerance and maximum Krylov prefix ten:

| Policy | Jobs started | Evolved columns | Matrix-element budget proxy | Correct / 24 |
|---|---:|---:|---:|---:|
| All | 96 | 864 | 19,200 | 24 |
| Full | 40 | 268 | 5,648 | 24 |
| Cycle2 | 81 | 713 | 15,816 | 24 |
| Hybrid | 81 | 367 | 6,768 | 24 |

Hybrid reduces the matrix proxy by 64.75%, evolved columns by 497/864,
and local simulated bond-exponential applications by 82,560/144,000.
Its maximum error was approximately 0.040580, the same as the other arms.
The strictly certified exclusions are not the same count as jobs avoided:
92 exclusions in the hybrid arm include sectors screened after they start.
The revised accounting explicitly removes the fully polarized and
one-magnon sectors from the projected-work denominator, since the latter
is an n-dimensional signed-Laplacian problem rather than an intrinsically
difficult quantum task.

| Policy | Lower-spin-only matrix proxy | Reduction | Strict lower-spin exclusions |
|---|---:|---:|---:|
| All | 14,400 | -- | 0 |
| Full | 5,248 | 63.56% | 48 |
| Cycle2 | 14,200 | 1.39% | 1 |
| Hybrid | 6,304 | 56.22% | 46 |

This is a retrospective breakdown of saved traces, not a run which
precomputed the upper bound from all high-spin sectors in every arm.
The hybrid's own local workflow was 2.9449 s versus 5.1318 s for All,
but the direct classical ground solver on the same primary panel took
0.025568 s. The ten-spin registered practical gates failed by about 27.4x
(front end alone) and 127.3x (complete hybrid workflow). These are local
observations, not extrapolations. No current quantum/physical crossover
can be deduced.

Evidence: [full result](../integrated-adaptive-20261222/results.json),
[verification](../integrated-adaptive-20261222/verification.json),
[corrected breakdown](../integrated-adaptive-20261222/SPIN-BREAKDOWN.json),
[complete analysis](../integrated-adaptive-20261222/RESEARCH-NOTE.md).

The final larger-window diagnostic must also be disclosed if citing the
spin pipeline: 11/11 new rational duals verified, 5 new strict sector
exclusions but only one of four unique ground-spin labels. Zero of four
met the 0.05 ground-energy tolerance. Combined time 108.572 s vs fresh
direct ground and spin 0.282 s. No further window enlargement authorized.
[Eight-site independent verification](../large-window-stop-20261222/verification.json)
and [research note](../large-window-stop-20261222/RESEARCH-NOTE.md).

## 4. Strong preparation evidence and its limitation

The distinct Pauli-dot reference problem (not the spin-half spectroscopy
Hamiltonian convention) uses a dimer-singlet product and a perturbation
on one physical cross bond per edge. The archived exact theorem gives

    r2 = 3 sum_e epsilon_e^2,
    b = 3 sum_e |epsilon_e|,
    g = 4 - 4 beta z,
    D = 2g - b,

with normalized ground-overlap lower bound $1-r2/D^2$ and energy interval
$[E_0-r2/D,E_0]$ if $b<g$. In the registered weak regime with e edges,
these reduce to $p\ge 1-3/(25e)$ and interval width $3g/(20e)$.
At fixed absolute energy tolerance that width eventually makes a further
ground-energy query unnecessary, while the coupling per edge goes to zero.
It does not transfer to nonvanishing perturbation strengths in the stress
regime. The exact fixed-coupling spectroscopy theorem addresses a different
Hamiltonian and differently chosen output; the proofs are not combined
to claim an overlap bound at the material point.

| Case | Proved squared overlap lower | Observed dimer p | Observed Neel p | Dimer median absolute energy error | Hybrid GPU s | Fastest local classical s |
|---|---:|---:|---:|---:|---:|---:|
| 8 weak | 0.970000 | 0.990376 | 0.061682 | 0.0009413 | 28.808 | 0.00317 |
| 8 stress | withheld | 0.982207 | 0.060982 | 0.0008802 | 10.429 | 0.00162 |
| 12 weak | 0.982857 | 0.996611 | 0.015139 | 0.0024495 | 27.670 | 0.00552 |
| 12 stress | withheld | 0.973923 | 0.013878 | 0.0006019 | 25.406 | 0.00662 |
| 16 weak | 0.988000 | 0.997630 | 0.003755 | 0.0025334 | 27.456 | 0.09017 |
| 16 stress | withheld | 0.963869 | 0.003201 | 0.0025601 | 19.870 | 0.05192 |

The six fixed 101-shot simulated QPE medians using the dimer seed meet
the tolerance 0.025; zero of six using the Neel seed do. For the three
weak cases the ideal independent-QPE median failure upper bounds are
6.096e-7, 1.829e-7 and 1.106e-7 (rounded upward). These are about
sampling in an ideal model, not about a device.

The first 16 moments of the eight-spin weak case agreed with an explicit
ancilla-SELECT/reflection check to 1.8874e-15 maximum absolute error.
The actual GPU computes the mathematical sparse recurrence for the ideal
QPE distribution (no Trotter step); local software version and independent
verification are archived. It is a GPU simulation of a quantum algorithm,
not a hardware realization. Every classical solver was given the same
physical Hamiltonian and a dimer seed option. The fastest validated
classical result beats the hybrid in all six cases. The prepared-state
comparison is a real controlled effect but the Neel state is not the best
available algorithmic seed or a competitive direct classical solver.

Source: [full proof](../hybrid-overlap-gpu-20261222/PROOF.md),
[result note and tables](../hybrid-overlap-gpu-20261222/RESEARCH-NOTE.md),
[results](../hybrid-overlap-gpu-20261222/results.json),
[verification](../hybrid-overlap-gpu-20261222/verification.json).
The saved verifier reports `passed: true`, six cases, six certificates,
six successful DMRG comparisons, and result SHA-256
`0689c0512cef42754d6076fb33b3f514dffde43dc2fe6b681e5f69bb898578c3`.
The six certificate checks include correct refusals. This is a check of
the numerical and analytical scope, not an assertion of six proven
stress/weak ground overlaps.

## 5. Exact geometry evidence

The earlier GIGI research line asks what geometry can decide before a
spectrum is calculated. A separate spin-chain example has Pauli convention

$$H(t)=-\sum_i a_i\sigma_i\cdot\sigma_{i+1}
       +t\sum_i\sigma_i\cdot\sigma_{i+2},\qquad a=(7,4,3,\ldots).$$

On rings of n=3m>=6 the polarized energy is $-14m+3mt$.
At t=1 a positive triangle decomposition and its common-kernel rigidity
prove that only the polarized multiplet reaches the floor. For n=6 the
first competing sector is a singlet at $(52-2\sqrt{235})/21$ (about
1.016218). The exact result is not a global six-to-infinite handoff
formula. The review strengthens the positive-increment kernel argument
to the non-2-periodic case; the prior-art comparison remains qualified.
Six known controls and finite checks were archived, and the separate
review reproduced the matrix-rank and determinant results by independent
methods. Read [the note](../period-three-floor-20261222/RESEARCH-NOTE.md)
and the [verification](../period-three-floor-20261222/verification.json).
The note credits the three-vertex octopus/perfect-square identity as
known. No priority claim is made for that identity or for solving the
fully polarized energy. Use this result as a short illustration of
structural floor methods, not as an unrelated benchmark offered in place
of the spectroscopy objective.

For the new fixed-coupling spectroscopy model the floor bound, exact
preparation and normalized moments are in
[PROOF.md](../certified-spectroscopy-20261222/PROOF.md). The direct
triangle bound covers r<0.5. Loew and Mueller-Hartmann reported a
larger-cluster lower bound 0.5914; a 2026 public note reports 0.6085 on
specified even square tori. Those sources and their verification limits
are in [FEASIBILITY.md](../certified-spectroscopy-20261222/FEASIBILITY.md).
No new calculation on those clusters or material data has been made.
No ground state at 0.63, gap there, or robust anisotropic probe is
claimed certified in this proposal.

## 6. Review and future reproduction

All cited files are relative to tracked research records in this branch.
The dates, source registrations, first-run evidence, independent checkers
and SHA256SUMS manifests are preserved. To reproduce a study later, use
that study's documented scratch-copy procedure and frozen dependencies;
never run an original experiment over its only evidence copy. The Phase 1
working draft contains no new study receipt because the author requested
no new research runs. A check of Git paths, bytes and existing recorded
numbers is not a claim that the numerical studies ran again today.

Read-only packaging checks completed for this packet: every relative
Markdown link to a local file resolved. SHA-256 computed from the existing
result files matched the previously recorded hashes:

| Archived results.json | SHA-256 |
|---|---|
| Hybrid GPU | `0689c0512cef42754d6076fb33b3f514dffde43dc2fe6b681e5f69bb898578c3` |
| Integrated adaptive | `45c91881c6596727074960c4d850ea8eb7976f4017df537ca2d952e965df9b33` |
| Period-three | `a083320ecd5d522d1d91e8f9242dea0cbc3d776b5cdbf941adc3b4ddd68e6888` |
| Eight-site stop study | `36f758543ed915d8b5c0ee63d7cc7b7df3be49dd83ce2978db77ec10e5dfa0e2` |

This is byte verification only, not replay of a numerical verifier.
