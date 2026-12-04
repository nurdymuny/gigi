# Lowest Note: the centre derivative is stable; the finite subtraction is not yet matched

**3 December 2026.** The [registered centre-force check](lowest-note-centre-force-spec-2026-12-03.md)
ends in **HOLD EQUILIBRIUM**. Both directional derivatives were acquired at
the same sourced centre, with no displaced-field spectra. See the
[receipt](../../research/lowest-note-centre-force-20261203/receipt.json) and
the saved 72-point force traces in it.

## What the axial split verifies

Keeping only a fixed simultaneous axial charge leaves at most nine
form-colour-right states and three scalar gauge columns per block. The
calculation checks all sectors \(0\) through \(200\) against the saved centre
at maximum scaled eigenvalue error \(1.89\times10^{-13}\). For \(1\le j\le8\)
the independently assembled axial and dense cluster derivative sums agree
to \(5.69\times10^{-14}\) absolute; the \(j\le12\) breathing force is
\(-456.904567230571\), reproducing the earlier parallel-frame oracle.
The large unregulated value is only a derivative check. In a degenerate
cluster the heat weight multiplies the trace of the derivative, not a
chosen eigenvector's derivative. See [Lewis](https://people.orie.cornell.edu/aslewis/publications/96-derivatives.pdf).

## Why the displaced equilibrium was not run

At \(j_{\max}=200\), fourth-order direct heat fits and derivatives of the
original archived heat-integral recipe give:

| Window | Direct breathing | Direct perpendicular | Archived recipe, breathing | Archived recipe, perpendicular |
|---|---:|---:|---:|---:|
| \([0.003,0.02]\) | −1.017402 | −3.131113 | −0.994423 | −3.250573 |
| \([0.004,0.03]\) | −1.016495 | −3.122710 | −0.966111 | −3.275677 |

The original breathing targets were \(-0.994136,-0.965858\). Differentiating
the archived recipe, including its slow-mode subtraction, reproduces each
to \(2.9\times10^{-4}\) without stencils. The direct heat fits do not meet
the registered breathing gate. Changing cutoff from 180 to 200 shifts the
displayed fourth-order estimates by at most \(5.5\times10^{-5}\); this does
not explain the discrepancy between the two finite extractions.

The predicted coefficients of \(\log\epsilon\) are \(-2.811147\) and
\(-2.589886\); the old heat-integral log parameter is twice this coefficient.
The direct fourth-order coefficients pass in both windows. The third-order
orthogonal fit in the wider window gives \(-2.598555\), missing by
\(0.335\%\), outside the registered \(0.2\%\) gate. No fit was retuned.

The Mellin shift \(A-\gamma_E B\) is not the discrepancy: it converts
these coefficients for an exact expansion. The short-window fits and
the archived integral are two numerical extractions of the finite part,
not evidence for two distinct renormalization schemes. See
[NIST DLMF 2.5](https://dlmf.nist.gov/2.5) for the logarithm from a Mellin pole.
The results localize the issue to the finite extraction, rather than
the finite-difference step, sector cutoff, or degeneracy convention.
The orthogonal numbers are useful diagnostics but not an accepted force
to use in \(M_*\).

## What is ready once the force is matched

| Derivative at the centre | Breathing | Orthogonal |
|---|---:|---:|
| Squared \(j=4\) pair frequency | +10.690442 | +1.401558 |
| Bare squared breathing frequency | −7.067432 | −0.320230 |
| Squared detuning | +17.757873 | +1.721788 |

The next bounded test can reuse these saved centre traces: identify the
source of the finite-part offset by comparing the small-heat extrapolation
with the archived analytic subtraction plus its finite-heat remainder.
Freeze the finite extraction and log tolerances before using either force
to move the background. No new displaced-field spectrum is needed to
address this blocker, and no shifted low block was run.
