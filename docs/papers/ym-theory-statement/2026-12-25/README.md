# The Lowest Note

Working revision, 25 December 2026. [Manuscript, 66 pages](the-lowest-note.pdf)
and [LaTeX source](source/statement.tex). The version 10 source is preserved
at [6b6176e3](https://github.com/nurdymuny/gigi/tree/6b6176e3b9a748a427437598acb558444c6fb6bd/docs/papers/ym-theory-statement).
This is a conjectural framework, not a proof of the continuum mass gap.

## What changes at the crossing

Two fast frequencies meet at the stretch t = 9/2. Their signed curl
eigenvalues have opposite signs. The closest free competitor changes
in the neutral sector but not in charge two. In the specified Coulomb
expansion, the two neutral pairs have zero off-diagonal coefficient at
second order. The magnetic square, transverse exchange and longitudinal
electric term must all be retained with their relative normalizations.
The calculation leaves the diagonal shifts undetermined. It does not
assert that the interacting levels cross at exactly 9/2.

| Pages | Result and scope |
| --- | --- |
| 9-11, 16-19 | Sourced minimum, fold estimate and weak-coupling switch. The estimate at a fixed source is not uniform down to the second minimum. |
| 25-26 | Distinction between shifts within the two-transverse level and the separate crossing of its neighbours. |
| 44-49 | Low-end signs, shell and tail zeros, and regularity of the static difference. Large proper time is not removal of the cutoff. |
| 50-51 | Free isolation by charge, including the multiplicity at equality. |
| 52-53 | Theorem B.8 and the two-level reduction for the neighbouring pairs. |
| 54-55 | Theorem B.9. The calculation requires both bottom branches, the complete intermediate transverse and scalar blocks j = 1, 3, the unprojected magnetic square and the stated Gauss term. |
| 56 onward | Charge-four calibration and its limits. |

## Evidence and limits

The new crossing argument is analytical. No numerical experiment is
offered as evidence of the cancellation in Theorem B.9.

- [The calibration checker](checks/calibration.py) covers selected slow
  projection and insertion identities in Section 5 and Appendix C. It is
  not a test of the tower, the switch or Theorem B.9.
- [Existing block log](https://github.com/nurdymuny/gigi/blob/b890c63093fe850b7bdf836be966c201b443f621/research/square-root-keeps-20261225/lowest_note_berger_blocks_isolation.log)
  and [its source](https://github.com/nurdymuny/gigi/blob/b890c63093fe850b7bdf836be966c201b443f621/scripts/lowest_note_berger_blocks_isolation.py):
  checks on the free curl list, polarization and isolation formula.
  The log's label "two fast = three quanta" compares energy values.
  It does not supply a third singlet. Three transverse bosons would need
  three distinct spatial labels for an alternating colour contraction;
  there are only two. See page 50.
- [Earlier algebra and oscillator receipts](https://github.com/nurdymuny/gigi/tree/b890c63093fe850b7bdf836be966c201b443f621/research/square-root-keeps-20261225)
  retain their original note numbering. Formal slow-sector identities
  do not establish normalizability of the exponential of a cubic.
- [Control certificates](https://github.com/nurdymuny/gigi/tree/f3d52ea542572dabdfd2a44504d155649ce20394/research/sc-r2-20261215)
  and [source and data index](source/sections/s11-availability.tex):
  each historical calculation is tied to its own revision. These are not
  recomputations for the present manuscript.

## Verification

The PDF has SHA-256
`16fa8d1f75523bbb13af2a85f01a67cd7d3dee858cf4386022a84b3d71a413b0`.
The inventory covers the PDF, source, figure, checker and this guide.
From this directory run `sha256sum -c SHA256SUMS` or, on macOS,
`shasum -a 256 -c SHA256SUMS`.

To rebuild, use a clean copy of `source/` with pdfLaTeX and New PX fonts.
Run `pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error statement.tex`
three times there. The supplied PDF is the comparison copy; timestamps
and engine versions can change a rebuilt PDF's byte hash. The independent
clean-directory build produced 66 pages with matching layout-preserving
text extraction. This checks the document, not the proofs.
