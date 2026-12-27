# The Lowest Note

Working revision, 27 December 2026. [Manuscript, 407 pages](the-lowest-note.pdf)
and [LaTeX source](source/statement.tex). The [prior revision](../2026-12-26/)
and the [version 10 deposit inputs](../) remain separate.

[What the finer fields cost](../../../research/what-the-finer-fields-cost-2026-12-27.md)
gives the argument by page and the limits of the result. Appendix B continues
the static sign problem through B.90. Appendix D treats the physical
refinement at Berger stretch 3. D.49 establishes summability of the
matched second-order cost, not the full fixed-coupling estimate.

## Evidence

The [checks](checks/) include finite arithmetic and the coefficient
enclosures. The [evidence](evidence/) preserves the
[17-stretch archive](https://github.com/nurdymuny/gigi/tree/f76ea087916f7c169ec4099d1a57700442e50128/research/berger-tower-20261225)
with its scripts. Later [large-stretch](../../../research/the-tower-at-large-stretch-2026-12-26.md)
and [complex-ray](../../../research/the-tower-on-the-complex-ray-2026-12-26.md)
records are linked separately. See also the
[historical evidence index](source/sections/s11-availability.tex).
The proof in [D.44-D.49](source/sections/appendix-d-common.tex)
does not use numerical extrapolations.

## Verification

The PDF has SHA-256
`d739fbc417e5c3915ac20add43f0a27a9c8a2f5d3185d9931d94a6833fe6f8f6`.
Verify the inventory from this directory with `sha256sum -c SHA256SUMS`
or `shasum -a 256 -c SHA256SUMS` on macOS.

To rebuild, use a clean copy of `source/` with pdfLaTeX and New PX fonts.
Run `pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error statement.tex`
three times in that directory. Engine versions and timestamps can change
the PDF byte hash.
