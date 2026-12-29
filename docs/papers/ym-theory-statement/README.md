# The Lowest Note

The [28 December 2026 working revision](2026-12-28/) contains the
[409-page manuscript](2026-12-28/the-lowest-note.pdf). It adds D.34 at the end of
Appendix D: which cell widths the signed comparison D.11 has to control, a
registered computation recorded in
[Which widths the signed comparison needs](../../research/which-widths-the-signed-comparison-needs-2026-12-28.md).
No earlier number or page changes.

The [27 December 2026 working revision](2026-12-27/) contains the
[407-page manuscript](2026-12-27/the-lowest-note.pdf) through D.49.
[What the finer fields cost](../../research/what-the-finer-fields-cost-2026-12-27.md)
separates the static sign question from the second-order refinement
bound and the remaining fixed-coupling problem.

The [26 December 2026 working revision](2026-12-26/) contains the
[157-page manuscript](2026-12-26/the-lowest-note.pdf), source, arithmetic
checks and archived evidence. Appendix B proves the weaker partial-sum
comparison through order 50. The global static sign remains open.

The [25 December 2026 working revision](2026-12-25/) contains the
[66-page manuscript](2026-12-25/the-lowest-note.pdf), its LaTeX source,
the calibration check and a guide to the evidence. It is separate from the
version 10 deposit and does not replace its build inputs.

## Version 10

Version 10 of *The Lowest Note: A Geometric Theory of the Yang–Mills Mass Gap*, a new version of
[Zenodo DOI 10.5281/zenodo.25069376](https://doi.org/10.5281/zenodo.25069376) (version 9). It starts from the exact v9
LaTeX archive, SHA-256 d2f755ec112b6d9f24d010bd6f66d1c787f63a5162b3241466f117fec51c622a, as listed in the v9 deposit
manifest. The deposited version 9 is unchanged.

The update is limited to H1 and its consequences at the sourced controls.
See the [corrected results note](../../research/helike-sc-R2-results-2026-12-15.md)
and the [four scored certificates](../../../research/sc-r2-20261215/score_sc.txt).
The same two couplings are ordered by three certificates; the (0.004, 6)
certificate remains unresolved on its own. The switch still depends on H8.

**Release changes for version 10:**
- The title block returns to version 9's style, with the new date.
- Two availability links that pointed at a branch are pinned to the commits that last changed those notes.

**Files:**
- `the-lowest-note-draft.pdf` is the 15 December review build of the H1 draft.
- The deposit's PDF, LaTeX archive and code-and-data archive are built and checked by `zenodo/build_zenodo.py`.

To compile by hand, run pdflatex on statement.tex twice in this directory. It needs the newpx fonts and TeX Gyre Heros.
