# Lowest Note: direct centre force

**Registration, 3 December 2026.** Keep the same sourced field \(M_0\) at
\(t=3,s=1.15\) and the corrected \(\gamma=8g^2\). Compute both neutral
directional derivatives at that field, with no new displaced-field spectra
and no finite-difference stencil. Compare \(j\le180,200\) in the same centre
calculation. Preserve the preceding equilibrium receipt.

Use the neutral Euclidean basis consisting of the previously recovered,
exactly neutral breathing direction \(u_C\) and its counterclockwise
orthogonal direction \(u_\perp=(-u_{C,2},u_{C,1})\). For each sector resolve
the conserved simultaneous axial charge before building the slice. The form
and colour weights are \(-1,0,1\); the right weights are the spin-\(j/2\)
ones. At most nine form-colour-right products have a fixed charge, and at
most three scalar parameters do. Cross-check the small blocks against the
unchanged dense builder in sectors \(1\) through \(8\), and eigenvalue by
eigenvalue against the saved centre at all sectors \(0\) through \(200\).
Refuse entries between different charges or a nonpositive fast eigenvalue.
Check the transported-frame derivative against the earlier \(j\le12\)
breathing oracle. Group numerical equal eigenvalues before evaluating
spectral quantities; retain the sum of their derivatives.

For \(F(\epsilon)\), differentiate
\(\tfrac12\sqrt{\mu}\,\exp(-\epsilon\mu)\), including the term from the
derivative of the heat factor. Fit \(A+B\log\epsilon\) plus powers
\(k=1,\dots,d\) in \(\epsilon\) and \(\epsilon^k\log\epsilon\).
Use the two archived windows \([0.003,0.02]\) and \([0.004,0.03]\), orders
\(d=3,4\), and 72 geometric nodes per window. The finite part is
\(A-\gamma_E B\): a double pole in \(\Gamma(z)Z(z-1/2)\) contributes a
constant shifted from the zeta finite part by \(+\gamma_E B\). Logarithms
are unscaled even when the power columns are scaled. Also differentiate the
original archived heat-integral zeta prescription, including the slow
subtraction. That is a cross-check of the short-window fit, not an alternate
way to pass a failed gate.

**Force gate.** At \(j=200\), the breathing estimate from every registered fit
must be inside the existing two-window spread \([-0.994136,-0.965857]\).
**Log gate.** In each direction, the fitted \(B\) must match the hypothesized
\((b_0/16\pi^2)\mathrm{Vol}\,\partial_u(\|B_{\rm mag}\|^2/2)\) at the
centre to \(2\times10^{-3}\) relative (absolute floor \(10^{-6}\)).
This tests a proposed log identity for the chosen off-shell compression;
it is not imposed on the fit. If either gate fails, retain the estimated
values as diagnostic, report which gate failed, and hold the displaced
equilibrium and low-block rerun. Do not change the weights or fit windows
after seeing the outputs to make the gate pass. If they pass, propagate
the window range through \(-\gamma K^{-1}F\) and use the derivative of
both the pair and the slow squared frequency in both directions. Only
then evaluate the low block at the displaced backgrounds.
