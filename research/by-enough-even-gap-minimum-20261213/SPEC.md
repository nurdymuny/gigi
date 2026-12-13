# A global bracket for the even-pair minimum, e = 0.005

Frozen 13 December 2026 on the local research branch before test or
implementation files. No scoring was run while choosing this protocol.
Prior certificates inform the frozen constants below; this is not a
prediction made before the preceding experiments.

## Question and exact domain

For the reduced physical sector $j=4$, stretch $t=3$, transverse
center $y=3/2$, and split $e=1/200$, enclose the location and value of
the global minimum of $g(x)=\lambda_3(x)-\lambda_1(x)$, the gap between
the two even half-turn levels. The immediately preceding certificate
identifies the lowest three levels and their parities $(+,-,+)$ on
the same exact slab $X=[x_c-10^{-6},x_c+10^{-6}]$. Take $x_c$ and
$X$ as the exact rationals in that receipt and check them against its
root/shift formula. Use the same relative spectral box and half-turn
blocks. No optimization or parameter sweep.

Freeze the proposed minimizer bracket $I=[x_c-5\,10^{-8},x_c+5\,10^{-8}]$.
The endpoints of $I$ are for a uniform inequality, not numerical
evaluations. The only point in x at which levels will be scored is
$x_c$. At that exact point freeze the relative spectral brackets for
the lower and upper even levels, respectively:

    [1.40027, 1.40030] * 10^-6
    [9.76232, 9.76237] * 10^-6

These brackets were chosen using the earlier recentered evidence and
reported high-precision check, not verified by a new calculation.

## Inputs and inherited facts

Paths below are relative to research/. Verify raw SHA-256 before assembly:

| Artifact | SHA-256 |
| --- | --- |
| by-enough-detuning-symmetry-20261213/receipt.json | 48154768e655fd0a5058cc92dd85cf2a5c955337a611798652bda82ff95da0dc |
| by-enough-detuning-symmetry-20261213/controls.json | db488abebc8365cd254ccea59f409d861e71e740bca1933a180fe21cd705bb37 |
| by-enough-detuning-symmetry-20261213/run_symmetry_slab.py | 5668104f8a7a7249e5a0cc5befe3ea5fe3a47b247b7910093eaceaf4d09c384d |
| by-enough-detuning-slab-20261213/detuning_slab.py | 0cd01a4dc9577b5f4d042d0527092a3720e6a616d9173ef6579e8ff8c38971e1 |
| by-enough-finite-gaps-20261213/receipt.json | 09af27c99a4993f5bfa616389e751c9007852892d162dbf283a01a70fe7970d4 |
| by-enough-finite-gaps-20261213/finite_gaps.py | ab84a79ea089e4236afa8e493fe82059bccd8ee71391a8e4814838581c313e49 |
| by-enough-finite-gaps-20261213/run_finite_gaps.py | 9808d55dd31815f66d8694f065a4242c5bdb833bb182df8cb11e149f39bcc4bb |
| by-enough-transverse-certificate-20261212/model.py | 64b722f83ead7c378096d70fe8e190d9cedb234ce1edf58264194c7f9cda4372 |
| by-enough-transverse-certificate-20261212/coupling.py | df3ee00771e5dffb92ee7aca6191e1d355acf78f3bbca73495c55b6a46e60765 |
| by-enough-transverse-certificate-20261212/run_certificate.py | db5f1d1909d6a2ba9eba95bec81fa944e2070f1190b55f11cb8c7e0be6a20da8 |
| by-enough-transverse-certificate-20261212/crossing_check.py | 49d145215c1dc2140c0ac8b61d4a58ee7ac9e1596d6d6ce119c6061de5489e33 |

