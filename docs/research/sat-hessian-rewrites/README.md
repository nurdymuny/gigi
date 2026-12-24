# SAT geometry: fixed endpoints, support and escape paths

The question is whether every path between specified satisfying assignments must cross a positive curvature barrier. The local Hessian index, the maximum curvature along a path, and the integrated path cost are different measurements. None is a lower bound on unrestricted computation.

| Material | Main result | Reproduction |
|---|---|---|
| [Fixed endpoints](fixed-endpoints/barriers.pdf) · [TeX](fixed-endpoints/barriers.tex) | The six-clause triple has exact integrated minimum 4/5 and peak minimum 1/6. A discrete walk bounds continuous paths. A random-formula theorem applies to sufficiently large fixed width, not to width three. | [Checks](fixed-endpoints/check.py) · [Receipt](fixed-endpoints/checks.json) |
| [Random 3-SAT](random-3sat/three.pdf) · [TeX](random-3sat/three.tex) | A projected violation margin would force the desired barrier. A two-support construction is excluded with high probability at densities 4 through 4.27. The positive result at density 4.2 remains open. | [Rational bounds](random-3sat/certificate.py) · [Receipt](random-3sat/certificate.json) |
| [Joint support](joint-support/RESULTS.md) · [Registration](joint-support/REGISTRATION.md) | The joint prediction failed. Two isolated solutions can be connected with one violation at a time. The construction extends to arbitrarily many variables. | [Run](joint-support/run.py) · [Verifier](joint-support/verify.py) · [Evidence](joint-support/evidence.json) |
| [Escape or margin](escape-or-margin-2026-12-24.md) · [Review](escape-or-margin-review-2026-12-24.md) | The continuous peak equals the discrete energy barrier within a factor of 16. With an empty whitening core, supports alone can never block (Lemma W). In random formulas, rigid blocks and nonempty cores are macroscopic (Lemma R). A witness-system theorem certifies a linear barrier for a padded block family at density 4.2. Calibrated walks at density 4.2 find neither a barrier nor an escape. The separation lemma remains open, with a five-track program. | [Receipts](../../../research/sat-escape-or-margin-20261224/README.md) |
| [Peak and width](peak-and-width.md) | A positive peak implies linear integrated cost at fixed density with high probability. The same discrete obstruction supplies an intrinsic separating band. | Direct inequalities and degree moments; no new panel. |
| [Component size at 4.2](component-size.md) | Every solution-containing component has more than $2^{0.018n}$ solutions with high probability. Corrected §3: a positive probability of eliminating a component with a fixed number of fresh clauses suffices, but a missing-pattern fraction alone does not. | [Rational checks](component_bounds.py) |
| [Continuous parity barrier](parity-barrier.md) | Direct assembly gives a positive peak on cubic expanders even when the repeated-pair estimate is zero. This is a structured example, not the random model. | Exact inequalities |
| [Missing-pattern review](missing-pattern-review-2026-12-24.md) | Both new notes check out, with every numerical inequality rebuilt by interval arithmetic. The missing-pattern identity is corrected: q is the probability that a fresh clause rejects no member. What rejects every member is kappa_r, and a single clause sees only frozen coordinates. A 3-XOR construction gives two unfrozen, pattern-complete components separated by a linear barrier. The missing lemma is a robust frozen component. | [Receipts](../../../research/sat-missing-pattern-review-20261224/README.md) |
| [Matched rewrites](RESULTS.md) · [Registration](REGISTRATION.md) · [Amendment](AMENDMENT.md) | The negative index did not predict within-family solver work under the registered rule. The original run hit its cap. Only the ternary control was amended. | [First attempt](first_attempt.py) · [Amended run](study.py) · [Verifier](verify.py) · [Scores](completed/scores.json) |

The mathematical notes use the normalized squared violation energy in the [January manuscript](https://github.com/nurdymuny/davis-wilson-map/blob/07528ea9648743966c7f245507d1d45536b47e4c/docs/proofs/p_neq_np_geometric_separation.tex), with unordered pairs and absolute values taken after assembly. They distinguish fixed endpoints from attraction regions. The [Floor Theorem](https://doi.org/10.5281/zenodo.25068716) motivates checking all admissible directions, not equating the two operators. The independent question is whether a robust separator exists for typical random 3-SAT. A positive barrier would not imply P versus NP.

From this directory, check the archived results with Python 3.12:

```sh
python -B verify.py
python -B joint-support/verify.py joint-support/evidence.json
python -B fixed-endpoints/check.py
python -B random-3sat/certificate.py
```

The scripts and logs of the escape-or-margin note are in [`research/sat-escape-or-margin-20261224/`](../../../research/sat-escape-or-margin-20261224/README.md), with their own commands. The first two commands check the saved evidence. Compare the last two outputs with their JSON receipts. The mathematical checks use SymPy 1.14.0 and NetworkX 3.6.1 or the Python standard library. The matched study uses NumPy 2.4.0 and Z3 5.3.1. The registered joint-support generator uses only the standard library. The two PDFs are built from the accompanying TeX sources with two passes of pdflatex. The [original panel](evidence/panel.json) and the [completed panel](completed/panel.json) are identical, retained separately to mark the stopped attempt and the amended replay.
