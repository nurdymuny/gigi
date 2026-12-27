# The Lowest Note

Working revision, 26 December 2026. [Manuscript, 157 pages](the-lowest-note.pdf)
and [LaTeX source](source/statement.tex). The [25 December revision](../2026-12-25/)
and the [version 10 deposit inputs](../) remain separate.

## The static comparison

How far can the first 36 coefficients decide the sign of the difference
between the two normalized static curvatures? In the proper-time prescription
of Appendix B, the difference is negative for
`1 < t <= (179/71)^2` and for `t >= 5 x 10^303`. The sign on the intervening
interval is open. This is a static result, not a proof of the continuum
Yang-Mills mass gap.

| Pages | Result and scope |
| --- | --- |
| 135-140 | B.45-B.47 distinguish the ordinary slope test from the weaker partial-sum test for the sign alone. |
| 141-142 | B.48 keeps the direction weights and counts the permitted transitions in the circle estimate. |
| 143-144 | B.49 proves the comparison in (B.81) through order 49 for C = 36 and through 50 for C = 48. The example at 51 concerns the limits of the aggregate estimate, not a measured tower value. |
| 145-146 | B.50 charges an excursion and its return. Either numerical bound (B.91) or (B.92) would suffice. Neither has been established for the tower. |

The [binomial transfer argument](source/sections/appendix-b-binomial-transfer.tex)
uses the same [36 coefficient intervals](checks/partial_sums.txt) as B.16.
The [checks](checks/) include the arithmetic for the earlier estimates.
From this directory, run `python -B checks/binomial_transfer.py` with Python 3.
It checks the finite inequalities and reconstructs the transforms by formal
power-series multiplication. It does not evaluate new spectral data or
verify the analytic estimates.

## Evidence and provenance

The [local evidence](evidence/) contains the original two scripts and 36
records from [the 17-stretch archive at f76ea087](https://github.com/nurdymuny/gigi/tree/f76ea087916f7c169ec4099d1a57700442e50128/research/berger-tower-20261225).
Their paths relative to `evidence/` reproduce the repository layout at
that revision. [The later large-stretch calculations](https://github.com/nurdymuny/gigi/blob/c62de7328ca029c5dee6bb5bc3526a33adb09d30/docs/research/the-tower-at-large-stretch-2026-12-26.md)
extend the numerical comparison to 500. Those extrapolations are not
inputs to the binomial transfer proof. See also the
[historical evidence index](source/sections/s11-availability.tex).

## Verification

The supplied PDF has SHA-256
`34026aea1272af345111fade18abcadf7159b6061529a805d266eaf21eaa0b07`.
Verify the inventory from this directory with `sha256sum -c SHA256SUMS`
or `shasum -a 256 -c SHA256SUMS` on macOS.

To rebuild, use a clean copy of `source/` with pdfLaTeX and New PX fonts.
Run `pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error statement.tex`
three times in that directory. Engine versions and timestamps can change
the PDF byte hash.
