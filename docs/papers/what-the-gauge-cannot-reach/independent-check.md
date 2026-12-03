# Independent check: What the Gauge Cannot Reach

The 3 December 2026 package checked draft **v0.4** and added exploratory calculations of its own. The supplied
receipt and log agree: **132 passed, 0 failed**. I checked the file identities and recalculated the evidence
summaries below from the saved receipt for v0.6; I did not execute the supplied program or rerun either flow.

## Supplied package

| File | SHA-256 |
| --- | --- |
| `independent_check.py` | `6bc3a9aa9fa8a2ec41005112a898368225b15cb1bcdf1a53d3f35541d478aaf6` |
| `independent_check_log.txt` | `79617b4eab95921260f1b4987eb1be7130c3aa75cf1443826443a0ba8a8549b2` |
| `independent_check_receipt.json` | `d680cd2cfdbc5444085c90cc467472864ed96df3fe1f238250d48d63a5935c2d` |
| [Figure 1 input](data/alpha_sweep.json) | `616ea58e2ef063038de2450117496e791ce8f78019ac0c5368410e71500a94a8` |

The script and Figure 1 input hashes match the receipt. The three supplied files are preserved locally,
unchanged; the receipt retains the original execution path. To reproduce later from the paper directory,
make the supplied script available and run:

```sh
python independent_check.py --json data/alpha_sweep.json --scan-step 0.01 --out replay-receipt.json
```

The recorded run used Python 3.10.12, NumPy 2.2.6 and SciPy 1.15.3. The script rebuilds operators and uses the
Figure 1 input for comparison, not for constructing its Hessian or gauge map.

## What the evidence supports

- **600-cell (A1--A7).** The 39/22/17 type counts, 298 blind dimensions and the four detected hand-offs
  reproduce. At \(s=0.35\), the maximum absolute discrepancy was \(2.65\times10^{-14}\) over the 60 stored slice
  eigenvalues and \(3.34\times10^{-11}\) over the eigenvalues stored for all 46 finite-penalty readings.
  The independent reduction finds one gauge copy in each of the two rival blocks. At their numerically
  refined unit-penalty crossings the one-direction Schur formula gives residuals
  \(4.28\times10^{-12}\) and \(7.41\times10^{-12}\) in the penalty. This compares two calculations within
  the same independently reconstructed model. The tangent-floor check sampled 101 points in \([0,1]\);
  no inter-sample exclusion or exact inertia certification was performed.
- **Coupling identity (A1, A2, B7, C1).** The bracket expression and direct Hessian product agree at the
  tested fields. The 600-cell and cubic random-field checks give maximum absolute component errors of
  \(4.22\times10^{-15}\) and \(2.61\times10^{-15}\), respectively. The continuum check gives a maximum
  component error divided by the norm of the left side of \(1.56\times10^{-10}\) over three trials, using a
  finite-difference gradient. The exact identity is proved in the paper; these are numerical checks of it.
- **Berger (B1--B6).** The tested twist formula, the finite-sector band edges, the edge rates, the Berger-path
  onset, and the example with first undercut sectors 4 and 70 reproduce. The sampled upper-edge branch
  continuation is evidence along the particular path in the script, not a global branch identification.
- **Round/lattice comparison (A8).** The script compares the lowest multiplicity-space eigenvalue of each
  of the blind types \((1,5)\) and \((5,1)\) with \(4+12s\) and \(16-12s\), respectively, at the same
  twelve interior values of \(s\). The reported ratio varies, so the result suggests which types to compare
  through a map; it does not establish that map or a continuum limit.

## Singular-direction evidence (C2)

For each snapshot the script recomputes a unit lowest slice eigenvector \(v\). If \(q_i\) is a unit left
singular vector of \(G\) with positive singular value \(\sigma_i\), its contribution to \(-c(v)\) is
\(|\langle q_i,Hv\rangle|^2/\sigma_i^2\). The fraction below uses this contribution for the smallest
positive singular value divided by the sum of the contributions over all positive singular values.

| Periodic lattice | Seed | Step size | Total snapshots | Snapshots with gradient norm < 0.1 | Maximum fraction over those snapshots | Last three two-point slopes of the coefficient magnitude |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| \(4^3\) | 5 | 0.10 | 10 | 7 | \(2.51608\times10^{-5}\) | 2.002, 2.000, 2.000 |
| \(4^4\) | 21 | 0.08 | 9 | 5 | \(3.37915\times10^{-7}\) | 2.438, 2.432, 2.412 |

The receipt computes the maximum with a filter of gradient norm at most 0.11. On these saved rows this selects
the same snapshots as the strict 0.1 cutoff. The reported neutrality diagnostic measures a normalized
near-end bracket, not exact membership in the stabilizer-invariant subspace. The code has a quadratic-slope
gate only for the \(4^3\) flow. Neither run proves a uniform estimate or an asymptotic exponent.

## Not covered

This package does not verify the registered heatbath or flow numbers and modewise gates, the 27-pair Berger
scan, the positive-\(x\) scan behind Figure 3, or the original registered lattice tolerances. In particular,
it does not overturn the failed M0, M1 or M4 gates or the failed blind-space tolerance at \(s=0.8\).
