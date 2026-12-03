# The Six Shapes of the Small Room: code, proofs and receipts

This archive holds everything behind the paper's checkable claims. Most results are proved in the text. The material
here supports them in four ways: exact symbolic checks, numerical cross-checks, machine-checked algebra (Lean), and
outward-rounded arithmetic used in the certified ceiling (T8), prefactor enclosure, finite neutral bounds, and the
two companion notes. The checks verify stated constants, not all the analytic steps in the paper.

Paths are relative to the archive root, which mirrors the repository (github.com/nurdymuny/gigi).
The deposit manifest and metadata pin the v2 source revision; tag six-shapes-v1 refers to the earlier deposit.

## Requirements
- Python 3.11 with the packages in `requirements.txt` (python-flint provides the Arb ball arithmetic).
- For the Lean declarations only: Lean 4 with `lake` (see `formal/h7-cubic-quartic/lean-toolchain`).

## Result → support → receipt

| Result | Support | Receipt |
|---|---|---|
| T1 superpotential, factorization, strict vacuum floor | `scripts/check_h8_vacuum_floor.py`; proof note `docs/research/h8-vacuum-floor-proof-2026-11-27.md` | `research/h8-vacuum-floor-20261127/` |
| Discreteness for every compact simple group (cubic–quartic) | `scripts/check_h7_cubic_quartic.py`, `scripts/check_h7_lean.py`; Lean `formal/h7-cubic-quartic/` | `research/h7-cubic-quartic-20261127/`, `research/h7-lean-20261127/` |
| T2 vacua for every group (Whitehead) | proof `docs/research/borrowed-routes-20261128/H7-closure.md` and its referee report | — |
| T3 the six shapes at the winding-one vacuum | proof in the paper (§5); the H8 note `docs/research/closed-set-20261127/H8-s1-carrier.md` | — |
| T4 the path between the vacua | `scripts/check_h8_interwell.py`, `scripts/check_h8_group_transport.py`; proof notes `h8-interwell-*`, `h8-group-transport-*` | `research/h8-interwell-20261127/`, `research/h8-group-transport-20261127/` |
| T5 the origin splitting | `scripts/check_h8_origin_splitting.py`; independent Fock-basis check `scripts/check_h8_origin_fock.py` | `research/h8-origin-splitting-20261127/`, `research/independent-checks-20261127/` |
| T5 parity and exact fourth-order coefficient | scripts/check_h8_origin_quartic.py; direct monomial residual and two rejecting controls | research/six-shapes-v2-audit-20261203/quartic.json |
| T6 the switch; (M) at the control | `scripts/check_six_shapes_minimum.py` (exact algebra of the proof of (M), plus direct sampling) | `research/six-shapes-minimum-20261128/` |
| T6 published isolation and slope constants | scripts/check_six_shapes_switch_unique.py, scripts/test_six_shapes_switch_unique.py | research/six-shapes-v2-audit-20261203/switch.json; earlier receipt retained separately |
| Tuned neutral gap prefactor (Appendix F) | `scripts/certify_six_shapes_prefactor.py` (outward enclosure); `scripts/check_six_shapes_prefactor.py` (floating-point cross-check) | paper's convergence and enclosure tables |
| Unique neutral gap minimum, half-weight gap and source width at a named coupling (Appendix F) | `docs/research/six-shapes-finite-cut-action-2026-11-28.md`, `docs/research/six-shapes-finite-local-flux-2026-11-28.md`; `scripts/certify_six_shapes_finite_cut_action.py`, `scripts/certify_six_shapes_finite_local_flux.py` | outward arithmetic and deliberate bad controls printed by the checks; no spectral simulation |
| T7 the charge barrier | `scripts/check_h8_charge_tail.py`; proof note `h8-charge-tail-*` | `research/h8-charge-tail-20261127/` |
| T8 the certified ceiling | `scripts/h8_step3_certify.py` (Arb ball arithmetic); lemma `docs/research/borrowed-routes-20261128/H8-step3-closure.md`; audit `H8-step3-certified-audit.md` | `research/h8-step3-certified-20261128/receipt.json` |
| H8 at the five registered couplings | scripts/check_h8_geometric_charge_floor.py --h8; no new eigensolve | research/h8-registered-closure-20261129/receipt.json and the six charge receipts |
| Figures and the Appendix E data tables | `docs/papers/six-shapes/make_figures.py` (closed forms and the T8 receipt; writes the figures and `sections/appE-figure-values.tex`) | the figures; Appendix E |

## Rerunning
Quick checks (seconds to a minute):
```
python scripts/check_six_shapes_minimum.py /tmp/m.json
python scripts/check_six_shapes_instanton.py /tmp/instanton.json
python scripts/check_six_shapes_minimum_window.py /tmp/window.json
python scripts/test_six_shapes_switch_unique.py
python scripts/check_six_shapes_switch_unique.py /tmp/switch.json
python scripts/check_h8_origin_fock.py /tmp/fock.json
python scripts/check_h8_origin_quartic.py /tmp/quartic.json
python scripts/check_h8_geometric_charge_floor.py --h8 --output /tmp/h8.json
python scripts/check_six_shapes_prefactor.py
python scripts/certify_six_shapes_prefactor.py
python scripts/certify_six_shapes_finite_cut_action.py
python scripts/certify_six_shapes_finite_local_flux.py
python docs/papers/six-shapes/make_figures.py
```
Some of the older `check_h7_*` and `check_h8_*` scripts use Git to stamp their receipts. For those, use the
pinned checkout rather than the extracted archive. Their Lean stages need `lake` on the PATH. The quick
commands above, including the registered H8 comparison, run in the archive without Git history.

The certified ceiling takes about 35 minutes:
```
python scripts/h8_step3_certify.py /tmp/cert.json
```
It must reproduce the verdict and the certified upper ends in `research/h8-step3-certified-20261128/receipt.json`. At
g² = 0.07 refinement stops at a 600 s cap, so the box count can vary with machine load. The verdict and μ* do not.
The recorded script hash is the SHA-256 of the tracked LF bytes. A checkout that converts line endings (CRLF) gives a
different hash, so use a no-conversion checkout for a byte-identical replay.

## What the numerical parts are and are not
The proof of T8 is the ball-arithmetic enclosure together with the strict pencil inequalities. Floating-point
quadrature and the independent implementation described in the audit are cross-checks of the code, not part of the
proof.

## License
See `LICENSE`.
