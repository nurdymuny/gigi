# Does the zero belong to the radiation or the window?

28 December 2026 | Prospective computational registration | GIGI

**Status at deposit: NOT RUN.** This is a test of the analysis in
[What the Radiation Norm Does Not Control](../papers/celestial-memory/memory-note.pdf)
([source](../papers/celestial-memory/memory-note.tex), equations 5 and 7-13).
The accompanying paper describes the pre-experiment state. Its PDF SHA-256 is
`55dd3d70d5103d7214aad33018f15ece8a79af718e93a7cf66576065b7911f62`.

I will push this registration and the note before starting the comparison.
An earlier exploratory reader already compared the two model profiles,
including the T = 100 radiation angle and a raw window at U = 10. Those are
replay controls, not blind predictions. The moving zeros, native joint
tracking, finite-window test and removal controls below form the new study.
No measured strain, detector calibration or nonlinear source solution is used.

## A. Move the test and hold the radiation fixed

Let I(U) be the integral of a shear channel over [-U,U]. The compensated
reading is W = (r I(U) - I(rU))/(r-1). Its even weight w is 1 for |u| < U,
-1/(r-1) for U < |u| < rU and zero outside. In the norm of the note the
representing vector is the Fourier transform of w divided by pi times
positive frequency. Its Mellin kernel at 1+i nu is

$$
G(\nu)=\frac{2r U^{1-i\nu}}{\pi(r-1)}
 (1-r^{-i\nu})\Gamma(-1+i\nu)\sin(\pi(-1+i\nu)/2).
$$

I predict every positive zero in the search band is at
$\nu_n=2\pi n/\log r$, n = 1,2,... . Changing U alone cannot move it.
The removable value at zero is $2rU\log r/[\pi(r-1)]$, not zero.

1. Freeze r = 1.5, 2, 3, 4 and U = 1, 10, 100. Scan positive nu from 0.5
   through 50 at spacing 0.05. Record every detected zero in each cell.
   Negative frequencies follow by conjugacy.
2. Find zeros without supplying predicted locations, gamma functions or
   the factor 1 minus a phase to the search. Numerically integrate
   $Z=\int_0^{rU}w(t)t^{-i\nu}dt/U$ and its nu derivative on log time,
   splitting at the weight change. The cosine Mellin integral gives
   $G/U=(2/\pi)\Gamma(i\nu)\cosh(\pi\nu/2)Z$ at nonzero nu
   (first in the common strip and then by continuation). The prefactor
   has no zeros there. At zero use the log moment of the zero-mean weight.
3. Composite Gauss-Legendre in log(t/U) from -40 with panels at most
   1/4 wide, orders 12 and 20. Bracket negative-to-positive sign changes
   of the derivative of |Z| squared, refine by a bracketed root solver and
   keep minima with |Z| <= 1e-9. Freeze the candidates before scoring by
   sorted index. Archive rejected minima too. No fit or seed from the answer.
4. Require exact counts in every cell on both grids, absolute location
   errors, between-order shifts, and spreads over U each <= 1e-8. Require
   nonzero |Z| > 1e-5 at offsets plus and minus 0.1 around every retained
   zero, and normalized zero-frequency value within 1e-9 of prediction.
   Removing the outer subtraction (one central box) must leave |Z| > 0.01
   at every retained zero. A single missing, spurious or failed crossing
   fails this endpoint. The search is numerical, not root isolation.

## B. Track the radiation and the signed response together

Use the note's normalized electric and magnetic quadrupoles and
$c_T=T/[\pi(u^2+T^2)]$. Compare the reference plane with columns
$(e c_1,b c_1)$ against $(e c_1,b(c_1-c_T))$ for T = 10, 100, 1000.
The positive frequency profiles are exp(-T omega). The unit-area magnetic
test has sign m = minus the normalized soft pairing in (5). Use that fixed
sign, not the norm of the response. All times are in narrow-pulse units.

1. Use the principal-series FFT on 4096 equally spaced log frequencies
   [-32,6) and repeat on 8192 points [-36,7). Keep complex phases.
   Compare the two principal sines by projection residual and SVD, as in
   [the Helike probe](../../e2e/probes/track_mode_helike.py). Cross-check
   against the continuum Gram entries 1/(s+t)^2 and the Gamma transform
   of the pulse. The largest radiation sine must decrease with T.
2. Also use the native GIGI TRACK_MODE verb locally, with the probe's
   insertion convention and an isometric real chart of the joint span
   (common electric, magnetic reference, orthogonal magnetic residual,
   one scalar memory slot). For each plane use 2I minus its projector,
   mass I, gap 1e-6, reference rank 0 count 2, MAX_SIN 0.9999. Read the
   rank-zero candidate. This operator encodes the known plane for tracking;
   it is not a gravitational Hessian. Compare radiation alone, the graph
   with all-time response, and the graphs with each finite W. Use unit
   conversion factor lambda = 1. Require native target match at rank zero.
   If native execution is unavailable report it as incomplete, not passed.
3. For all four r and each U = 1, 10, 100, 1000, 10000 integrate W
   numerically using the piecewise linear primitive against minus the
   news. Compare with direct shear areas from the arctangent formula.
   Independently integrate all-time signed moments. Check an oriented
   latitude at theta = pi/3 against the smooth charge limit (5)-(6),
   reverse the loop, and test the equator and electric channel for zero.
   Rotate the plane frame by 0.37 radians; R X* must stay invariant.
4. Require absolute errors <= 1e-8 for all normalized readings, angles
   (sines), transform checks and cross-method comparisons. The raw magnetic
   areas must be 1 and 0, the all-time response operator difference 2.
   Predict largest lifted sine approaching 2/sqrt(5) at large T; compare
   each finite T to its own Gram prediction, not to the limit. Control:
   removing the memory slot must recover the raw angle. At T = 1000
   require raw sine < 0.002 and all-time lifted sine > 0.89.
   For T = 100 and U = 1 the broad component must contribute less in
   magnitude to W than to the raw central box for all r. A finite reading
   is not an all-time certificate. Report the finite curves regardless of sign.

## Reporting

Score A and B separately and retain every tested cell, failures included.
These are absolute numerical tolerances on a synthetic family, not statistical
intervals or certified bounds. No claim of new modes, detection or equivalence
of the two field theories follows. No tuning against observed results. Report
implementation failures and any correction before interpreting a rerun.
Use a local isolated store, Python, NumPy and SciPy; retain source, engine
digest, environment and tables in research/celestial-memory-20261228 with a
separate dated results note. No cloud execution.
