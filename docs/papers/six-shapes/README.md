# The Six Shapes of the Small Room

*The Chern–Simons superpotential, Helike, and the breathing competitor.* B. R. Davis (Davis Geometric), November 2026.

**Posted:** Zenodo, [doi:10.5281/zenodo.24658553](https://doi.org/10.5281/zenodo.24658553). Source revision: tag
`six-shapes-v1` (commit `d7a266e`). Part of *The Lowest Note*,
[doi:10.5281/zenodo.24599460](https://doi.org/10.5281/zenodo.24599460).

## What this paper is

On a small Berger sphere I quantize the homogeneous Yang–Mills fields and get the undressed reduced model: an operator `H = -1/2 Δ + V` on colour-invariant functions of `q ∈ g^3`. This paper retains the homogeneous modes only; that truncation is a choice, separate from the smallness of the running coupling. I show that `V` is half the squared gradient of a superpotential `W`, which is the Chern–Simons functional rescaled by the coupling. Using that, I work out the six physical shapes of oscillation about the winding-one vacuum in closed form. One Hessian direction does three jobs there: the breathing competitor is the softest normal mode at the winding-one well, the sole downhill direction of the superpotential, and the source of the difference in harmonic zero-point energies between the two wells. The gradient path and the charge bounds use other parts of the same superpotential geometry. Then I fence in which shape carries the lowest excitation of the reduced model: Helike, the charge-±2 normal-mode doublet in which frame and colour rotate together, or the charge-0 breathing competitor.

Main results, as stated in the introduction (T1)–(T9):

| | Result | Where | Standing |
|---|---|---|---|
| T1 | `V = 1/2 |∇W|^2`, `W = CS/(2√t g^2)`; `H` factorizes; the exact ground energy satisfies `E_0 > nS/2` (the harmonic zero-point energy of the origin well) strictly | `thm:floor` | proved here (for g ≠ su(2) the discreteness rests on the Austing–Wheater cubic bound, which I cite) |
| T2 | Vacua correspond to Hom(su(2), g): finitely many Morse–Bott orbits; inertia and offset per spin; long-root well has offset `ω_C` and index 1 | `thm:vacua` | proved here (Whitehead's first lemma, Sylvester's law and root-system facts cited) |
| T3 | Six shapes at `q_MC`: `ω_C`, `μ_+`, `ω_H = 2/√t` (×2), `√t + 1/√t` (×2); `ω_C` is the lowest for every t; the well offset is exactly `ω_C` | `thm:six`, `cor:order`, `prop:saddle`, `prop:offset` | proved here |
| T4 | A gradient line joins the wells with Agmon action `1/(2√t)`, attaining the Bogomolny bound; the straight segment has excess `(1-1/t)^2/18`; transports to every compact simple g with action `I/(2√t)` | `thm:path-action`, `prop:path-straight`, `thm:path-transport` | proved here (unstable-manifold theorem cited) |
| T5 | At the origin, t > 1: the charge-±2 quasimode centres are unchanged to all algebraic orders (exponentially small residual); the charge-0 quasimode centre moves by `-2κ_ad(1+1/t)g^2` (residual `O(g^3)`) | `thm:origin-split` | proved here as quasimode statements (spectrum nearby); by themselves no exactly flat eigenvalue, no counting, no assignment of an eigenvalue to a well; at SU(2), t = 3, s = 1 the count of App. C identifies these as unique levels in their sectors near the limiting energy |
| T6 | Harmonic switch `s_0*(t) = (t+2)(√(t+8)-√t)/(4√t)`, in the window iff t > 1; at SU(2), t = 3: H8 at s = 1 and an exact inter-sector degeneracy `E_{1,0} = E_{0,±2}` at some `s* ∈ (1, 1.15)` with endpoint order reversal, for sufficiently small g | `thm:switch0`, `thm:switch-small`, `prop:source-minimum`, `thm:orbit-count` (App. C) | proved here: (S) at the two fixed endpoints s = 1 and s = 23/20 (App. C) and (M) at s = 23/20; no numerical g threshold, no location, uniqueness or transversality claim, nothing at the registered couplings |
| T7 | Charge barrier `|∇W|^2 ≥ |X_hor|^2/t` (sharp); charge floor `E_{0,m} ≥ σ + m^2/(4tσ)` for `|m| ≤ 2√t σ`, and `|m|/√t` beyond | `thm:fences-barrier`, `thm:fences-floor` | proved here |
| T8 | Certified bound `E_{1,0} < 5.12221 < 274/(30√3)` on the second charge-0 eigenvalue (a level number, not a mode identity) at t = 3, s = 1, g² ∈ {0.002, 0.004, 0.03, 0.05, 0.07}; every charge with \|m\| ≥ 7 is fenced out | `thm:fences-ceiling`, `cor:fences-seven`, App. A | computer-assisted (Arb interval enclosure and pencil inequalities); a separate floating-point computation cross-checks the code |
| T9 | Simple neutral ground state and first excitation strictly below every nonzero charge at all five registered couplings in reduced SU(2), t = 3, s = 1 | `thm:h8-registered`, Tables `tab:h8-charge-floors` and `tab:h8-registered` | geometric charged floors, published tail, and exact comparisons against T8 |

## Standing

The neutral handoff (§8, Appendix D) is separate from the inter-sector switch in
(T6). On the scale `s = 1 + λg²`, the two lowest neutral states exchange their
probabilities of occupying the winding-one tube near `λ = 6ω_C/5`. An exact
half-weight point has `s = 1 + (6ω_C/5)g² + O(g³)`. This is proved for reduced
SU(2) at t = 3 and sufficiently small g. The exact connecting path gives
the logarithmic rate `-g² log(min G) → 1/(2√3)` for the minimum neutral gap
on that moving source interval. The source width between 25% and 75% winding-one
weight is asymptotic to `12g²/(5√3)` times the minimum gap. The half-weight
source is unique there. Appendix F gives the leading gap
`C* g^(-5/2) exp[-1/(2√3 g²)]` with an exact positive flux formula for
`C*`. Its outward one-path enclosure is
`0.9905565925 < C* < 0.9905565995`, certifying the rounded `0.99056`.
The asymptotic theorem does not give a numerical finite-coupling threshold.
The separate finite estimate in Section 8 and Appendix F fixes
`g = 10^-20`: with `h = g²` and `T_h = h^(-5/4) exp[-1/(2√3 h)]`,
both the half-weight gap and the unique minimum on that window, divided by
`T_h`, are in `(0.98748, 0.99363)`. The minimum is within
`2.2e-8` of half weight and differs from the half-weight gap by
less than `1.3e-15` in relative terms. The 25–75 percent source width
divided by `h T_h` is in `(1.368, 1.377)`.
These do not certify the separate inter-sector crossing at a named coupling.

Every result is about the undressed reduced model only. The paper does not order the physical carriers (that needs H2b), and it makes no claim about the mass gap.

**Post-v1 result:** [Step 4 and H8 at the five registered couplings](../../research/h8-registered-closure-2026-11-29.md)
are closed for reduced SU(2), t = 3, s = 1. A simple neutral ground state
and strict separation from every charged sector make the first
excitation neutral at those five points. The posted PDF is unchanged.

The physical comparison (H2b, H2), a finite-coupling sourced-switch
location at the registered controls, and harmonic-count extensions
beyond the proved source interval are not settled by this closure.

## Build

```
cd docs/papers/six-shapes
PATH=/usr/local/texlive/2025/bin/universal-darwin:$PATH pdflatex paper.tex
PATH=/usr/local/texlive/2025/bin/universal-darwin:$PATH pdflatex paper.tex
```

The build needs `../dgstyle.tex`. The bibliography is a hand-written `thebibliography` in `refs.tex`, so there is no BibTeX step. Don't run several builds in this folder at once, because they overwrite each other's `paper.aux`. Use `-output-directory` for scratch builds.

## Files and the source notes each section draws on

Paths are relative to the repository root.

| File | Content | Source notes and checks |
|---|---|---|
| `sections/s0-abstract.tex` | abstract | — |
| `sections/s1-intro.tex` | the small room, the two carriers, (T1)–(T9), what is not claimed | `docs/papers/helike-quantum-probe/report.tex` (davisreport); `docs/research/h8-rest-of-the-route-2026-11-27.md` |
| `sections/s2-setup.tex` | Berger sphere, homogeneous fields, operator, symmetries, Theorem A, Maurer–Cartan line | `docs/research/h7-cubic-quartic-proof-2026-11-27.md`, `research/h7-cubic-quartic-20261127/`, `scripts/check_h7_cubic_quartic.py`; davisreport |
| `sections/s3-superpotential.tex` | superpotential identity, `W = CS`, factorization, strict floor | `docs/research/h8-vacuum-floor-proof-2026-11-27.md`, `research/h8-vacuum-floor-20261127/`, `scripts/check_h8_vacuum_floor.py` |
| `sections/s4-vacua.tex` | vacua for every compact simple g, hypothesis (S), Corollary B | `docs/research/h8-vacuum-floor-proof-2026-11-27.md`, `docs/research/h8-small-coupling-switch-deduction-2026-11-27.md` |
| `sections/s5-six-shapes.tex` | Hessian at `q_MC`, the six shapes, saddle, offset | `docs/research/helike-bundle-framing-math-2026-11-27.md`, `docs/research/helike-vacuum-shape-diagnostic-2026-11-26.md` |
| `sections/s6-path.tex` | Agmon action, gradient line, transport to every g | `docs/research/h8-interwell-proof-2026-11-27.md`, `docs/research/h8-group-transport-proof-2026-11-27.md`, `scripts/check_h8_interwell.py`, `scripts/check_h8_group_transport.py`, `formal/h7-cubic-quartic/H8Interwell.lean` |
| `sections/s7-origin.tex` | origin splitting | `docs/research/h8-origin-splitting-proof-2026-11-27.md`, `scripts/check_h8_origin_splitting.py`, `scripts/check_h8_origin_fock.py`, `research/independent-checks-20261127/h8_origin_fock.json` |
| `sections/s8-switch.tex` | harmonic switch, proof of (M) at s = 1.15, H8 and an inter-sector degeneracy at small coupling | `REFEREE-REPORT-2026-11-28.md`, `docs/research/h8-small-coupling-switch-deduction-2026-11-27.md` |
| `sections/s9-fences.tex` | charge barrier, charge floor, min–max lemma, certified ceiling | `docs/research/h8-charge-tail-proof-2026-11-27.md`, `scripts/check_h8_charge_tail.py`, `scripts/h8_step3_certify.py`, `research/h8-step3-certified-20261128/receipt.json` |
| `sections/s9b-registered-h8.tex` | geometric lower bounds, H8 theorem and five comparisons | `docs/research/h8-registered-closure-2026-11-29.md`, `research/h8-registered-closure-20261129/receipt.json` |
| `sections/s10-open.tex` | physical comparison, quantitative sourced switch and remaining counting problems | `docs/research/h8-rest-of-the-route-2026-11-27.md` |
| `sections/appA-certification.tex` | the certified computation and its audit | `scripts/h8_step3_certify.py`, `research/h8-step3-certified-20261128/receipt.json`, `docs/research/borrowed-routes-20261128/H8-step3-certified-audit.md` (audit); all pinned at revision `5e47b7d` |
| `sections/appB-notation.tex` | symbol table | — |
| `sections/appC-orbit-count.tex` | proof of (S) at the two endpoints and exact signed-charge ledger | `scripts/check_h8_orbit_well_count.py` |
| `sections/appD-neutral-handoff.tex` | isolated neutral pair, well weights, gap profile, width law, and matching logarithmic bounds from a connecting tube | `scripts/check_h8_orbit_well_count.py` (exact source, oscillator, and proof-algebra checks; no spectral calculation) |
| `sections/appE-figure-sources.tex` | source ledger for all figures; §8 gives the handoff input table | `make_figures.py`, formulas, registration and certified receipt |
| `sections/appF-neutral-prefactor.tex` | transverse quadraticity, matched tails, projected flux and certified rounding | `python scripts/certify_six_shapes_prefactor.py` (outward Arb enclosure); `python scripts/check_six_shapes_prefactor.py` (floating-point cross-check) |
| Appendix F, finite-coupling subsection | whole-cut action, true matched flux, spectral projection, and named-coupling gap and width | [Exterior and projection proof](../../research/six-shapes-finite-cut-action-2026-11-28.md); [common-domain local proof](../../research/six-shapes-finite-local-flux-2026-11-28.md); `python scripts/certify_six_shapes_finite_cut_action.py` and `python scripts/certify_six_shapes_finite_local_flux.py` |
| `refs.tex` | bibliography; every entry is cited | — |

My point-by-point response to the 28 November report is `REVISION-2026-11-28.md`.
