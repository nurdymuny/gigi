# Review guide: *The Six Shapes of the Small Room* (draft, 28 November 2026)

## Build
```
cd docs/papers/six-shapes
pdflatex paper.tex && pdflatex paper.tex      # TeX Live 2025; uses ../dgstyle.tex
```
Appendix C contains the two-endpoint proof of (S) and the signed-charge count.
Appendix D proves the neutral wavefunction handoff. Read the landscape in §6
with the local energies and repeated sections in §8 for the visual sequence.
Run `python -B scripts/check_h8_orbit_well_count.py -v` from the repository root
for the exact count, source-tilt and oscillator-isolation checks.

## What to read, and in what order
1. **Abstract and §1 (Introduction).** The list of main results (T1)–(T8) is the contract of the paper. Each item names
   its standing: proved here, proved and cited, computer-assisted, conditional, or open.
2. **Each section's first sentence and its "In plain words" aside.** Read these alone first: do they tell the story
   without the proofs?
3. **The theorems and proofs**, section by section.

## What to check
- **Mathematics.** For each theorem: are the hypotheses stated, and is every step justified? The key computations to
  re-derive are:
  - the superpotential identity (§3);
  - the Hessian table at the winding-one vacuum (§5);
  - the action 1/(2√t) (§6);
  - the cofactor annihilation and the coefficient −2κ_ad(1+1/t) (§7);
  - the switch closed form s₀*(3) ≈ 1.1436 (§8);
  - the charge barrier (§9).
- **Standings.** No statement may be stronger than its proof. Conditional results must name their hypotheses ((S) in §4;
  it is proved for SU(2), t = 3 at s = 1 and s = 23/20 in Appendix C, and (M) is proved at the control, Proposition (M) in §8). The register is `docs/research/closed-set-20261127/CLOSED-SET.md`.
- **Scope.** Everything concerns the reduced model. Check that no sentence suggests a statement about the full theory.
- **Style.** Is it as plain as possible without losing a detail? Mark anything that is dense without need, or plain at
  the cost of precision.
- **Length.** Mark proofs that could move to a supplement (candidates: the
  classification in §4, the transport in §6, the certification in Appendix A).
- **Figures.** Seven, made by `make_figures.py` from closed forms and the committed certification receipt (rerun:
  `python make_figures.py`). Appendix E lists the provenance for every figure, and its "Plotted values" tables give the drawn numbers at representative points (written by `make_figures.py` in the same run as the figures); §8 has the handoff input table.
  Check that each one shows what its caption claims, and no more:
  1. the six shapes (§5);
  2. the landscape and the gradient path (§6);
  3. the origin splitting, first order only (§7);
  4. the harmonic switch (§8);
  5. the neutral handoff's local energies (§8);
  6. its two well profiles and their changing weights (§8);
  7. the fences (§9).

  One colour per shape throughout: competitor blue, Helike orange, partner green, charge-1 pair violet.

## Source notes behind each section
See `README.md` (section-by-section sources and scripts).

## Known open items (listed in §10)
- Step 4: certified lower bounds in charges 1–6, with charge ±2 the smallest harmonic margin (no ordering of finite-coupling margins is proved).
- H8 at the registered couplings.
- The physical comparison, which needs the fast-mode kinetic term.
- Uniqueness of the switch.
- The semiclassical input (S) beyond the fixed SU(2), t = 3 endpoints s = 1 and s = 1.15, or uniformly in s.