Require CERTIFIED, identical domain/model pins, complement negative count
15, gauge rank 15, and the $(+,-,+)$ Weyl ordering on X. Reuse the
exact-dyadic global lower bound on $|k|$, the outward even Schur norm
$\rho_+$ and $10^{-15}$ padding from that certificate. Thus at each
fixed x the error from replacing the true even gap by
$\sqrt{d(x)^2+4|k(x)|^2}$ is at most
$2(\rho_++10^{-15})$. The odd remainder is not used in the even gap.

## New calculation: one derivative bound, one center witness

Reassemble the exact Hermitian pencil at the same split, verify its
symmetry and field mass, and take the same even-charge half-turn-even
basis and the same centered chart Z (same pivot, field normalization,
twist column and charge-2 complement as in the pinned certificate).
Require the chart and its full-slab model enclosures to be consistent
with the pinned run. With $A=B_{0,BB}$, $K=A^{-1}$ and $V=eB_{1,BZ}$,
differentiate the even model with Z frozen:

    P = Z*(B0+e^2 B2)Z - V* K V
    P' = Z*(B0'+e^2 B2')Z - V'* K V - V* K V' + V* K A' K V

Here star is the conjugate transpose, and primes are exact symbolic
x derivatives before enclosure. Use 160-bit certified balls, a
verified $A^{-1}$ on all of X, and the same chart and centered
polynomial contraction. Let $d=P_{22}-P_{11}$ and $k=P_{12}$.
Compute $d(x_c)$ and $|k(x_c)|$, and enclose $d'$ and $|k'|$ on X.
Require $|d(x_c)|<5\,10^{-9}$, $-11.5<d'<-11.2$ and
$|k'|<0.002$.

Sign-fence both exterior tails simultaneously: with $m>0$ a certified
lower bound on $-d'$ and $\delta$ an upper bound on $|d(x_c)|$,
for $x\in X$ and $|x-x_c|\ge r=5\,10^{-8}$,
$|d(x)|\ge mr-\delta>0$. Use the inherited global lower coupling
bound and the even Weyl error above to get an exterior gap lower
bound. Do not replace this signed argument by an interval absolute
value that discards the two tails.

At $x_c$ alone certify full bordered inertia at the four frozen
spectral endpoints, in the even-charge half-turn-even block.
Require physical negative counts $0,1,1,2$ and zero nullity
at the endpoints, using the gauge rank 3 in that block. Subtract
these two level brackets just at $x_c$ for an upper bound on the
true minimum. Require the exterior lower bound to exceed that
upper bound by at least $2\,10^{-9}$. This excludes the outer tails
and their fence endpoints. The gap is continuous on the compact
slab, so at least one minimizer exists and every minimizer is
strictly inside I. Do not claim uniqueness from value bounds.

On I use $|k(x)|\ge |k(x_c)|-r\sup_X|k'|$, or the inherited lower
bound if stronger. This yields a lower bound on the global minimum
by dropping $d^2$ and subtracting the even Weyl error. Require
$8.35\,10^{-6}<g_{\min,\mathrm{lo}}\le g_{\min,\mathrm{hi}}<
8.363\,10^{-6}$ and enclosure width less than $8\,10^{-9}$.
All display enclosures must be rounded outward.

## Ordered TDD and reporting

1. Commit this specification and byte-preserving folder attributes
   alone locally. Write planted tests next, with red on missing code.
2. Plant an exact differentiable model with nonzero coupling and a
   moving inverse, a two-sided value fence with a nonzero center offset,
   a local-coupling lower bound with nonzero derivative, and refusals
   for a swapped count, failed exterior separation, and nonpositive
   detuning fence. Require the designated tests to fail when removing
   the derivative of the inverse and when omitting the center offset
   in the fence, then restore all six or more planted tests to green.
3. Hash-pin the code and checks before actual scoring. Require all
   source, parity, chart, derivative, point counts, exterior and
   global-minimum gates in that order. One interval evaluation and
   one center witness only; no sweep, adaptive split, or retuning.
4. Report proof, outward bounds, controls and any refusal. Keep the
   earlier certificates and paper unchanged. No push or publication.
