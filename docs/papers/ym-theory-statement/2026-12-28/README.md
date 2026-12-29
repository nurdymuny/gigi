# The Lowest Note

Working revision, 28 December 2026. [Manuscript, 409 pages](the-lowest-note.pdf)
and [LaTeX source](source/statement.tex). The [prior revision](../2026-12-27/)
and the [version 10 deposit inputs](../) remain separate.

## What changed from 27 December

- **A new subsection at the end of Appendix D.**
  - D.34, *Which widths the signed comparison needs*, in
    [`source/sections/appendix-d-widths.tex`](source/sections/appendix-d-widths.tex).
  - It records a registered computation in the cell family of
    Theorems D.14 to D.16. The most a cell of frequency omega can add to the
    D.11 drops, at any width, is 2^(90 - 40 omega Delta_min) allowances, with
    Delta_min = 1.55298.
  - So only labels below 1.4488v need a width bound. At t = 3 those are the
    slow pair and the three lowest fast labels; every other width is free.
  - Hypothesis (W), a bound L on those widths, gives the coupling range
    g < 0.469/L. Theorem D.16 is the case L = infinity.
  - It is a computation, not a proof, and it does not reach the dressing of
    the coupled problem.
- **One sentence after Theorem D.16** pointing to D.34, and the date on the
  title line and in the running header.
- **No theorem, statement or equation number changes.** D.34 sits after the
  last subsection of Appendix D. Its one new equation is (D.140), after the
  last existing one, and it adds no numbered theorem or Statement. Every
  page before D.34 keeps its number. D.34 occupies pages 405 and 406, so the
  references move from page 405 to 407 and the manuscript grows from 407 to
  409 pages.

The research note is
[Which widths the signed comparison needs](../../../research/which-widths-the-signed-comparison-needs-2026-12-28.md),
with its [registration](../../../research/which-widths-the-signed-comparison-needs-registration-2026-12-28.md),
recorded before the runs.

[What the finer fields cost](../../../research/what-the-finer-fields-cost-2026-12-27.md)
still gives the argument of the 27 December revision by page. Appendix B
continues the static sign problem through B.90. Appendix D treats the
physical refinement at Berger stretch 3. D.49 establishes summability of the
matched second-order cost, not the full fixed-coupling estimate.

## Evidence

- **[Checks](checks/).** Unchanged from 27 December: finite arithmetic and
  the coefficient enclosures.
- **[Evidence](evidence/).** It preserves the
  [17-stretch archive](https://github.com/nurdymuny/gigi/tree/f76ea087916f7c169ec4099d1a57700442e50128/research/berger-tower-20261225)
  with its scripts. It now also holds the width computation:
  - `evidence/scripts/lowest_note_d11_widths.py`, with the two modules it
    imports, `lowest_note_d11_shells.py` and `lowest_note_d11_lattice.py`;
  - `evidence/research/d11-widths-20261228/`: the registration hash, one log
    per stage, the exploratory joint-range log, and a README with SHA-256
    hashes.
- **Reproduction.** From `evidence/scripts`, run
  `python3 -I -B lowest_note_d11_widths.py STAGE` for each STAGE in
  `inputs`, `p1`, `p3`, `p5` and `p6`. The `p6` stage runs `p4` first.
- **Later records.** The
  [large-stretch](../../../research/the-tower-at-large-stretch-2026-12-26.md)
  and [complex-ray](../../../research/the-tower-on-the-complex-ray-2026-12-26.md)
  records are linked separately. See also the
  [historical evidence index](source/sections/s11-availability.tex).
- **D.44 to D.49.** The [proof there](source/sections/appendix-d-common.tex)
  does not use numerical extrapolations. D.34 is floating-point computation
  throughout.

## Verification

The PDF has SHA-256
`af25c794b7654d700df86a70995c3c257e2dfb3cb7da2a9bdabdadfd368e88bf`.
I built it on macOS with pdfTeX 3.141592653-2.6-1.40.29 (TeX Live 2026). The
same toolchain rebuilds the 27 December source to its 407 pages.

Verify the inventory from this directory with `sha256sum -c SHA256SUMS`,
or `shasum -a 256 -c SHA256SUMS` on macOS.

To rebuild, use a clean copy of `source/` with pdfLaTeX and New PX fonts.
Run `pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error statement.tex`
three times in that directory. Engine versions and timestamps can change
the PDF byte hash.
