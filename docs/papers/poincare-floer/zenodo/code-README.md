# The Floer Grading of the Poincare Sphere: code and data

Unzip anywhere and work from the archive root. Paths match the GIGI repository.

    python -m pip install -r requirements.txt

Each registered computation lives in `research/poincare-floer-20261210/`
and rewrites its own JSON receipt in place, so unzip a second copy if you
want to compare a rerun with the recorded receipt. Times are the elapsed
seconds stored in the recorded receipts; blank means not recorded.

| Paper claim | Script | Receipt | Time |
| --- | --- | --- | --- |
| SF(theta -> alpha) = 1, exact charge blocks to sector 60 | `f2cert.py` | `f2cert.json` | 20 s |
| rho(alpha) = 73/15 | `r1_rho.py` | `r1_rho.json` | |
| SF(alpha -> beta) = -4 at three truncations | `f3_spectral_flow.py` | `f3_spectral_flow.json` | |
| rho(beta) = 97/15, twisted multiplicities | `r2b_rerun.py` | `r2b_rerun.json` | 3 min |
| Holonomy of beta around the 120 loops | `h1_holonomy.py` | `h1_holonomy.json` | 45 min |
| One unstable direction at alpha, every t | `reg0_unstable.py` | `reg0_unstable.json` | |
| Kernel and cokernel, sectors <= 36, three squashings | `reg1_regularity.py` | `reg1_regularity.json` | 65 min |
| A priori bound at t = 1 (added after review, not registered) | `reg1_apriori.py` | `reg1_apriori.json` | 20 s |
| REG-2: every sector above 36 at t = 0.4 and 3 | `reg2_apriori.py` | `reg2_apriori.json` | 16 s |
| REG-3: rigorous high-sector bound for every t | `reg3_rigorous.py` | `reg3_rigorous.json` | 12 s |
| REG-4, REG-4b: sector-0 convexity argument (both FAIL, kept) | `reg4_sector0.py`, `reg4b_sector0_planar.py` | `reg4-run1-fail.json`, `reg4b_sector0_planar.json` | 2 s |
| REG-5: round sector 0 in closed form | `reg5_round_sector0.py` | `reg5_round_sector0.json` | 1 s |
| B7: beta in closed form (in `research/poincare-beta-closed-form-20261212/`) | `b7_closed_form.py` | `b7_closed_form.json` | 73 s |

Registrations and results, including every failed check, are in
`docs/research/poincare-floer-*.md` and `poincare-instanton-*.md`. The
descent that found beta, the enlarged truncation and the band are in
`research/poincare-small-volume-20261206/` (e03 series) with notes
`docs/research/poincare-e03-*.md` and `poincare-pass-to-beta-*.md`.
`research/poincare-asd-cylinder-20261211/` holds the action minimisation
with all nine coordinates free and the t = 3 transverse check. Figures are
made by `docs/papers/berger-poincare/make_enlarged_figure.py` and
`make_pass_figure.py`. See `RIGHTS.md` for licensing.

The shared public 2I model is included at
`docs/papers/berger-poincare/model-2i.json`. Four earlier Stage 0/1 inputs
in this archive use the CRLF line endings pinned by the saved time-path
receipts; the hashes refer to those exact bytes.
